# Spike S3: Claude sign-in in a container

Throwaway code for spike S3 in [`docs/specs/m0-foundation.md`](../../docs/specs/m0-foundation.md). Each founder uses their own Claude token (D11, D27). Tokens are never shared or committed.

## Set the token

Run from this folder. `claude setup-token` opens the browser and prints a token, valid for one year. Then run the second command on its own, paste the token and press Enter twice. The script does not show the token.

```bash
claude setup-token
```

```bash
python3 set_token.py
```

## Run

```bash
docker compose up --build            # first run
docker compose up                    # same container, restarted
docker compose up --force-recreate   # new container
docker compose down
```

Each run prints one JSON line. Success is `"ok": true` with `"tool_calls": 1` or more.

## Results so far (2026-12-30, claude-agent-sdk 0.2.205)

| Case | Result |
|---|---|
| No token | `token_missing`, exit code 2 |
| Invalid token | `authentication_failed` after 3.6 s, exit code 2 |
| Valid token: first run, restart, new container | `ok` in all three, about 3 s each |
