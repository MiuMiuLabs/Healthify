"""Spike S3: does the Agent SDK work in a container with the founder's own token?

Prints one JSON line. Never prints the token.
Exit codes: 0 ok, 1 unexpected result, 2 sign-in missing or rejected.
"""

import asyncio
import json
import resource
import sys
import time
from pathlib import Path

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ResultMessage,
    create_sdk_mcp_server,
    query,
    tool,
)

TOKEN_FILE = Path("/run/secrets/claude_token")
EXPECTED = "137"
calls = 0


@tool("lookup_kcal", "Return the kcal of a test food", {"food": str})
async def lookup_kcal(args):
    global calls
    calls += 1
    return {"content": [{"type": "text", "text": f"{args['food']}: {EXPECTED} kcal"}]}


async def main() -> int:
    token = TOKEN_FILE.read_text().strip() if TOKEN_FILE.is_file() else ""
    if not token:
        print(json.dumps({"ok": False, "error": "token_missing"}))
        return 2

    options = ClaudeAgentOptions(
        env={"CLAUDE_CODE_OAUTH_TOKEN": token},
        tools=[],  # no built-in tools: no shell, no files, no web
        mcp_servers={"spike": create_sdk_mcp_server("spike", tools=[lookup_kcal])},
        allowed_tools=["mcp__spike__lookup_kcal"],
        setting_sources=[],
        max_turns=4,
    )
    start = time.monotonic()
    text, error, result = "", None, None
    try:
        async for message in query(
            prompt="Use the lookup_kcal tool for 'test apple' and reply with the number only.",
            options=options,
        ):
            if isinstance(message, AssistantMessage):
                error = message.error or error
                text += "".join(getattr(b, "text", "") for b in message.content)
            elif isinstance(message, ResultMessage):
                result = message
    except Exception as exc:  # the SDK may raise after reporting the error
        error = error or type(exc).__name__

    ok = error is None and result is not None and not result.is_error
    ok = ok and calls > 0 and EXPECTED in text
    print(
        json.dumps(
            {
                "ok": ok,
                "error": error,
                "tool_calls": calls,
                "seconds": round(time.monotonic() - start, 1),
                "cli_peak_mb": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss // 1024,
            }
        )
    )
    if error == "authentication_failed":
        return 2
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
