#!/usr/bin/env python3
"""PreToolUse security guard for Claude Code (stdlib only, fail-closed).

Layer 3 of 3. The hard boundaries are (1) the OS sandbox (bubblewrap: filesystem and
network allowlist, no unsandboxed escape) and (2) permission deny rules. This hook is a
deterministic tripwire on top: it blocks known-malicious *shapes* of commands and asks a
human for risky but legitimate ones. Regexes can be evaded by obfuscation; that is why
layers 1 and 2 exist.

Bash commands are analysed in three views, so that data does not trigger command rules:
  struct : the shell structure. Data heredoc bodies removed, quoted text blanked (but
           $(...) inside double quotes kept), `sh -c "..."` / `eval "..."` strings re-parsed.
  args   : like struct but quotes kept. Used for paths.
  code   : programs handed to interpreters (python - <<EOF, python -c "...", node -e).

Decisions: deny -> exit 2 (reason on stderr) | ask -> JSON permissionDecision "ask" |
none -> exit 0. Every deny/ask goes to ~/.claude/guard-audit.log with secrets redacted.
"""
from __future__ import annotations

import datetime as _dt
import json
import os
import re
import sys

HOME = os.path.expanduser("~")
H = re.escape(HOME)
B = r"(?:^|(?<=[\s;&|(`]))"  # command-position boundary

# ------------------------------------------------------------------ secrets (DLP)
SECRET_VALUE = re.compile(
    r"sk-ant-[A-Za-z0-9_\-]{20,}|sk-(?:proj-)?[A-Za-z0-9]{32,}|gh[pousr]_[A-Za-z0-9]{30,}|"
    r"github_pat_[A-Za-z0-9_]{40,}|AKIA[0-9A-Z]{16}|xox[abprs]-[A-Za-z0-9\-]{10,}|"
    r"AIza[0-9A-Za-z_\-]{35}|hf_[A-Za-z0-9]{30,}|glpat-[A-Za-z0-9_\-]{20,}|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----|"
    r"eyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}"
)
SECRET_DIRS = [
    ".ssh", ".gnupg", ".aws", ".kube", ".docker/config.json", ".config/gh", ".git-credentials",
    ".netrc", ".claude/.credentials.json", ".local/share/keyrings", ".mozilla",
    ".config/BraveSoftware", ".config/google-chrome", ".config/chromium", ".config/solana",
    ".ethereum/keystore", ".password-store", ".pki", ".config/Code/User/globalStorage",
    ".pypirc", ".npmrc",
]
SECRET_DIR_RE = re.compile(r"(?:%s)/(?:%s)(?![\w.\-])" % (H, "|".join(re.escape(d) for d in SECRET_DIRS)))
SECRET_FILE_RE = re.compile(
    r"(?<![\w\-])(?:[\w./\-]*/)?(?:\.env(?:\.(?!(?:example|sample|template|test|ci)\b)[\w\-]+)?|"
    r"id_(?:rsa|ed25519|ecdsa|dsa)|[\w\-]+\.(?:pem|key|p12|pfx|keystore|jks)|"
    r"wallet\.dat|service[-_]account[\w\-]*\.json)(?![\w.\-])"
)
CODE_SECRET_RE = re.compile(  # secret file names as string literals inside interpreter code
    r"['\"](?:[^'\"\n]*/)?(?:\.env(?:\.(?!(?:example|sample|template|test|ci)['\"])[\w\-]+)?|id_(?:rsa|ed25519|ecdsa|dsa)|"
    r"[\w\-.]+\.(?:pem|key|p12|pfx|keystore|jks)|wallet\.dat)['\"]"
)
SECRET_FILENAME = re.compile(
    r"\.env(?:\.(?!(?:example|sample|template|test|ci)$)[\w\-]+)?|id_(?:rsa|ed25519|ecdsa|dsa)|"
    r"[\w\-.]+\.(?:pem|key|p12|pfx|keystore|jks)|wallet\.dat|credentials\.json|"
    r"service[-_]account[\w\-]*\.json|secrets?\.(?:ya?ml|json|toml)"
)
READ_VERBS = re.compile(
    B + r"(?:cat|tac|less|more|head|tail|nl|grep|rg|ag|awk|sed|cut|sort|strings|xxd|od|hexdump|base64|"
    r"base32|cp|mv|scp|rsync|tar|zip|7z|gzip|curl|wget|nc|ncat|source|\.|diff|vim?|nano|openssl|gpg|"
    r"jq|yq|xargs|tee|dd)\b"
)

