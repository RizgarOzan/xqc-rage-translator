"""Install or remove rage-translator for Claude Code and Codex.

python install.py              install for every tool found on this machine
python install.py --uninstall  remove it again
python install.py --home DIR   use another home folder (for trying it out)

Existing settings are merged, never replaced. The first run keeps a copy of each
settings file next to it, ending in .before-rage-translator.
"""
import argparse, json, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAME = "rage_translator.py"

ap = argparse.ArgumentParser()
ap.add_argument("--home", type=Path, default=Path.home())
ap.add_argument("--uninstall", action="store_true")
opt = ap.parse_args()
home = opt.home.resolve()
target = home / ".rage-translator"
script = (target / NAME).as_posix()

python = Path(sys.executable).as_posix()
quote = lambda p: f'"{p}"' if " " in p else p
tools = [
    ("Claude Code", home / ".claude", "settings.json", home / ".claude/skills",
     {"type": "command", "command": python, "args": ["-I", "-X", "utf8", script], "timeout": 10}),
    ("Codex", home / ".codex", "hooks.json", home / ".agents/skills",
     {"type": "command", "command": f"{quote(python)} -I -X utf8 {quote(script)}", "timeout": 10}),
]
tools = [t for t in tools if t[1].is_dir()]
if not tools:
    sys.exit(f"Found neither .claude nor .codex in {home}. Start Claude Code or Codex once, then run this again.")

# Read everything first, so a broken file stops the install before anything changes.
configs = []
for label, folder, name, skills, entry in tools:
    path = folder / name
    try:
        data = json.loads(path.read_text("utf-8-sig")) if path.exists() else {}
        groups = data.get("hooks", {}).get("UserPromptSubmit", [])
        kept = [g for g in groups if NAME not in json.dumps(g)]
    except (ValueError, AttributeError) as e:
        sys.exit(f"{path} could not be read ({e}). Nothing was changed.")
    configs.append((label, path, skills, entry, data, kept))

if not opt.uninstall:
    target.mkdir(exist_ok=True)
    shutil.copy2(HERE / "hook" / NAME, target / NAME)

for label, path, skills, entry, data, kept in configs:
    if not opt.uninstall:
        kept = kept + [{"hooks": [entry]}]
    hooks = data.setdefault("hooks", {})
    if kept:
        hooks["UserPromptSubmit"] = kept
    else:
        hooks.pop("UserPromptSubmit", None)
    if not hooks:
        data.pop("hooks")
    backup = path.with_name(path.name + ".before-rage-translator")
    if path.exists() and not backup.exists():
        shutil.copy2(path, backup)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", "utf8")
    skill = skills / "rage-translator"
    if opt.uninstall:
        shutil.rmtree(skill, ignore_errors=True)
    else:
        shutil.copytree(HERE / "skills/rage-translator", skill, dirs_exist_ok=True)
    print(f"{label}: {'removed from' if opt.uninstall else 'added to'} {path}")

if opt.uninstall:
    shutil.rmtree(target, ignore_errors=True)
else:
    print("Open a new session. Codex asks you to approve the new hook once.")
