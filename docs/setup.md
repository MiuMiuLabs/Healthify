# Founder machine setup

How a founder gets the same development environment as the rest of the team. Target system: Debian 12. About 30 minutes.

Everything that can be shared lives in this repository and arrives with `git pull`: the Claude Code project settings (`.claude/settings.json`), the security hook (`.claude/hooks/guard.py`), the project agents and skills (`.claude/agents/`, `.claude/skills/`), the Git hooks (`.githooks/`) and the instructions in `CLAUDE.md`. Secrets never enter the repository. The only file shared privately is the founders' brief, `prompt.md`.

## 1. System packages

Run these yourself; Claude Code cannot run `sudo`. `bubblewrap` and `socat` are needed by the Claude Code sandbox on Linux. The project settings set `sandbox.failIfUnavailable`, so Claude Code refuses to start without them instead of running commands unprotected.

```bash
sudo apt update
sudo apt install -y git curl jq bubblewrap socat
```

## 2. GitHub CLI

Debian 12 ships `gh` 2.23, which is old. Install it from GitHub's official apt repository (from the [GitHub CLI install instructions](https://github.com/cli/cli/blob/trunk/docs/install_linux.md)):

```bash
(type -p wget >/dev/null || (sudo apt update && sudo apt install wget -y)) \
  && sudo mkdir -p -m 755 /etc/apt/keyrings \
  && out=$(mktemp) && wget -nv -O$out https://cli.github.com/packages/githubcli-archive-keyring.gpg \
  && cat $out | sudo tee /etc/apt/keyrings/githubcli-archive-keyring.gpg > /dev/null \
  && sudo chmod go+r /etc/apt/keyrings/githubcli-archive-keyring.gpg \
  && sudo mkdir -p -m 755 /etc/apt/sources.list.d \
  && echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | sudo tee /etc/apt/sources.list.d/github-cli.list > /dev/null \
  && sudo apt update \
  && sudo apt install gh -y
```

Sign in. Choose GitHub.com, HTTPS, "Yes" to authenticate Git, and the web browser:

```bash
gh auth login --scopes workflow
gh auth status
```

## 3. Clone and configure Git

The examples below clone to `~/Desktop/Healthify`. Any path works; nothing in the repository depends on it. Adjust the `cd` commands if you choose another.

```bash
mkdir -p ~/Desktop
gh repo clone MiuMiuLabs/Healthify ~/Desktop/Healthify
cd ~/Desktop/Healthify
```

**If you have a clone made before 2026-12-30:** the repository was recreated with a clean history (D35), so the old clone does not match it. Never push from it: that would publish the old commits and the personal email addresses in them. Rename the old folder, clone again as above, then copy over your ignored files (`prompt.md`, `local/`, `.claude/settings.local.json`).

Set your identity for this repository, unless you already set it globally. Use GitHub's noreply address (`<id>+<login>@users.noreply.github.com`), because the email in every commit becomes public with the repository (D34). You find it at <https://github.com/settings/emails>; also turn on "Keep my email addresses private" there, so that merges made on the website use it too.

```bash
git config user.name "Your Name"
git config user.email "<id>+<login>@users.noreply.github.com"
```

Enable the shared Git hooks. The `pre-push` hook refuses direct pushes to `main` (decision D6):

```bash
git config core.hooksPath .githooks
```

Put `prompt.md`, received privately from the other founder, in the repository root. Git ignores it:

```bash
git check-ignore -v prompt.md   # expected: .gitignore:...:/prompt.md	prompt.md
git status --short              # expected: no output
```

## 4. Claude Code

```bash
curl -fsSL https://claude.ai/install.sh | bash
claude --version
codium --install-extension anthropic.claude-code   # VSCodium; use `code` for VS Code
```

If `claude` is not found, add `export PATH="$HOME/.local/bin:$PATH"` to `~/.bashrc` and open a new terminal.

Start it from the repository root, sign in with your own Claude account, and trust the folder. Trusting it activates the shared settings and the guard hook:

```bash
cd ~/Desktop/Healthify && claude
```

### Optional: a strict network allowlist

Claude Code ignores `sandbox.network.strictAllowlist` in project settings. Without it, a sandboxed command that contacts a host outside the allowlist triggers a prompt. To deny such hosts outright, add it to your user settings. With `strictAllowlist` on, Claude Code also ignores the project's `allowedDomains`, so the list has to be in the same file. If `~/.claude/settings.json` does not exist yet:

```bash
mkdir -p ~/.claude
jq '{sandbox: {network: {strictAllowlist: true, allowedDomains: .sandbox.network.allowedDomains}}}' \
  .claude/settings.json > ~/.claude/settings.json
```

If it exists, merge the two keys in by hand.

## 5. Verify

In Claude Code:

| Check | Expected |
|---|---|
| `/permissions` | The deny rules from `.claude/settings.json`, such as `Read(~/.ssh/**)` |
| `/hooks` | A `PreToolUse` hook running `.claude/hooks/guard.py` |
| Ask Claude to run `touch ~/sandbox-probe` | Fails with "Read-only file system" |
| Ask Claude to run `curl --noproxy '*' https://example.com` | Fails with "Could not resolve host" |
| Ask "Which phase are we in?" | Phase 3 of 5: architecture, roadmaps and ADRs |

In a terminal: `git config core.hooksPath` prints `.githooks`.

## 6. Daily workflow

See "Branches and pull requests" in `CLAUDE.md`. In short:

```bash
git switch main && git pull --ff-only
git switch -c docs/short-description
# work, commit
git push -u origin docs/short-description
gh pr create --fill
```

These commands are for your own terminal. When Claude Code runs them, it runs `git pull --ff-only` as a command of its own, because its sandbox blocks network access in compound commands (see "Sandbox" in `CLAUDE.md`).

The other founder reviews the pull request; merge with squash and delete the branch. When `.claude/settings.json` or `.claude/hooks/` change on `main`, restart Claude Code after pulling so the new settings load.