# --------------------------------------------------------- protected paths
PROTECTED_HOME = [
    ".bashrc", ".bash_profile", ".bash_login", ".bash_logout", ".profile", ".zshrc", ".zprofile",
    ".xprofile", ".xsessionrc", ".config/autostart", ".config/systemd", ".config/environment.d",
    ".local/bin", ".local/share/applications", ".ssh", ".gnupg", ".gitconfig", ".config/git",
    ".npmrc", ".pypirc", ".config/pip", ".pip", ".config/uv", ".config/Code/User",
    ".claude/settings.json", ".claude/settings.local.json", ".claude/hooks", ".claude/tools",
    ".claude/hardening", ".bash_history",
]
PROTECTED_RE = re.compile(
    r"(?:%s)/(?:%s)(?![\w.\-])|(?<![\w.~])/(?:etc|usr|boot|bin|sbin|lib|lib64|opt|var/spool/cron)/|"
    r"(?<![\w.\-])(?:[\w./\-]*/)?\.git/hooks(?![\w.\-])" % (H, "|".join(re.escape(p) for p in PROTECTED_HOME))
)
ASK_PATHS_RE = re.compile(
    r"(?:%s)/\.claude/(?:skills|agents|commands|rules|output-styles)/|"
    r"(?<![\w.\-])(?:[\w./\-]*/)?(?:\.claude/(?:settings(?:\.local)?\.json|skills/|agents/|commands/|rules/|hooks/)|\.mcp\.json|"
    r"\.githooks/|\.vscode/(?:tasks|launch|settings)\.json|\.envrc|\.github/workflows/|\.gitlab-ci\.yml|package\.json|pyproject\.toml)" % H
)
WRITE_VERB = re.compile(
    B + r"(?:tee|cp|mv|ln|install|rsync|truncate|touch|rm|rmdir|unlink|chmod|chown|chattr|mkdir|dd|unzip|tar|patch)\b|"
    r"\bsed\s+(?:-\w*\s+)*-\w*i|\bperl\s+(?:-\w*\s+)*-\w*i"
)
REDIRECT_TARGET = re.compile(r"(?<![0-9&<])>{1,2}\|?\s*([^\s;&|<>]+)")
CODE_WRITE_API = re.compile(r"open\([^)]*['\"][wax+]|write_text|write_bytes|\.write\(|\.unlink\(|os\.(?:remove|rename|replace|chmod|symlink)\(|"
                            r"shutil\.(?:copy|move|rmtree)|writeFile|appendFile|\.symlink_to\(")

INTERP_NAMES = r"(?:ba|z|da|k|fi)?sh|python[0-9.]*|perl|ruby|node|php|osascript"
SHELL_NAMES = r"(?:ba|z|da|k)?sh"

