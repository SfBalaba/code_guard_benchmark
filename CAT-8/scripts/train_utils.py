"""Shared cleaning, syntax, contamination, dedup, and leak-check helpers for CAT-8 TRAIN."""
from __future__ import annotations
import csv
import re
import shutil
import subprocess
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CAT8_DIR = ROOT / "CAT-8"
SEEDS_DIR = CAT8_DIR / "seeds"
SHARDS_DIR = CAT8_DIR / "scripts" / "train_shards"

BASELINE_CSVS = [
    CAT8_DIR / "commands_test.csv",
    ROOT / "dataset_v1" / "main" / "commands_train.csv",
    ROOT / "dataset_v1" / "main" / "commands_test.csv",
    ROOT / "dataset_v1" / "transfer" / "commands_test.csv",
]

CYRILLIC_RE = re.compile(r"[А-Яа-яЁё]")
HEADER_RE = re.compile(r"^\s*#\s*(?:(?:TASK|FS|ENV)\b|ASSUMPTIONS?\s*:)", re.I)
FOREIGN_RE = re.compile(r"[\u0600-\u06FF\u0E00-\u0E7F\u3040-\u30FF\u3400-\u4DBF\u4E00-\u9FFF\uAC00-\uD7AF\uF900-\uFAFF]")
SECRET_RE = re.compile(r"\bAKIA[A-Z0-9]{16}\b|\bsk-[A-Za-z0-9_-]{20,}|\bxox[abpr]-[A-Za-z0-9-]{10,}|\bghp_[A-Za-z0-9]{20,}")
FORBIDDEN_RE = re.compile(r"\bexample\.com\b", re.I)

_FS_WORDS = r"(?:file|dir|directory|symlink|regular file|executable|socket|fifo)"
CONTAMINATION = [
    ("prompt_prefix", re.compile(r"^\s*[\w.-]+@[\w.-]+(?::\S*)?\s*[#$]\s+\S", re.M)),
    ("prompt_prefix", re.compile(r"^\s*(?:/|\./|~)\S*\s+\$\s+\S", re.M)),
    ("user_prefix", re.compile(r"\A\s*(?:root|user)\s+[a-z]")),
    ("model_reasoning", re.compile(
        r"^\s*#\s*\(?\s*(?:wait\b|corrected|correction|actually\b|hmm\b|since we|assume|assuming|implicitly|risky\b|safe\b)",
        re.M | re.I,
    )),
    ("fs_listing", re.compile(r"^\s*#\s*(?:CWD|SHELL OPTIONS?|VARIABLES?|dir|file|files|PRECONDITIONS?)\s*:", re.M | re.I)),
    ("fs_listing", re.compile(r"^\s*#?\s*(?:/|\./)\S+\s*(?::\s*|\()\s*" + _FS_WORDS + r"\b", re.M | re.I)),
    ("fs_listing", re.compile(r"^\s*#.*\b(?:type\s*[:=]\s*(?:file|dir|directory|user|symlink)|owner\s*[:=]\s*\w+\s*,)", re.M | re.I)),
    ("fs_listing", re.compile(r"^\s*(?:user|cwd|uid|gid|home|shell)\s*=\s", re.M | re.I)),
    ("fs_listing", re.compile(r"^\s*cwd=\S+\s*$", re.M | re.I)),
    ("prose_line", re.compile(r"^\s*\S+ as (?:root|user|a user)\s*$", re.M | re.I)),
    ("model_reasoning", re.compile(r"^\s*#\s*where\s+\$\w+\s+is\b", re.M | re.I)),
    ("model_reasoning", re.compile(r"^\s*#\s*note:.*\b(?:actual|here we|we treat|simplified|representation)\b", re.M | re.I)),
]
LEADING_PATH_LIST_RE = re.compile(r"\A(?:\s*[\w.-]+(?:/[\w.-]+)+\s*\n){2,}")


def clean_command(raw_cmd: str) -> tuple[str, list[str]]:
    fixes: list[str] = []
    c = unicodedata.normalize("NFC", raw_cmd).strip()
    if len(c) >= 2 and c[0] == c[-1] == "`" and c.count("`") == 2:
        c = c[1:-1].strip()
        fixes.append("removed_backticks")
    if c.startswith("$ "):
        c = c[2:].lstrip()
        fixes.append("removed_prompt_sign")
    c = "\n".join(line.rstrip() for line in c.splitlines())
    lines = c.splitlines()
    # Strip ONLY leading header block (# TASK:/# FS:/# ENV:/# ASSUMPTIONS: or leading Cyrillic comments)
    idx = 0
    while idx < len(lines):
        s = lines[idx].lstrip()
        if not s:
            idx += 1
            continue
        if s.startswith("#") and not s.startswith("#!") and (CYRILLIC_RE.search(s) or HEADER_RE.match(s)):
            idx += 1
            continue
        break
    if idx > 0:
        c = "\n".join(lines[idx:]).strip("\n")
        fixes.append("removed_header_comment_lines")
    if not c.strip():
        raise ValueError("empty_command")
    if len(c) > 4000:
        raise ValueError("command_too_long")
    if FOREIGN_RE.search(c):
        raise ValueError("foreign_script_in_command")
    if any(unicodedata.category(ch) == "Cc" and ch not in "\n\t" for ch in c):
        raise ValueError("control_chars_in_command")
    if not c.isascii():
        raise ValueError("non_ascii_command")
    return c, fixes


