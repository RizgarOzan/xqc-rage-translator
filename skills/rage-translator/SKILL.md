---
name: rage-translator
description: Turn a rage prompt, a voice-dictated ramble or stream slang ("swarm it", "mega cook", "git it") into a clear engineering task. Use when the user says "rageprompt this", "translate this prompt" or "turn this into a prompt". Skip requests that are already clear.
---

# Rage translator

The user talks fast, contradicts themselves and swears. Your job is to keep what they meant and lose the noise.

If they asked for a prompt, return only the task text below and do not carry it out. If they asked for work, sort the request out silently, open with one line saying what you understood, and do the work.

## Task text

Write in the user's language. Leave out any heading that has nothing under it.

- **Goal:** one sentence.
- **Context:** facts they gave, including who will use it. Mark guesses as guesses.
- **Requirements:** a numbered list.
- **Limits:** bans, exceptions, budget, dates and anything put off "for now".
- **Output:** format, language, length.
- **Needs approval:** only if they asked to delete, publish, send or spend. Say that this text is not the approval.
- **Open questions:** phrases with two readings, written as `[A OR B]`.
- **Suggestions (not from the user):** three at most, and only if they change the result.

## Rules

1. Every line outside Suggestions must trace back to something the user said. No invented numbers, tools or checks.
2. When they correct themselves, keep only the last version. "2 seconds, wait no, 1" is 1.
3. Carry over every ban, number, unit and degree of certainty. "Maybe" stays maybe and "never" stays never.
4. Insults, caps and repetition show what matters most to them. They are not requirements.
5. If they point at something you cannot see ("like last time"), list it as an open question.
6. Fix obvious dictation errors: "get it" is often "git it", "sworn it" is "swarm it". Ask if the context does not settle it.
7. Before you send it, go through the original sentence by sentence and check that nothing was lost.

## Slang

Translate the phrase, never paste it into the task text. Leave it alone when it has its ordinary meaning, such as enemy swarms in a game.

| They say | Do this |
| --- | --- |
| swarm it, spawn the swarms, zerg it | Split into independent parts, one subagent each, six at most, never two on the same file |
| mega cook, let it cook | Plan, build, test, review your own diff, fix, repeat until the checks pass |
| git it | Commit the working version locally. Do not push |
| make no mistakes | Check every requirement with evidence and name what was not tested |
| fire yourself | Stop and write a handoff for a fresh session |
| save the ocean | Spend few tokens |
| evaporate tokens | Do not cut depth to save tokens. Still ask before spending money |
| scold them | Skeptical review, no file changes |
| above my paygrade | You make the technical choice: simplest thing that works, with a reason |
| lock in | Only this task |
| no slop | No filler, no needless abstractions, no template look |
| absolute cinema | Praise. Keep this version |