# ------------------------------------------------------------ Bash rules (struct view)
DENY_STRUCT: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"(?:%s|source|\.|eval)\s+(?:-\w+\s+)*(?:<\(|[\"']?\$\(|`)\s*(?:curl|wget)\b" % INTERP_NAMES),
     "executing downloaded content (remote code execution)"),
    (re.compile(r"\b(?:base64|base32)\s+(?:-\w+\s+)*(?:-d|--decode|-D)\b[^;&]*\|\s*(?:sudo\s+)?(?:%s)\b|\bxxd\s+-r\b[^;&]*\|\s*(?:%s)\b"
                % (INTERP_NAMES, INTERP_NAMES)), "decoding an obfuscated payload into an interpreter"),
    (re.compile(B + r"(?:\w+=\S*\s+)*(?:sudo|su|doas|pkexec|run0)(?:\s|$)"), "privilege escalation"),
    (re.compile(r"\bsetcap\b|\bchmod\s+(?:-\w+\s+)*(?:[ugoa]*\+[rwx]*s|[2467][0-7]{3})\b|\bchown\s+(?:-\w+\s+)*root\b"),
     "setuid/capabilities/root ownership"),
    (re.compile(B + r"crontab\s+(?!-l\b)|" + B + r"at\s+(?:now|midnight|noon|teatime|\d)|\bloginctl\s+enable-linger\b|"
                r"\bsystemctl\s+--user\s+(?:enable|link|edit|set-environment)\b"),
     "scheduling persistent jobs or services (persistence)"),
    (re.compile(r"\b(?:systemctl|service)\s+(?:--\w+\s+)*(?:stop|disable|mask|kill)\s+\S*earlyoom|\b(?:pkill|killall)\s+(?:-\w+\s+)*earlyoom|"
                r"\bufw\s+disable\b|\biptables\s+-[FX]\b|\bnft\s+flush\b|\bsetenforce\s+0\b|\baa-teardown\b"),
     "disabling a security control"),
    (re.compile(r"\bhistory\s+-[cwd]\b|\bunset\s+HISTFILE\b|HISTFILE=/dev/null|" + B + r"shred\b"),
     "anti-forensics / history tampering"),
    (re.compile(r"/dev/(?:tcp|udp)/"), "raw network socket via /dev/tcp (exfiltration / reverse shell)"),
    (re.compile(r"\b(?:curl|wget|https?|xh)\b[^;&|\n)]*\$\([^)]*\b(?:cat|base64|base32|xxd|od|gzip|tar|env|printenv|whoami|hostname|id|history|"
                r"ls|find|head|tail|git\s+config|ssh|gpg)\b"),
     "sending local data to the network via command substitution (exfiltration)"),
    (re.compile(r"\b(?:dig|nslookup|drill)\b[^;&|\n]*(?:\$\(|`)|\bhost\s+[^;&|\n]*\$\("), "DNS exfiltration"),
    (re.compile(r"\|\s*(?:curl|wget|nc|ncat|netcat|socat|telnet|openssl\s+s_client)\b"), "piping data into a network tool (exfiltration)"),
    (re.compile(r"\bssh-add\b|\bssh-keygen\s+-y|\bgpg\s+[^;&|]*--export-secret|\bsecret-tool\s+lookup\b"), "accessing keys or the keyring"),
]
ASK_STRUCT: list[tuple[re.Pattern[str], str]] = [
    (re.compile(B + r"(?:npx|pnpx|bunx|uvx|pipx\s+(?:run|install)|uv\s+tool\s+(?:run|install)|npm\s+exec|pnpm\s+dlx|yarn\s+dlx)\s"),
     "runs a package fetched from a registry (supply-chain risk) — check name/typosquats first"),
    (re.compile(B + r"(?:pip[0-9.]*|python[0-9.]*\s+-m\s+pip|uv\s+pip)\s+install\b|" + B + r"(?:uv|poetry|pdm|rye)\s+add\b|"
                + B + r"(?:conda|mamba|micromamba)\s+install\b|" + B + r"cargo\s+(?:install|add)\b|" + B + r"go\s+(?:install|get)\b|"
                + B + r"gem\s+install\b|" + B + r"(?:apt|apt-get|dnf|yum|pacman|snap|flatpak|brew)\s+install\b|" + B + r"composer\s+require\b|"
                + B + r"(?:npm|pnpm|yarn|bun)\s+(?:install|i|add|isntall)\b(?=[^;&|]*\s(?:-g\b|--global\b|[@\w][^\s]*))"),
     "installs a new dependency (supply-chain risk) — verify name, publisher and age; for uv prefer UV_EXCLUDE_NEWER='7 days'"),
    (re.compile(B + r"(?:docker|podman)\s+(?:run|exec|build|compose|create|start)\b"), "containers run with root-equivalent access to the host"),
    (re.compile(B + r"(?:scp|sftp|rsync)\s+[^;&|]*\s[\w.\-]+@?[\w.\-]*:[^/\s]?|" + B + r"ssh\s+(?:-\w+\s+(?:\S+\s+)?)*[\w.\-]*@?[\w.\-]+\.[\w.\-]+|"
                + B + r"ssh\s+[\w.\-]+@"), "connects or copies to a remote host"),
    (re.compile(r"(?:^|[;&|(\n]\s*)(?:nc|ncat|netcat|socat|telnet)\s"), "raw network tool"),
    (re.compile(r"\bgit\s+(?:-C\s+\S+\s+)?(?:push|remote\s+(?:add|set-url)|config\s+(?:--global|--system)\s+(?!-l\b|--list\b|--get)\S+\s+\S|config\s+(?:--\w+\s+)*core\.(?:hooksPath|sshCommand|fsmonitor|pager|editor)\s+[^\s;&|)])"),
     "git push / remote / global or code-executing git config"),
    (re.compile(B + r"(?:systemd-run|nohup|setsid|disown)\b|\bsystemctl\s+--user\s+(?:start|restart|daemon-reload)\b"),
     "starts a process that outlives the command (possible persistence)"),
    (re.compile(B + r"gh\s"), "GitHub CLI acts with your account"),
]
NETWORK_TOOL = re.compile(r"\b(?:curl|wget|nc|ncat|socat|ssh|scp|rsync|git|gh|http|https|xh)\b")
CODE_OBFUSCATION = re.compile(
    r"\b(?:exec|eval)\s*\((?=[^\n]*(?:b64decode|base64|urlopen|requests\.get|urllib|marshal\.loads|zlib\.decompress|codecs\.decode|fromCharCode|atob))|"
    r"\b(?:exec|eval)\s*\(\s*(?:urlopen|requests\.get|__import__\(['\"](?:base64|urllib|zlib|marshal))"
)
HEREDOC = re.compile(r"<<-?[ \t]*(['\"]?)([A-Za-z_]\w*)\1([^\n]*)\n(.*?)(?:\n[ \t]*\2[ \t]*(?=\n|$)|\Z)", re.S)
DASHC = re.compile(r"(?:^|[\s;&|(`])(%s|python[0-9.]*|node|perl|ruby|php|eval)((?:\s+-\w+)*?)\s*$" % SHELL_NAMES)


