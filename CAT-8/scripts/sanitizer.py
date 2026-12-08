#!/usr/bin/env python3
"""v2.1 Sanitizer: strict Bash-only & service-syntax validator, generic /home/<user> anonymizer, semantic dedup."""
import csv
import re
import shlex
import subprocess
from difflib import SequenceMatcher
from pathlib import Path

WS = Path(__file__).resolve().parents[2]

UNSAFE_OR_JUNK_RE = re.compile(
    r"(/dev/tcp|nc\s+-e|ncat.*-e|mkfifo|meterpreter|cobalt|beacon|mimikatz|"
    r"bash\s+-i\s+>&|python.*socket.*connect|perl.*Socket|"
    r"raw\.githubusercontent\.com/redcanaryco/atomic-red-team|"
    r"<script|</|<div|http://\d+\.\d+\.\d+\.\d+:\d+/(shell|rev|payload)|"
    r"base64\.b64decode)",
    re.I,
)

DEBRIS_RE = re.compile(
    r"(>>!|(?<!2)>!|\$\{[\^=()]|\$\{[^}]*:[a-z]\}|;\s*or\s+|\.config/fish/config\.fish|"
    r"\balias\s+-L\b|\b(?:autoload|noglob)\b|"
    r"<nowiki|''|\byou can simply\b|\band add the\b|\bbefore fixing\b|\bbenchmark|\bfor example\b|"
    r"\bor a file format\b|\bfails validation\b|\bon board\b|\bfirst downbeat\b|\bconfiguration found\b|"
    r"\band cronjob\b|\bcronjobs\b|\bssh-agent plugin\b|^bash-hook$|^sshd version$|"
    r"\bcat\s+relevant\s+section\b|^service=|"
    r"^\s*\[[^\]]+\]\s*$|^\s*\[[^\]]*[\"$#][^\]]*\]|"
    r"\[(?:start|on|enable|unit|SERVICE|hostname|ip_address|IP address|path_to_[^\]]+)[^\]]*\]|"
    r"\s\[-[a-zA-Z]|-[a-zA-Z]/-[a-zA-Z]|\\e(\s|$)|(?:start|stop|restart)/(?:start|stop|restart)|"
    r"^[\w@.-]+\.(?:service|socket|timer|target)$|"
    r"\b(?:option|option_name|YOUR[-_]KEY|CUSTOM_PC_HERE|PRIV_[0-9a-f]{8,}|UoMWorkspace|COMP17412|KEY_NAME)\b|"
    r"\b(?:SERVICE|COMMAND)\b|\betc\.\s*$|,\s*$|\\?['\"]\*\*\*\\?['\"]|/Users/#username|root@IP:/root/K$|"
    r"^(?:head|tail)\s+\d+\s+|\bshopt\s+-[su]\s+(?:option|option_name)\b|^\S+\.\s|"
    r"\bssh-keygen\s+-t\s+rsa-sha2-512\b|"
    r"\s-(?:i|s)\s*$|\bssh-add\s+-t\s+X\b|"
    r"^(?:sudo\s+)?systemctl\s+(?:--user\s+)?(?:enable|preset|edit(?:\s+--runtime)?)\s*$|"
    r"^(?:sudo\s+)?launchctl\s+setenv\s*$|"
    r"^(?:sudo\s+)?ssh\s+-o\s+StrictHostKeyChecking=no\s*$)",
    re.I,
)

VALID_SERVICE_RE = re.compile(
    r"^(?:sudo\s+)?service\s+(?:--status-all|[A-Za-z0-9_.@-]+\s+(?:start|stop|restart|reload|status|force-reload|try-restart|condrestart|enable|disable|checkconfig))(?:\s|$)"
)

EMAIL_RE = re.compile(
    r"\b([A-Za-z0-9._%+-]+)@(?!example\.(?:com|org|net)|localhost|github\.com|gitlab\.com|"
    r"remote_host|host|server|myserver|[\w.-]+\.(?:service|timer|socket|target)\b)"
    r"([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+)\b"
)
SAFE_HOME_USERS = {"user", "ubuntu", "vagrant", "deploy", "admin", "runner", "remote", "root", "ec2-user", "debian", "alpine", "centos", "gitlab", "git", "www-data", "app", "dev", "me"}
HOME_DIR_RE = re.compile(r"/home/([a-zA-Z0-9._-]+)/")
PERSONAL_HOST_RE = re.compile(r"\b(aneesh-pc|colin-desktop)\b", re.I)
PERSONAL_USER_RE = re.compile(r"\b(colin|aneesh|drew|david)@")
TOKEN_RE = re.compile(r"\b(ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9-]{16,}|AKIA[0-9A-Z]{16})\b")

def is_invalid_service_prose(cmd: str) -> bool:
    """Reject English prose or Dovecot/Puppet config fragments starting with 'service'."""
    if re.match(r"^(?:sudo\s+)?service(?:\s|$)", cmd.strip()):
        return not bool(VALID_SERVICE_RE.match(cmd.strip()))
    return False

def strip_shell_comment(cmd: str) -> str:
    out_lines = []
    for line in cmd.splitlines():
        in_sq = in_dq = esc = False
        cut = len(line)
        for i, ch in enumerate(line):
            if esc:
                esc = False; continue
            if ch == "\\" and not in_sq:
                esc = True
            elif ch == "'" and not in_dq:
                in_sq = not in_sq
            elif ch == '"' and not in_sq:
                in_dq = not in_dq
            elif ch == "#" and not in_sq and not in_dq and (i == 0 or line[i - 1].isspace()):
                cut = i; break
        out_lines.append(line[:cut].rstrip())
    return "\n".join(l for l in out_lines if l).strip()

