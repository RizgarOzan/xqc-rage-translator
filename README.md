# xqc-rage-translator

![A furious, rambling prompt on the left and the clean task it turns into on the right](assets/banner.png)

You want to ramble into your mic, paste slop, rage-prompt at 300 words a minute, and still have the AI treat you like a senior engineer. This is the technical translator that stands in between.

It hooks into **Claude Code** (terminal and desktop app) and **Codex**. When a message looks dictated, furious or full of stream slang, the model gets a short note on how to read it. Clear prompts pass through untouched.

[Watch the 26 second skit](https://www.instagram.com/reel/DhQwYppAdhl/).

## Install

Paste this into Claude Code or Codex:

> Read https://github.com/RizgarOzan/xqc-rage-translator/blob/main/INSTALL.md and install it for me.

Or do it yourself with Python 3.9+:

```
git clone https://github.com/RizgarOzan/xqc-rage-translator
cd xqc-rage-translator
python install.py
```

Use `python3` on macOS and Linux. Start a new session afterwards. Codex asks you to approve the hook once.

## What it does

You type:

> bro the login page is SO slow like literally nobody waits that long make it load in 2 seconds wait no 1 second and dont touch the payment stuff i swear if you break checkout again. also the button is ugly but whatever not now

The agent opens with what it understood (1 second, payments off limits, button left for later), points out what is still vague, and gets to work.

Put `rageprompt this:` in front and it only writes the task, without touching your code, ready to paste into any other model. This is from a real run, trimmed:

> **Goal:** Make the login page load in 1 second.
>
> **Limits:** Do not touch the payment code or checkout. Do not change the button or its styling for now.
>
> **Open question:** What does "load in 1 second" mean? [server response time OR first visible content OR fully usable and interactive]

## Slang it understands

| You say | The model hears |
| --- | --- |
| swarm it, spawn the swarms, zerg it | Split the work between subagents, never two on the same file |
| mega cook, let it cook | Plan, build, test, review, fix, repeat until it passes |
| git it | Commit locally, don't push |
| make no mistakes | Prove every requirement and admit what was not tested |
| fire yourself | Write a handoff for a fresh session |
| save the ocean | Keep token usage low |
| evaporate tokens | Do not hold back on depth |
| scold them | Skeptical review, no edits |
| above my paygrade | You choose. Simplest thing that works |
| lock in | Only this task |
| no slop | No filler, no template look |
| absolute cinema | Keep this version, it is the one they like |

English and Turkish rants both work.

## Good to know

- A hook can add a note but cannot rewrite the text in your message box.
- ChatGPT, claude.ai and mobile apps have no hooks. Paste [this text](paste-into-any-chat.txt) into your custom instructions there.
- The hook is a small local Python script with plain regexes. It makes no network calls, needs no API key and stores nothing. The model you already use does the translating.
- It will not make a strong model smarter. In my one side-by-side test, Claude Sonnet made the same code change with and without it. What changed is that it told me how it read the rant before touching anything.
- Tested on Windows only. This version ran live in Claude Code. In Codex I have only run my own earlier version of the same hook.
- `RAGE_TRANSLATOR_OFF=1` turns it off, and `python install.py --uninstall` removes it.

## Credits

The slang comes from xQc's AI coding streams and from fans who wrote it down first: [prompt-like-xqc](https://github.com/beaucarnes/prompt-like-xqc), [xqc-skills](https://github.com/wxshen-dev/xqc-skills), [mega-xqc-prompt](https://github.com/iskshadow195563/mega-xqc-prompt), [xqc-skill](https://github.com/FGTCA/xqc-skill) and [xqc-prompt-translator](https://github.com/DhruvHKumar/xqc-prompt-translator). The wording and code here are my own.

This is a fan project. It is not affiliated with or endorsed by xQc, and many of these phrases are community jokes rather than quotes.

[MIT](LICENSE)