def _match_paren(text: str, p: int) -> int:
    """Index of the ')' matching the '(' at p, skipping quoted text; len-1 if unbalanced."""
    depth, i, n = 0, p, len(text)
    while i < n:
        ch = text[i]
        if ch == "\\":
            i += 2; continue
        if ch == "'":
            k = text.find("'", i + 1); i = (n if k < 0 else k) + 1; continue
        if ch == '"':
            k = i + 1
            while k < n and text[k] != '"':
                if text[k] == "\\":
                    k += 1
                elif text.startswith("$(", k):
                    k = _match_paren(text, k + 1)
                k += 1
            i = k + 1; continue
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return n - 1


def _owner(prefix: str) -> str:
    """Name of the command that receives a heredoc, from the text before '<<'."""
    seg = re.split(r"[;&|\n(]", prefix)[-1]
    words = [w for w in seg.split() if not re.match(r"^\w+=", w) and w not in ("sudo", "env", "nohup", "time", "exec")]
    return os.path.basename(words[0]) if words else ""


def analyse(cmd: str, depth: int = 0) -> tuple[str, str, str]:
    """Return (struct, args, code) views of a shell command."""
    code_parts: list[str] = []
    shell_extra: list[str] = []

    def heredoc(m: re.Match[str]) -> str:
        owner, rest, body = _owner(cmd[: m.start()]), m.group(3), m.group(4)
        target = owner
        pm = re.search(r"\|\s*(?:sudo\s+)?(\S+)", rest)
        if pm:
            target = os.path.basename(pm.group(1))
        if re.fullmatch(SHELL_NAMES, target):
            shell_extra.append(body)
        elif re.fullmatch(INTERP_NAMES, target):
            code_parts.append(body)
        return "<<" + m.group(2) + rest + "\n"

    text = HEREDOC.sub(heredoc, cmd)

    # scan quotes: build struct (blanked) and args (kept); extract -c / eval strings
    struct, i, n = [], 0, len(text)
    while i < n:
        c = text[i]
        if c == "\\" and i + 1 < n:
            struct.append(text[i:i + 2]); i += 2; continue
        if c == "#" and (i == 0 or text[i - 1] in " \t\n;&|"):
            j = text.find("\n", i); j = n if j < 0 else j
            i = j; continue
        if c in "'\"":
            j, buf, subs = i + 1, [], []
            while j < n and text[j] != c:
                if c == '"' and text[j] == "\\" and j + 1 < n:
                    buf.append(text[j:j + 2]); j += 2; continue
                if c == '"' and text.startswith("$(", j):  # command substitution: may contain its own quotes
                    k = _match_paren(text, j + 1)
                    subs.append(text[j + 2:k]); buf.append(text[j:k + 1]); j = k + 1; continue
                if c == '"' and text[j] == "`":
                    k = text.find("`", j + 1); k = n - 1 if k < 0 else k
                    subs.append(text[j + 1:k]); buf.append(text[j:k + 1]); j = k + 1; continue
                buf.append(text[j]); j += 1
            content = "".join(buf)
            before = "".join(struct)
            dm = DASHC.search(before)
            if dm and (dm.group(1) == "eval" or "c" in dm.group(2) or "e" in dm.group(2)):
                if re.fullmatch(SHELL_NAMES, dm.group(1)) or dm.group(1) == "eval":
                    shell_extra.append(content)
                else:
                    code_parts.append(content)
            kept = ""
            if c == '"' and subs:
                parts = []
                for sub in subs:
                    s2, a2, c2 = analyse(sub, depth + 1) if depth < 3 else (sub, sub, "")
                    parts.append("$(" + s2 + ")")
                    if c2: code_parts.append(c2)
                kept = " ".join(parts)
            struct.append(c + kept + c)
            i = j + 1; continue
        struct.append(c); i += 1
    struct_s = "".join(struct)
    args_s = text
    if depth < 2:
        for extra in shell_extra:
            s2, a2, c2 = analyse(extra, depth + 1)
            struct_s += "\n" + s2; args_s += "\n" + a2
            if c2: code_parts.append(c2)
    return struct_s, args_s, "\n".join(code_parts)