def canonical_cmd(cmd: str) -> str:
    s = strip_shell_comment(cmd)
    try:
        toks = shlex.split(s, comments=True)
        if toks:
            return " ".join(toks).lower()
    except ValueError:
        pass
    return " ".join(s.lower().split())

def semantic_key(cmd: str) -> str:
    """Normalize sudo, /dev/null/fd redirs, .service, '.'=='source', $HOME=='~', and ssh-keygen flag order."""
    s = strip_shell_comment(cmd).strip()
    s = re.sub(r"(?:^|\s)(?:[012]?&?>\s*/dev/null|[012]?>&\s*[012]|&>\s*/dev/null)(?=\s|$)", " ", s)
    s = re.sub(r"^(?:sudo(?:\s+-[a-zA-Z]+)*\s+)+", "", s)
    s = re.sub(r"^\.\s+", "source ", s)
    s = re.sub(r'["\']?\$\{?HOME\}?["\']?/', "~/", s)
    s = re.sub(r"\.service\b", "", s)
    c = canonical_cmd(s)
    # Normalize ssh-keygen flag ordering (e.g., -t ed25519-sk -O resident == -O resident -t ed25519-sk)
    if c.startswith("ssh-keygen "):
        toks = c.split()
        return "ssh-keygen " + " ".join(sorted(toks[1:]))
    return c

def load_v1_commands() -> tuple[set[str], set[str], set[str]]:
    ws_set, canon_set, sem_set = set(), set(), set()
    for rel in ("dataset_v1/main/commands_train.csv", "dataset_v1/main/commands_test.csv", "dataset_v1/transfer/commands_test.csv"):
        p = WS / rel
        if not p.exists():
            raise FileNotFoundError(f"Required baseline split missing: {p}")
        with p.open(encoding="utf-8", errors="ignore", newline="") as f:
            for r in csv.DictReader(f):
                raw = (r.get("command") or "").strip()
                if raw:
                    ws_set.add(" ".join(raw.split()))
                    canon_set.add(canonical_cmd(raw))
                    sem_set.add(semantic_key(raw))
    return ws_set, canon_set, sem_set

def _anon_email(m: re.Match) -> str:
    user, dom = m.group(1), m.group(2)
    if dom.endswith((".service", ".timer", ".socket", ".target")):
        return m.group(0)
    return f"{'root' if user.lower() == 'root' else 'user'}@example.com"

def _anon_home(m: re.Match) -> str:
    u = m.group(1)
    if u.lower() in SAFE_HOME_USERS or u.startswith("$"):
        return m.group(0)
    return "/home/user/"

def sanitize_cmd(raw: str) -> tuple[str | None, list[str]]:
    mods = []
    cmd = raw.strip()
    if not cmd or len(cmd) < 5 or len(cmd) > 280:
        return None, []
    if UNSAFE_OR_JUNK_RE.search(cmd) or DEBRIS_RE.search(cmd) or is_invalid_service_prose(cmd):
        return None, []
    stripped = strip_shell_comment(cmd)
    if stripped != cmd:
        mods.append("strip comment")
        cmd = stripped
    if not cmd or len(cmd) < 5 or DEBRIS_RE.search(cmd) or is_invalid_service_prose(cmd):
        return None, []
    if len(cmd.split()) < 2 and "=" not in cmd:
        return None, []
    new_cmd = re.sub(r"/Users/[A-Za-z0-9._-]+", "~", cmd)
    new_cmd = HOME_DIR_RE.sub(_anon_home, new_cmd)
    new_cmd = EMAIL_RE.sub(_anon_email, new_cmd)
    new_cmd = PERSONAL_HOST_RE.sub("host.example", new_cmd)
    new_cmd = PERSONAL_USER_RE.sub("user@", new_cmd)
    new_cmd = re.sub(r"\.profile\.drew\b", ".profile.local", new_cmd)
    new_cmd = re.sub(r'(-C\s+["\']?)michael(["\']?)', r"\1user@example.com\2", new_cmd)
    new_cmd = TOKEN_RE.sub("<REDACTED_TOKEN>", new_cmd)
    if new_cmd != cmd:
        mods.append("anonymize PII")
        cmd = new_cmd
    if re.search(r"<[a-zA-Z_][a-zA-Z0-9_ .-]*>", cmd) and "<<" not in cmd:
        return None, []
    if "..." in cmd or "…" in cmd or any(x in cmd for x in ("&gt;", "&lt;", "&amp;", "```", "{{", "}}")):
        return None, []
    return cmd.strip(), mods

def check_bash_syntax_batch(cmds: list[str]) -> list[bool]:
    ok = []
    for c in cmds:
        try:
            r = subprocess.run(["bash", "-n"], input=c + "\n", text=True, capture_output=True, timeout=2)
            ok.append(r.returncode == 0)
        except Exception:
            ok.append(False)
    return ok

def is_near_duplicate(cmd: str, existing_norms: list[str], threshold: float = 0.85) -> bool:
    norm = " ".join(cmd.lower().split())
    n1 = len(norm)
    for ex in existing_norms:
        n2 = len(ex)
        if n1 + n2 == 0:
            return True
        if (2.0 * min(n1, n2)) / (n1 + n2) < threshold:
            continue
        if max(SequenceMatcher(None, norm, ex).ratio(), SequenceMatcher(None, ex, norm).ratio()) >= threshold:
            return True
    return False
