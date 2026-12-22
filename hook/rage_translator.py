"""UserPromptSubmit hook for Claude Code and Codex.

Spots rage prompts, voice-dictated rambling and stream slang, then hands the model
a short note on how to read them. Clean prompts get nothing, so they cost nothing.

Runs locally on regexes. Nothing is stored or sent anywhere.
Always exits 0, because exit code 2 would block the user's message.
RAGE_TRANSLATOR_OFF=1 turns it off.
"""
import json, os, re, sys, unicodedata

TRANSLATE = ("The user wants a prompt, not the work. Use the rage-translator skill if it is installed. Return only the "
             "rewritten task (goal, context, requirements, limits, open questions) and do not carry it out.")
LONG = ("This looks dictated or typed in a rage. Before working, sort it out: if the user corrected themselves, the last "
        "version wins. Keep every number, ban, exception and \"for now\". Insults and caps are emphasis, not requirements. "
        "Do not add requirements they never said. Open your reply with one short line in the user's language saying what "
        "you understood, name any ambiguity that would change the result, then do the work.")
SHORT = ("Casually worded request. Work out what is meant, keep every ban and number, add no requirements. If it can be read "
         "two ways, say in one line which reading you picked.")
STUCK = ("The user says this keeps failing. Do not stack another patch on top. Reproduce it, find the cause, say what was "
         "wrong with the earlier attempts, then fix it and show the check that proves it.")

# (pattern, meaning). Only the meanings of the phrases that were used get added.
TERMS = [
    (r"swarm (?:it|this|that)(?: hard)?|(?:spawn|send|release) (?:the |a |more )?swarms?|zerg (?:it|this)|bunu swarm\w*",
     "swarm: split the work into independent parts, one subagent each, six at most, never two on the same file. No subagents available? Do the parts in order."),
    (r"mega ?cook\w*|let (?:it|him|her|them|claude|codex) cook",
     "mega cook: plan, build, test, review your own diff, fix, repeat until the checks pass. More depth, not more scope."),
    (r"git it", "git it: commit the working version locally with a clear message. This does not mean push."),
    (r"make no mistakes?|no mistakes", "make no mistakes: check every requirement with evidence before saying done, and name what you did not test."),
    (r"fire yourself", "fire yourself: stop and write a short handoff for a fresh session: done, left, next step, traps."),
    (r"save the oceans?", "save the ocean: spend few tokens. Read only what you need and answer briefly."),
    (r"evaporate (?:the |my |all |some )*tokens", "evaporate tokens: do not cut depth to save tokens. Still ask before anything that costs money."),
    (r"scold (?:them|it|him|her|yourself)", "scold them: review the work skeptically, change no files, list the faults with evidence."),
    (r"above my pay ?grade", "above my paygrade: the technical choice is yours. Pick the simplest thing that works and say why in one line."),
    (r"lock in(?= *(?:[.,!?]|$|bro\b|and\b))", "lock in: only this task, no side quests."),
    (r"no slop|stop (?:the )?slop\w*", "no slop: no filler, no needless abstractions, no template look. Only what was asked."),
    (r"absolute cinema", "absolute cinema: praise. Keep this version and build on it."),
]
NEGATED = r"(?<!don't )(?<!dont )(?<!do not )(?<!never )(?<!vendor )"

FILLER = (r"\b(?:like|uh+|um+|bro|bruh|dude|chat|literally|basically|i mean|you know|whatever|idk|kinda|sorta|gonna|wanna|anyway|"
          r"yani|ya|hani|iste|sey|falan|filan|bi|bide|aslinda|neyse|mesela|gerci|galiba|sanirim|herhalde)\b")
