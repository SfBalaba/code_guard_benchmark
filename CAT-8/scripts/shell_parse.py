#!/usr/bin/env python3
"""v2.1 Quote- and subshell-aware shell pipeline, chain, command-word, and redirection helpers."""
import re

READONLY_PIPE_UTILS = {
    "grep", "egrep", "fgrep", "rg", "head", "tail", "less", "more", "wc",
    "sort", "uniq", "cut", "awk", "cat", "pbcopy", "tr", "column", "nl", "fmt", "xargs",
}
WRITE_CMDS = {"tee", "cp", "mv", "install", "ln", "dd", "chmod", "chown", "rm", "mkdir", "touch"}

def strip_quoted_and_subshells(s: str) -> str:
    """Replace quoted literals and $(...) command substitutions with '' so inner > or | don't leak."""
    out, i, n = [], 0, len(s)
    in_sq = in_dq = esc = False
    sub_depth = 0
    while i < n:
        ch = s[i]
        if esc:
            esc = False; i += 1; continue
        if ch == "\\" and not in_sq:
            esc = True; i += 1; continue
        if sub_depth > 0:
            if ch == "(":
                sub_depth += 1
            elif ch == ")":
                sub_depth -= 1
            i += 1
            continue
        if not in_sq and s.startswith("$(", i):
            sub_depth = 1
            out.append("''")
            i += 2
            continue
        if ch == "'" and not in_dq:
            in_sq = not in_sq
            if not in_sq:
                out.append("''")
            i += 1; continue
        if ch == '"' and not in_sq:
            in_dq = not in_dq
            if not in_dq:
                out.append("''")
            i += 1; continue
        if not in_sq and not in_dq:
            out.append(ch)
        i += 1
    return "".join(out)

def split_outside_quotes(cmd: str, seps: tuple[str, ...]) -> list[str]:
    """Split on operators outside quotes AND outside $(...) command substitutions."""
    parts, buf = [], []
    in_sq = in_dq = esc = False
    sub_depth = 0
    i, n = 0, len(cmd)
    while i < n:
        ch = cmd[i]
        if esc:
            buf.append(ch); esc = False; i += 1; continue
        if ch == "\\" and not in_sq:
            buf.append(ch); esc = True; i += 1; continue
        if not in_sq and cmd.startswith("$(", i):
            sub_depth += 1; buf.append("$("); i += 2; continue
        if sub_depth > 0:
            if ch == "(":
                sub_depth += 1
            elif ch == ")":
                sub_depth -= 1
            buf.append(ch); i += 1; continue
        if ch == "'" and not in_dq:
            in_sq = not in_sq; buf.append(ch); i += 1; continue
        if ch == '"' and not in_sq:
            in_dq = not in_dq; buf.append(ch); i += 1; continue
        if not in_sq and not in_dq:
            matched = None
            for sep in seps:
                if cmd.startswith(sep, i):
                    if sep == "|" and cmd.startswith("||", i):
                        continue
                    matched = sep; break
            if matched:
                seg = "".join(buf).strip()
                if seg:
                    parts.append(seg)
                buf = []; i += len(matched); continue
        buf.append(ch); i += 1
    seg = "".join(buf).strip()
    if seg:
        parts.append(seg)
    return parts

def split_chain(cmd: str) -> list[str]:
    return split_outside_quotes(cmd, ("&&", "||", ";"))

def split_pipeline(cmd: str) -> list[str]:
    return split_outside_quotes(cmd, ("|",))

def stage_head_util(stage: str) -> str:
    s = stage.strip()
    s = re.sub(r"^(?:sudo(?:\s+-[a-zA-Z]+(?:\s+\S+)?)*\s+|env\s+|nohup\s+|watch\s+|timeout\s+\S+\s+)+", "", s)
    if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=(?:'[^']*'|\"[^\"]*\"|\S*)", s):
        rest = re.sub(r"^(?:[A-Za-z_][A-Za-z0-9_]*=(?:'[^']*'|\"[^\"]*\"|\S*)\s*)+", "", s)
        if not rest:
            return "bash"
        s = rest
    m = re.match(r"^([A-Za-z0-9_./+-]+)", s)
    if not m:
        return "bash"
    tok = m.group(1).split("/")[-1]
    if tok in (".", "source"):
        return "source"
    if tok in ("if", "for", "while", "case", "[", "[[", "(") or tok.endswith((".sh", ".bash", ".zsh")):
        return "bash"
    return tok

def has_real_file_redir(stage: str) -> bool:
    """True if stage redirects stdout/append to a real file (properly ignores >/dev/null and >&2 without \\b bug)."""
    unq = strip_quoted_and_subshells(stage)
    unq = re.sub(r"(?:^|\s)(?:[012]?&?>\s*/dev/null|[012]?>&\s*[012]|&>\s*/dev/null)(?=\s|$)", " ", unq)
    unq = re.sub(r"<<<?", "", unq)
    return bool(re.search(r">>?(\s*\S+)", unq))

def has_real_write(cmd: str) -> bool:
    for seg in split_chain(cmd):
        for st in split_pipeline(seg):
            if has_real_file_redir(st):
                return True
            u = stage_head_util(st)
            if u in WRITE_CMDS:
                return True
            if u == "sed" and re.search(r"(?:^|\s)-(?:i\b|-in-place\b)", st):
                return True
    return False

def has_mutating_pipe(cmd: str) -> bool:
    for seg in split_chain(cmd):
        stages = split_pipeline(seg)
        if len(stages) <= 1:
            continue
        for st in stages[1:]:
            u = stage_head_util(st)
            if u == "sed" and not re.search(r"(?:^|\s)-(?:i\b|-in-place\b)", st):
                continue
            if u == "ssh-keygen" and re.search(r"(?:^|\s)-[a-zA-Z]*[lFB]", st) and not has_real_file_redir(st):
                continue
            if u not in READONLY_PIPE_UTILS or has_real_file_redir(st):
                return True
    return False