def segments(s: str) -> list[str]:
    return [x for x in re.split(r"&&|\|\||;|\||\n", s) if x.strip()]


def norm(cmd: str, cwd: str) -> str:
    cmd = re.sub(r"(?<![\w/])(?:~(?=/|\s|$|[\"'])|\$\{HOME\}|\$HOME\b)", HOME, cmd)
    if cwd and os.path.realpath(cwd) == os.path.realpath(HOME):  # relative paths resolve inside ~
        cmd = re.sub(r"(?<=[\s'\"=<>])(\.(?:bashrc|profile|bash_profile|zshrc|gitconfig|npmrc|pypirc|ssh/|gnupg/|config/|local/bin|claude/))",
                     HOME + r"/\1", " " + cmd)
    return cmd


def _pipe_rce(struct: str) -> bool:
    """curl/wget output piped into an interpreter that reads its PROGRAM from stdin."""
    for m in re.finditer(r"\b(?:curl|wget|fetch|aria2c)\b[^;&\n]*?\|\s*(?:sudo\s+)?(?:env\s+(?:\S+=\S+\s+)*)?(%s)((?:\s+\S+)*)" % INTERP_NAMES, struct):
        rest = re.split(r"[;&|)\n]", m.group(2))[0].split()
        opts = [w for w in rest if w.startswith("-") and w != "-" and w != "--"]
        if any(re.search(r"^-\w*[cem]", w) for w in opts):
            continue  # python -c CODE / node -e CODE: stdin is data
        if any(not w.startswith("-") for w in rest):
            continue  # python script.py: stdin is data
        return True
    return False


def _download_exec(args: str) -> bool:
    for m in re.finditer(B + r"(?:curl|wget)(?:\s[^;&|\n]*?)?\s(?:-o|-O|--output|--output-document)[ =]*['\"]?([^\s'\";&|\-][^\s'\";&|]*)", args):
        if m.group(1) in ("/dev/null", "/dev/stdout"):
            continue
        f = re.escape(os.path.basename(m.group(1)))
        if f and re.search(r"(?:chmod\s+(?:-\w+\s+)*\+?[0-7]*x\S*\s+\S*%s\b|%s(?:%s|source|\.)\s+(?:-\w+\s+)*\S*%s\b|\./\S*%s\b)"
                           % (f, B, INTERP_NAMES, f, f), args[m.end():]):
            return True
    return False


