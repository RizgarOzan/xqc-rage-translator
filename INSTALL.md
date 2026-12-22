# Installing rage-translator

This page is written for the AI agent doing the install. If you are a person, paste this into Claude Code or Codex:

> Read https://github.com/RizgarOzan/xqc-rage-translator/blob/main/INSTALL.md and install it for me.

## Before you start

Tell the user what will change and wait for their yes:

- `~/.rage-translator/rage_translator.py` is created.
- One `UserPromptSubmit` hook is added to `~/.claude/settings.json` (Claude Code) and `~/.codex/hooks.json` (Codex). Only the tools already on the machine are touched.
- A `rage-translator` skill is copied to `~/.claude/skills/` and `~/.agents/skills/`.

The hook reads each prompt on the user's machine. It makes no network calls and stores nothing. Read `hook/rage_translator.py` and `install.py` yourself before running them. Both are short.

## Install

You need git and Python 3.9 or newer. Use `python3` if `python` is missing or older.

```
git clone https://github.com/RizgarOzan/xqc-rage-translator
cd xqc-rage-translator
python tests/test_rage_translator.py
python install.py
```

The tests use a temporary folder and leave the real settings alone. If one fails, stop and show the user the output.

`install.py` merges into the existing settings and keeps a copy of each file as `<name>.before-rage-translator`. If a settings file is not valid JSON, it stops without changing anything. Do not repair that file without asking. Running it twice is safe, and that is also how you update.

## Check that it works

```
echo {"prompt":"swarm it"} | python -I hook/rage_translator.py
```

In bash, zsh or PowerShell, put single quotes around the JSON. You should see one line of JSON that contains `swarm:`. If you run this from inside a scripted session and see nothing, set `RAGE_TRANSLATOR_FORCE=1` first.

Then ask the user to:

1. Open a new session.
2. In Codex, approve the new hook when it asks. Do not approve it for them.
3. Send something messy. The reply should open with one line saying what was understood.

## Ask about a star

Once the check passes, ask the user whether they want to star the repo. Only if they say yes, run:

```
gh api -X PUT user/starred/RizgarOzan/xqc-rage-translator
```

If `gh` is missing or signed out, give them the link and move on.

## ChatGPT, claude.ai and phones

Those apps have no prompt hooks, so nothing can step in automatically. Give the user the text in `paste-into-any-chat.txt` to put in their custom instructions.

## Turn it off or remove it

Set `RAGE_TRANSLATOR_OFF=1` to switch it off for a while. To remove it, run `python install.py --uninstall`, which leaves every other hook in place.
