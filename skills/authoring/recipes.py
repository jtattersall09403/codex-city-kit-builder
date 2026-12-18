"""Compose both architecture skills from complete guides in a checkout or prepared site."""
from pathlib import Path
import tempfile

SOURCE = Path(__file__).resolve().parent
PREPARED = SOURCE.name == "src" or (SOURCE.name == "authoring" and (SOURCE.parents[1] / "src" / "recipes.py").is_file())
ROOT = SOURCE.parent if SOURCE.name == "src" else SOURCE.parents[1]
SCRIPTS = ROOT / ("src" if PREPARED else "review")
EXAMPLES = ROOT / ("plans" if PREPARED else "examples")
OUTPUT = ROOT if PREPARED else ROOT / "work"
GUIDES = ("evidence", "construction", "skyrim-se", "assemblies",
          "interiors", "dungeons", "water", "site", "delivery")
SKILLS = {
    "derive-architecture-kit": ("derive", "Derive reusable modular architecture for a new culture from artwork, a map or a written brief. Use for physical stock, flexible kit design, settlement planning and Skyrim SE validation."),
    "build-with-gideon": ("build", "Assemble and review buildings, interiors, streets, waterways and settlements with the Gideon kit. Use for measured layouts, functional fit, placement data and Skyrim SE handoff."),
}


def package(name):
    main, description = SKILLS[name]
    def chapter(key):
        return (SOURCE / f"guide-{key}.md").read_text(encoding="utf8").strip() + "\n"
    header = f"---\nname: {name}\ndescription: {description}\n---\n\n"
    files = {"SKILL.md": (header + chapter(main)).encode()}
    for key in GUIDES:
        files[f"references/{key}.md"] = chapter(key).encode()
    for key in ("study_prompt.py", "grid-pairs.sh", "correspondence.py", "custom_stock.py", "quest_brief.py"):
        files["scripts/" + key] = (SCRIPTS / key).read_bytes()
    if main == "build":
        files["references/trades.json"] = (EXAMPLES / "trades.json").read_bytes()
    return files


def generate():
    # Read every source and check for foreign content before publishing either guide.
    packages = {ROOT / "skills" / name: package(name) for name in SKILLS}
    for base, files in packages.items():
        extra = {p.relative_to(base).as_posix() for p in base.rglob("*")
                 if p.is_file() and "__pycache__" not in p.parts} - files.keys()
        if extra:
            raise ValueError(f"Resolve unexpected files in {base}: {sorted(extra)}")
    for base, files in packages.items():
        for key in sorted(files, key=lambda k: k == "SKILL.md"):
            dst = base / key
            dst.parent.mkdir(exist_ok=True, parents=True)
            with tempfile.NamedTemporaryFile(dir=dst.parent, delete=False) as tmp:
                tmp.write(files[key])
            path = Path(tmp.name)
            path.chmod(0o755 if key.endswith(".sh") else 0o644)
            path.replace(dst)
        print(base.name, len(files), "files")


if __name__ == "__main__":
    generate()