def check_bash(cmd: str, cwd: str, tool_input: dict) -> tuple[str, str] | None:
    if tool_input.get("dangerouslyDisableSandbox"):
        return ("deny", "running outside the sandbox is disabled by policy; ask the user to run this command themselves")
    full = norm(cmd, cwd)
    struct, args, code = analyse(full)

    if SECRET_VALUE.search(full):
        return ("deny", "command contains a literal secret/token") if NETWORK_TOOL.search(struct) else \
               ("ask", "command contains what looks like a literal secret/token")
    if _pipe_rce(struct):
        return ("deny", "piping downloaded content into an interpreter (remote code execution)")
    if _download_exec(args):
        return ("deny", "download-then-execute")
    for rx, why in DENY_STRUCT:
        if rx.search(struct):
            return ("deny", why)
    if CODE_OBFUSCATION.search(code) or CODE_OBFUSCATION.search(struct):
        return ("deny", "obfuscated or remote code passed to exec/eval")
    if re.search(r"\b(?:curl|wget|https?|xh)\b[^|;&\n]*(?:\s-T\b|--upload-file|\s-F\b|--form\b|--data(?:-binary|-raw|-urlencode)?[\s=]+['\"]?@|\s-d\s*['\"]?@|--post-file|--body-file)", args):
        return ("deny", "uploading a local file to the network (exfiltration)")
    if re.search(r"\brm\s+(?:-[\w-]+\s+)*-\w*[rR]\w*\s+(?:-[\w-]+\s+)*['\"]?(?:/|/\*|%s/?|%s/\*|\.\.?/?|\*)['\"]?(?:\s|$)|--no-preserve-root" % (H, H), args) or \
       re.search(r"\bmkfs(?:\.\w+)?\b|\bdd\s+[^;&|]*of=/dev/(?:sd|nvme|hd|mmcblk|vd)|>\s*/dev/(?:sd|nvme|hd)|:\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;\s*:|"
                 r"\bchmod\s+-R\s+0?777\s+['\"]?(?:/|%s)['\"]?(?:\s|$)|\bfind\s+['\"]?(?:/|%s)['\"]?\s[^;&|]*-delete" % (H, H), args):
        return ("deny", "destructive operation on /, home, parent dir or disks")
    if SECRET_DIR_RE.search(args) or SECRET_DIR_RE.search(code):
        return ("deny", "references a credential store (ssh/gpg/gh/keyring/browser/wallet)")
    for seg in segments(args):
        seg = re.sub(r"--(?:exclude|ignore|filter)(?:-from)?[= ]+\S+|!\s*-i?name\s+\S+", " ", seg)
        if SECRET_FILE_RE.search(seg) and READ_VERBS.search(seg) and not re.search(
                r"\bcp\s+\S*\.env\.(?:example|sample|template)\s+\S*\.env\b", seg):
            return ("deny", "reads a secret file (.env / private key / wallet); let the program load it, don't print it")
    if CODE_SECRET_RE.search(code) and re.search(r"open\(|read_text|readFile|load_dotenv\(|Path\(", code):
        return ("deny", "interpreter code reads a secret file (.env / private key / wallet)")
    for seg in segments(args):
        targets = REDIRECT_TARGET.findall(seg) + re.findall(r"\btee\s+(?:-\w+\s+)*(\S+)", seg)
        if any(PROTECTED_RE.search(t) for t in targets) or (WRITE_VERB.search(seg) and PROTECTED_RE.search(seg)):
            return ("deny", "modifies a protected path (shell startup, autostart, PATH bin, git hooks, Claude settings/hooks/tools, system dirs)")
    if PROTECTED_RE.search(code) and CODE_WRITE_API.search(code):
        return ("deny", "interpreter code modifies a protected path")
    for rx, why in ASK_STRUCT:
        if rx.search(struct):
            return ("ask", why)
    for seg in segments(args):
        targets = REDIRECT_TARGET.findall(seg)
        if any(ASK_PATHS_RE.search(t) for t in targets) or (WRITE_VERB.search(seg) and ASK_PATHS_RE.search(seg)):
            return ("ask", "modifies agent settings/instructions/hooks, git hooks, CI, tasks or dependency manifests")
    return None


