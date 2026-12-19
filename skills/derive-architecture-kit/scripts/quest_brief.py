"""Gather what a downstream project records about one place before designing its interior or dungeon.

Reads place tables and design documents in a read-only project checkout and prints a brief in Markdown.
It reports what the records say. It never invents a requirement and never writes to the project.
"""
from pathlib import Path
import argparse, json, re, sys

ROOT = Path(__file__).resolve().parents[1]
TABLES = "newworld/story/data/db"
DESIGN = "story/design"
SKIP = ("playtests",)


def project(given=None):
    here = Path.cwd()
    for p in ([Path(given)] if given else [here / "project", here.parent / "project", ROOT / "work" / "project",
                                           ROOT.parent / "project", here]):
        if (p / DESIGN).is_dir() or (p / TABLES).is_dir():
            return p.resolve()
    return None


def places(root):
    path = root / TABLES / "place.jsonl"
    rows = []
    if path.is_file():
        for line in path.read_text(encoding="utf8").splitlines():
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if isinstance(row, dict) and row.get("id"):
                rows.append(row)
    return rows


def resolve(root, query):
    """Return (id, name) pairs matching an id, an exact name or a unique part of a name."""
    q = query.strip().lower()
    rows = places(root)
    exact = [r for r in rows if q in (r["id"].lower(), str(r.get("name", "")).lower())]
    part = [r for r in rows if q in str(r.get("name", "")).lower()]
    return [(r["id"], r.get("name") or r["id"]) for r in (exact or part)]


def tables(root, pid):
    """Rows of every table that name the place id as a whole value."""
    out = {}
    mark = json.dumps(pid)
    base = root / TABLES
    for path in sorted(base.glob("*.jsonl")) if base.is_dir() else ():
        hits = [l for l in path.read_text(encoding="utf8", errors="replace").splitlines() if mark in l]
        if hits:
            out[path.stem] = hits
    return out


def passages(root, pid, name):
    """Paragraphs of design documents that name the place, with file and line."""
    out = []
    keys = [k for k in (name, pid) if k]
    pattern = re.compile("|".join(re.escape(k) for k in keys), re.I)
    base = root / DESIGN
    for path in sorted(base.rglob("*.md")) if base.is_dir() else ():
        if any(s in path.parts for s in SKIP):
            continue
        lines = path.read_text(encoding="utf8", errors="replace").splitlines()
        start = None
        for i, line in enumerate(lines + [""]):
            if line.strip():
                start = i if start is None else start
                continue
            if start is not None:
                part = lines[start:i]
                if part[0].lstrip().startswith("|"):
                    # Keep a table's heading and only the rows that name the place.
                    part = part[:1] + [l for l in part[1:] if pattern.search(l)]
                    part = part if len(part) > 1 else []
                block = " ".join(l.strip() for l in part)
                if pattern.search(block):
                    out.append((path.relative_to(root).as_posix(), start + 1, block))
                start = None
    return out


def brief(root, pid, name, width=1400):
    rows, text = tables(root, pid), passages(root, pid, name)
    quests = [t for t in text if "/quests/" in t[0]]
    world = [t for t in text if "/quests/" not in t[0]]
    out = [f"# Records for {name} (`{pid}`)", "",
           f"Read from `{root.name}`. Quote these when fixing rooms, routes, containers and encounters. "
           "Reserve space for what they name. Leave IDs, inventories, locks and actors for the project.", ""]

    def section(title, items):
        out.append(f"## {title}")
        out.append("")
        if not items:
            out.append("No record found.")
        for where, line, block in items:
            out.append(f"* `{where}:{line}` {block[:width]}{'…' if len(block) > width else ''}")
        out.append("")
    section("Quest records", quests)
    section("Place and region records", world)
    out.append("## Place tables")
    out.append("")
    if not rows:
        out.append("No table row names this place.")
    for table, lines in rows.items():
        out.append(f"### {table} ({len(lines)})")
        out += [f"* `{l[:width]}`" for l in lines[:40]]
        if len(lines) > 40:
            out.append(f"* … {len(lines) - 40} more in `{TABLES}/{table}.jsonl`")
        out.append("")
    return "\n".join(out).rstrip() + "\n", bool(quests), bool(rows or world)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("place", help="place id, name or part of a name")
    p.add_argument("--project", help="project checkout; defaults to ./project, ../project or the current checkout")
    p.add_argument("--out", type=Path, help="write the brief here as well as printing it")
    p.add_argument("--tables", default=TABLES, help="folder of the place and quest .jsonl tables inside the project (default %(default)s)")
    p.add_argument("--design", default=DESIGN, help="folder of the design documents inside the project (default %(default)s)")
    a = p.parse_args(argv)
    # Another project keeps its records elsewhere. The defaults are skyrim-argonia's layout.
    globals().update(TABLES=a.tables, DESIGN=a.design)
    root = project(a.project)
    if not root:
        print("No project checkout found. State that no quest records were read and design from the site documents.", file=sys.stderr)
        return 2
    found = resolve(root, a.place)
    if len(found) > 1:
        print("Several places match. Choose one id:\n" + "\n".join(f"  {i}  {n}" for i, n in found), file=sys.stderr)
        return 3
    pid, name = found[0] if found else (a.place, a.place)
    text, quests, any_record = brief(root, pid, name)
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(text, encoding="utf8")
    print(text)
    if not any_record:
        print("Nothing names this place. Check the spelling against place.jsonl.", file=sys.stderr)
        return 4
    if not quests:
        print("No quest names this place. Design from the place records and say so.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