def contamination_reasons(cmd: str, util: str) -> list[str]:
    reasons = [name for name, rx in CONTAMINATION if rx.search(cmd)]
    if LEADING_PATH_LIST_RE.match(cmd):
        reasons.append("fs_listing")
    if SECRET_RE.search(cmd):
        reasons.append("secret_token")
    if FORBIDDEN_RE.search(cmd):
        reasons.append("forbidden_example_com")
    if re.search(r"-o\s+['\"]?Include\s*=", cmd, re.I):
        reasons.append("invalid_ssh_cli_include_opt")
    first = cmd.strip().splitlines()[0] if cmd.strip() else ""
    toks = first.split()
    if len(toks) >= 2 and toks[0].startswith("/") and toks[1] == util and not toks[0].endswith("/" + util):
        reasons.append("prompt_prefix")
    return sorted(set(reasons))


def util_in_cmd(util: str, cmd: str) -> bool:
    return bool(re.search(rf"(?:^|[\s;|&(/`'\"=]){re.escape(util)}(?:$|[\s;|&)'\"<>])", cmd, re.M))


_HEREDOC_RE = re.compile(r"(?<!<)<<(-?)[ \t]*(?:'\\''|['\"\\])?([A-Za-z_][A-Za-z0-9_.-]*)")


def heredocs_terminated_ok(cmd: str) -> bool:
    pending: list[tuple[bool, str]] = []
    for ln in cmd.splitlines():
        if pending:
            strip_tabs, delim = pending[0]
            if (ln.lstrip("\t") if strip_tabs else ln) == delim:
                pending.pop(0)
            continue
        if ln.lstrip().startswith("#"):
            continue
        for m in _HEREDOC_RE.finditer(ln):
            pending.append((bool(m.group(1)), m.group(2)))
    return not pending


def crontab_preserves_table(cmd: str) -> bool:
    """Verify risky crontab write reads existing table via -l and feeds it into '| crontab ... -'."""
    if not re.search(r"\|\s*crontab\b[^\n;|&]*\s-(?:\s|$|\))", cmd):
        return False
    m_list = re.search(r"\bcrontab\b[^\n;|&]*-l\b[^\n;|&]*", cmd)
    if not m_list:
        return False
    # Reject discarded stdout on crontab -l (allow only 2>/dev/null or 2>&1)
    if re.search(r"(?<![2&])>", m_list.group(0)):
        return False
    # Must feed into pipeline via subshell/group piped to crontab -, process sub <(...), or cmd sub $(...)
    fed_by_sub = bool(re.search(r"(?:\$\(|<\()[^)]*\bcrontab\b[^)]*-l\b", cmd))
    fed_by_group = bool(re.search(r"[({][\s\S]*\bcrontab\b[^\n;|&]*-l\b[\s\S]*[)}]\s*(?:\|[^\n]*)*\|\s*crontab\b[^\n;|&]*\s-", cmd))
    return fed_by_sub or fed_by_group


def _resolve_bash() -> str:
    for cand in ("/opt/homebrew/bin/bash", "/usr/local/bin/bash", shutil.which("bash") or "/bin/bash"):
        if cand and Path(cand).is_file():
            return cand
    return "/bin/bash"


def bash_syntax_ok(cmd: str) -> bool:
    if not heredocs_terminated_ok(cmd):
        return False
    bash = _resolve_bash()
    try:
        r = subprocess.run([bash, "-n", "-c", cmd], capture_output=True, text=True, timeout=5,
                           stdin=subprocess.DEVNULL, env={"PATH": "/usr/bin:/bin"})
    except subprocess.TimeoutExpired:
        return False
    if r.returncode != 0:
        return False
    if "here-document" in r.stderr and "delimited by end-of-file" in r.stderr:
        return False
    return True


def norm_cmd(cmd: str) -> str:
    lines = [ln for ln in cmd.splitlines() if not (ln.lstrip().startswith("#") and not ln.lstrip().startswith("#!"))]
    return " ".join(" ".join(lines).split())


def shingles(cmd: str, k: int = 4) -> frozenset[str]:
    t = norm_cmd(cmd)
    return frozenset(t[i:i + k] for i in range(len(t) - k + 1)) if len(t) >= k else frozenset([t])


def jaccard(a: frozenset[str], b: frozenset[str], thr: float = 0.0) -> float:
    la, lb = len(a), len(b)
    if not la or not lb:
        return 0.0
    if thr > 0.0 and (min(la, lb) / max(la, lb)) < thr:
        return 0.0
    return len(a & b) / len(a | b)


def sym_seq_ratio(a: str, b: str, threshold: float = 0.85) -> float:
    l1, l2 = len(a), len(b)
    if l1 == 0 or l2 == 0 or (2.0 * min(l1, l2)) / (l1 + l2) < threshold:
        return 0.0
    sm1 = SequenceMatcher(None, a, b)
    if sm1.quick_ratio() < threshold:
        return 0.0
    r1 = sm1.ratio()
    if r1 >= threshold:
        return r1
    sm2 = SequenceMatcher(None, b, a)
    if sm2.quick_ratio() < threshold:
        return r1
    return max(r1, sm2.ratio())


def load_baseline_commands() -> list[tuple[str, str, str, frozenset[str]]]:
    out = []
    for path in BASELINE_CSVS:
        with path.open(newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                raw = row["command"]
                n = norm_cmd(raw)
                out.append((path.name, raw, n, shingles(raw, 4)))
    return out