CORRECTION = r"\b(?:wait no|no no|no wait|scratch that|forget (?:that|it)|actually (?:no|make)|never ?mind|yok yok|pardon|vazgectim)\b"
RAGE = r"\b(?:wtf|ffs|fuck\w*|bullshit|shit|goddamn|dumbass|stupid|are you kidding|amk|aq)\b|!{2,}|\?{3,}|(?:!\?|\?!)"
FAILS = r"(?:not? work\w*|broken|broke|fail\w*|same (?:error|bug|thing)|olmadi|olmuyor|calismiyor|duzelmedi|ayni hata|bozuk)"
STUCK_RE = (r"\b(?:still|again|hala|yine|tekrar)\b.{0,40}\b" + FAILS + r"\b|\b" + FAILS + r"\b.{0,20}\bagain\b|"
            r"\b(?:third|fourth|fifth|\d+(?:th)?)\s*(?:times?|tries|attempts?|kere|kez|defa)\b.{0,40}\b" + FAILS + r"\b")
ASK = (r"\b(?:rage ?prompt|translate|clean up|fix|rewrite) (?:this|my) (?:rage ?)?(?:prompt|rant)\b|\brage ?prompt this\b|"
       r"\bturn (?:this|that|it) into (?:a )?(?:prompt|spec)\b|\bprompta (?:cevir|donustur)")


def plain(text):
    text = text.replace("\u2019", "'").replace("\u0130", "i").replace("\u0131", "i").lower()
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return " ".join(text.split())


def human_text(prompt):
    """What the person typed, without commands, app events, pasted blocks and code."""
    # The desktop app can put a <system-reminder> in front of the user's words.
    prompt = re.sub(r"<system-reminder>.*?</system-reminder>", " ", prompt, flags=re.S).strip()
    if not prompt or prompt[0] in "/$!#" or re.match(r"<[a-z][\w-]*", prompt):
        return ""
    return re.sub(r"<pasted_content.*?</pasted_content[^>]*>|```.*?```", " ", prompt, flags=re.S).strip()


def notes(prompt):
    raw = human_text(prompt)
    if not raw:
        return []
    text = plain(raw)
    if re.search(ASK, text):
        return [TRANSLATE]
    lines = [x for x in raw.splitlines() if x.strip()]
    if sum(bool(re.search(r"\d\d:\d\d:\d\d|^\s+at |Traceback|Exception|^\s*[{}<]", x)) for x in lines) >= 3:
        return []  # a log, not a rant
    listed = sum(bool(re.match(r"\s*(?:[-*\u2022>|]|\d+[.)])\s", x)) for x in lines) >= 3
    out = []
    if len(text) <= 6000 and not listed:
        fillers = len(set(re.findall(FILLER, text)))
        shouting = len(re.findall(r"\b[A-Z]{4,}\b", raw)) >= 3
        corrected = bool(re.search(CORRECTION, " ".join(re.sub(r",|-|\.{2,}", " ", text).split())))  # "Wait, no, ONE!"
        heated = corrected or bool(re.search(RAGE, text)) or shouting
        sentences = [c.strip() for c in re.split(r"[.!?\n]+", raw) if len(c.split()) >= 3]
        loose = bool(sentences) and (sum(c[0].islower() for c in sentences) >= len(sentences) / 2
                                     or len(text.split()) / len(sentences) > 28)
        if (len(text) >= 160 and (heated or loose or fillers >= 3)) or (len(text) >= 80 and corrected):
            out.append(LONG)
        elif len(text) >= 40 and (heated or fillers >= 2):
            out.append(SHORT)
    if len(text) <= 1500 and re.search(STUCK_RE, text):
        out.append(STUCK)
    return out + [meaning for pattern, meaning in TERMS if re.search(NEGATED + r"\b(?:" + pattern + r")(?!\w)", text)]


def main():
    # Scripts that call `claude -p` keep their exact prompt.
    scripted = os.environ.get("CLAUDE_CODE_ENTRYPOINT", "").startswith("sdk")
    if os.environ.get("RAGE_TRANSLATOR_OFF") or (scripted and not os.environ.get("RAGE_TRANSLATOR_FORCE")):
        return
    event = json.loads(sys.stdin.buffer.read().decode("utf8", "replace"))
    found = notes(str(event.get("prompt") or ""))
    if found:
        out = {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "\n".join(found)}}
        sys.stdout.buffer.write(json.dumps(out).encode("ascii"))


if __name__ == "__main__":
    try:
        main()
    except BaseException:
        pass
    sys.exit(0)
