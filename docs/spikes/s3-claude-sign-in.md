# Finding: Claude sign-in in a container (spike S3)

Status: **Finding**, measured on one laptop; the other founder's run is pending. Date: 2026-12-30
Question and method: [M0 spec](../specs/m0-foundation.md) §5, S3. Code: [`spikes/claude-sign-in/`](../../spikes/claude-sign-in/README.md).

## Answer

Yes. A headless Claude Agent SDK session works inside a container with the founder's own token and keeps working after a restart and in a new container. No API key is used.

## Measured

Setup: `claude-agent-sdk` 0.2.205, Python 3.12, non-root user, all Linux capabilities dropped, 2 GB memory limit, Claude Code's built-in tools turned off, one test MCP tool. The token comes from `claude setup-token` and is mounted as a Compose secret.

| Case | Result | Time |
|---|---|---|
| Valid token, first run | Answer correct, tool called once | 3.3 s |
| Valid token, same container restarted | Answer correct, tool called once | 3.0 s |
| Valid token, new container | Answer correct, tool called once | 3.0 s |
| No token | Our code stops with `token_missing` | immediate |
| Invalid token | The SDK reports `authentication_failed` | 3.6 s |

Peak memory of the SDK's `claude` process: about 155 MB for one short question. This is not the whole container and not a long session. Anthropic suggests 1 GiB per agent as a starting point [1], so S1 should leave room for that.

## What it means

- ai-brain needs no stored login state. The token file is enough, so no volume for Claude credentials is needed.
- `authentication_failed` can trigger the degraded mode ([diagram 10](../architecture/diagrams/10-seq-ai-unavailable.md)).
- The token lasts one year [2]. Each founder renews their own.
- Each founder needs their own Claude account: the consumer terms do not allow sharing login information or credentials [3].

## Not covered

- A token that really expired. Only a missing and an invalid one were tested.
- MCP over HTTP to a separate `mcp-tools` container. The test tool ran inside the same process.
- Long conversations, parallel sessions and usage limits.

## Terms of use

The risk accepted in [ADR 0004](../adr/0004-ai-through-founders-claude-sign-in.md) still applies. Anthropic says Agent SDK use with a plan sign-in draws from the subscription limits [4], and also that developers building products should use an API key [5]. Our use stays local and personal, each founder with their own token (D11, D25, D37).

## Sources (opened 2026-12-30)

1. Hosting the Agent SDK: https://code.claude.com/docs/en/agent-sdk/hosting
2. Authentication: https://code.claude.com/docs/en/authentication
3. Consumer Terms, section 2: https://www.anthropic.com/legal/consumer-terms
4. Agent SDK with a Claude plan: https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan
5. Legal and compliance: https://code.claude.com/docs/en/legal-and-compliance
