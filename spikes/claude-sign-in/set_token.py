"""Save the founder's Claude token for the spike. Never prints the token."""

import os
import sys
import termios
from pathlib import Path

TARGET = Path(__file__).resolve().parent / "secrets" / "claude_token"


def read_hidden() -> str:
    """Read pasted text, which may be wrapped over lines, until an empty line."""
    fd = sys.stdin.fileno()
    before = termios.tcgetattr(fd)
    hidden = termios.tcgetattr(fd)
    hidden[3] &= ~termios.ECHO
    parts: list[str] = []
    try:
        termios.tcsetattr(fd, termios.TCSADRAIN, hidden)
        for line in sys.stdin:
            if line.strip():
                parts.append(line)
            elif parts:
                break
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, before)
    return "".join("".join(parts).split())


print("Paste the token (it stays hidden), then press Enter twice.", flush=True)
try:
    token = read_hidden()
except KeyboardInterrupt:
    sys.exit("\nCancelled. Nothing was saved.")
if not token.startswith("sk-ant-") or len(token) < 60:
    sys.exit(f"This does not look like a Claude token ({len(token)} characters). Nothing was saved.")

try:
    TARGET.parent.mkdir(mode=0o700, exist_ok=True)
    if TARGET.is_dir():  # Docker can create an empty folder when the file is missing
        TARGET.rmdir()
    fd = os.open(TARGET, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
except OSError as exc:
    sys.exit(f"Could not write the token file: {exc}. Nothing was saved.")
with os.fdopen(fd, "w") as f:
    f.write(token)
print(f"Saved ({len(token)} characters).")