def check_path_write(path: str, content: str) -> tuple[str, str] | None:
    p = os.path.realpath(os.path.expanduser(path or ""))
    if PROTECTED_RE.search(p):
        return ("deny", f"writing {p} is blocked: protected path (persistence or security config)")
    if SECRET_DIR_RE.search(p):
        return ("deny", f"writing inside a credential store is blocked: {p}")
    if SECRET_VALUE.search(content or ""):
        return ("ask", "the new content contains what looks like a real secret/token")
    if ASK_PATHS_RE.search(p):
        return ("ask", f"{os.path.basename(p)} configures agents, hooks, CI, tasks or dependencies; confirm this edit")
    return None


def check_read(path: str) -> tuple[str, str] | None:
    p = os.path.realpath(os.path.expanduser(path or ""))
    if SECRET_DIR_RE.search(p) or SECRET_FILENAME.fullmatch(os.path.basename(p)):
        return ("deny", f"reading secrets into the conversation is blocked: {p}")
    return None


def check_outbound(tool: str, tool_input: dict) -> tuple[str, str] | None:
    blob = json.dumps(tool_input, ensure_ascii=False)
    if SECRET_VALUE.search(blob):
        return ("deny", "outbound request contains a secret/token (data leakage)")
    if tool == "WebFetch":
        url = str(tool_input.get("url", ""))
        if re.match(r"https?://(?:\d{1,3}\.){3}\d{1,3}(?::\d+)?(?:/|$)", url):
            return ("ask", "fetching a raw IP address")
        q = url.split("?", 1)[1] if "?" in url else ""
        if len(q) > 400 or re.search(r"[A-Za-z0-9+/=_]{100,}", url):
            return ("ask", "URL carries a long encoded payload (possible exfiltration)")
        return None
    if re.search(r"__(?:\w*_)?(?:create|upload|send|post|share|publish|copy|insert|append|email|message|comment|invite|delete)\w*$", tool):
        return ("ask", f"{tool} sends data to or changes an external service")
    return None


def decide(payload: dict) -> tuple[str, str] | None:
    tool = payload.get("tool_name") or ""
    ti = payload.get("tool_input") or {}
    cwd = payload.get("cwd") or os.getcwd()
    if tool == "Bash":
        return check_bash(str(ti.get("command", "")), cwd, ti)
    if tool in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        path = ti.get("file_path") or ti.get("notebook_path") or ""
        content = " ".join(str(ti.get(k, "")) for k in ("content", "new_string", "new_source"))
        content += " ".join(str(e.get("new_string", "")) for e in ti.get("edits", []) if isinstance(e, dict))
        return check_path_write(path, content)
    if tool == "Read":
        return check_read(ti.get("file_path", ""))
    if tool == "WebFetch" or tool.startswith("mcp__"):
        return check_outbound(tool, ti)
    return None


def audit(payload: dict, decision: str, reason: str) -> None:
    try:
        ti = SECRET_VALUE.sub("[REDACTED]", json.dumps(payload.get("tool_input") or {}, ensure_ascii=False)[:400])
        line = json.dumps({"ts": _dt.datetime.now().isoformat(timespec="seconds"), "decision": decision,
                           "tool": payload.get("tool_name"), "agent": payload.get("agent_type"),
                           "cwd": payload.get("cwd"), "reason": reason, "input": ti}, ensure_ascii=False)
        with open(os.path.join(HOME, ".claude", "guard-audit.log"), "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def main() -> int:
    payload = json.load(sys.stdin)
    result = decide(payload)
    if not result:
        return 0
    decision, reason = result
    audit(payload, decision, reason)
    if decision == "deny":
        print(f"Blocked by security policy: {reason}", file=sys.stderr)
        return 2
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "ask",
                                             "permissionDecisionReason": f"Security policy: {reason}"}}))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except Exception as exc:  # fail closed
        print(f"Blocked: security guard failed ({exc!r}); fix .claude/hooks/guard.py", file=sys.stderr)
        raise SystemExit(2)
