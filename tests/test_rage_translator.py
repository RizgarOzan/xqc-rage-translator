"""Run: python tests/test_rage_translator.py"""
import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "hook"))
import rage_translator as r

RANT = ("bro the login page is SO slow like literally nobody waits that long make it load in 2 seconds wait no 1 second and "
        "dont touch the payment stuff i swear if you break checkout again. also the button is ugly but whatever not now")
RANT_TR = ("ya giriş sayfası çok yavaş yani kimse beklemez bunu 2 saniyede açılsın yok yok 1 saniye olsun. ödeme kısmına sakın "
           "elleme geçen sefer bozdun. bir de buton çirkin ama neyse onu şimdilik bırak sonra bakarız")

SHOUTED = ("Bro! The login page is SO slow! Make it load in two seconds. Wait, no, ONE! And do not touch payments! "
           "The button is ugly too. But not now!")


def run(data, **env):
    base = {k: v for k, v in os.environ.items() if not k.startswith(("RAGE_", "CLAUDE_CODE_"))}
    p = subprocess.run([sys.executable, "-I", str(ROOT / "hook/rage_translator.py")], input=data, capture_output=True, env={**base, **env})
    return p.returncode, p.stdout, p.stderr


class Hook(unittest.TestCase):
    def test_rants(self):
        for text in (RANT, RANT_TR, SHOUTED, "<system-reminder>\nLinked sessions\n</system-reminder>\n\n" + RANT):
            self.assertEqual(r.notes(text), [r.LONG], text[:40])

    def test_short(self):
        self.assertEqual(r.notes("wtf why is the header blue now i said keep it green"), [r.SHORT])
        self.assertEqual(r.notes("make the font 14 wait no 16 on the settings page"), [r.SHORT])
        self.assertEqual(r.notes("two seconds, no wait, one, and don't touch payments."), [r.SHORT])

    def test_stuck(self):
        for text in ("still broken", "3 times now and it still fails", "same error again", "yine aynı hata"):
            self.assertIn(r.STUCK, r.notes(text), text)

    def test_translate_only(self):
        for text in ("rageprompt this: " + RANT, "turn this into a prompt: site slow", "şunu prompta çevir: site ağır"):
            self.assertEqual(r.notes(text), [r.TRANSLATE], text[:40])

    def test_terms(self):
        for text, start in [("swarm it", "swarm:"), ("spawn the swarms", "swarm:"), ("zerg it", "swarm:"), ("mega cook this", "mega cook:"),
                            ("let him cook", "mega cook:"), ("git it", "git it:"), ("make no mistakes", "make no"), ("fire yourself", "fire"),
                            ("save the ocean", "save"), ("scold them", "scold"), ("above my paygrade", "above"), ("lock in", "lock in:"),
                            ("no slop", "no slop:"), ("evaporate the tokens", "evaporate"), ("absolute cinema", "absolute")]:
            found = r.notes(text)
            self.assertTrue(len(found) == 1 and found[0].startswith(start), (text, found))

    def test_silent(self):
        log = "\n".join(f"12:00:0{i} Exception at Foo.Bar() wtf" for i in range(6))
        todo = "Do these:\n" + "\n".join(f"- item {i}: read the file bro, like, literally" for i in range(8))
        for text in ("", "continue", "yes", "fix the typo in the readme", "rename getUser to fetchUser in api.ts and update the tests",
                     "Add a dark mode toggle to the settings page. Keep the current colours.", "/review " + RANT, log, todo,
                     "<task-notification>" + RANT + "</task-notification>", '<pasted_content id="a">' + RANT + "</pasted_content>",
                     "add enemy swarm logic", "don't swarm it", "avoid vendor lock in", "lock in the versions", "is this legit it seems odd"):
            self.assertEqual(r.notes(text), [], text[:50])

    def test_process(self):
        data = json.dumps({"prompt": RANT_TR}, ensure_ascii=False).encode("utf8")
        self.assertEqual(json.loads(run(data)[1])["hookSpecificOutput"]["additionalContext"], r.LONG)
        self.assertEqual(run(data, RAGE_TRANSLATOR_OFF="1"), (0, b"", b""))
        self.assertEqual(run(data, CLAUDE_CODE_ENTRYPOINT="sdk-cli"), (0, b"", b""))
        for bad in (b"", b"{broken", b"[]", b'{"prompt": null}', b"\xff\xfe"):
            self.assertEqual(run(bad), (0, b"", b""), bad)


class Install(unittest.TestCase):
    def call(self, home, *args):
        return subprocess.run([sys.executable, str(ROOT / "install.py"), "--home", str(home), *args], capture_output=True, text=True, encoding="utf8")

    def test_merge_repeat_uninstall(self):
        with tempfile.TemporaryDirectory(prefix="rage home ") as tmp:
            home = Path(tmp)
            mine = {"model": "opus", "hooks": {"UserPromptSubmit": [{"hooks": [{"type": "command", "command": "echo mine"}]}], "Stop": []}}
            for name in (".claude", ".codex"):
                (home / name).mkdir()
            (home / ".claude/settings.json").write_text(json.dumps(mine), "utf8")
            for _ in range(2):
                p = self.call(home)
                self.assertEqual(p.returncode, 0, p.stderr)
                got = json.loads((home / ".claude/settings.json").read_text("utf8"))
                self.assertEqual(len(got["hooks"]["UserPromptSubmit"]), 2)
                self.assertEqual((got["model"], got["hooks"]["Stop"]), ("opus", []))
                self.assertEqual(len(json.loads((home / ".codex/hooks.json").read_text("utf8"))["hooks"]["UserPromptSubmit"]), 1)
            self.assertEqual(json.loads((home / ".claude/settings.json.before-rage-translator").read_text("utf8")), mine)
            hook = got["hooks"]["UserPromptSubmit"][1]["hooks"][0]
            p = subprocess.run([hook["command"], *hook["args"]], input=json.dumps({"prompt": "swarm it"}).encode(), capture_output=True,
                               env={k: v for k, v in os.environ.items() if not k.startswith(("RAGE_", "CLAUDE_CODE_"))})
            self.assertIn(b"swarm:", p.stdout)
            self.assertTrue((home / ".claude/skills/rage-translator/SKILL.md").exists())
            self.assertTrue((home / ".agents/skills/rage-translator/SKILL.md").exists())
            self.assertEqual(self.call(home, "--uninstall").returncode, 0)
            self.assertEqual(json.loads((home / ".claude/settings.json").read_text("utf8")), mine)
            self.assertFalse((home / ".rage-translator").exists())
            self.assertFalse((home / ".claude/skills/rage-translator").exists())

    def test_broken_settings_untouched(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / ".claude/settings.json"
            f.parent.mkdir()
            f.write_text("{oops", "utf8")
            self.assertNotEqual(self.call(Path(tmp)).returncode, 0)
            self.assertEqual(f.read_text("utf8"), "{oops")
            self.assertFalse((Path(tmp) / ".rage-translator").exists())


if __name__ == "__main__":
    unittest.main()
