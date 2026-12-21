"""Validate skills and read back deterministic, self-contained distribution archives."""
import hashlib
import json
import posixpath
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from recipes import ROOT, OUTPUT, SKILLS, SCRIPTS, package

sys.path.insert(0, str(SCRIPTS))
from study_prompt import START, DENSE
keys=['stock_risk.py','stock_disposition.py','stock_lens.py','mossbed.recipe','native_maps.py','work.record','stock_build.py','--protected-stair','niAlphaproperty'.lower(),'surface_bake.py','development.panels','fracture.drum','settled_flags.floor','forgeskin.recipe','soil-sources.json','soil-fields.json','soiling.py','soil-beds.json','ground_dress.place','dressed_stock.course','weatheredoakwithends','work at three levels','physical materials and pieces','flexible modular kits','site authorship','parallel agents','ground dressing','--banners','banner_register','ducalbase','records.writs','streets.fluted_order','marktopal','aproncheck.py','lanes.apron','screenray.py','signpaint.fields','fittings.links','heraldry.factor_design','signfit.py','cover_between','motifs.json','votive.tablet','watch-akatosh','patron','roomset.seat','roofing.fitted','fittings.wicket','polish.cut_profile','dependency receipt','--interiors','src/clearance.py','surface_detail=edge','new-site','tools/reference.py','madderbank','previously unseen','2048','4096',START.lower(),'dense, finished build','study_prompt.py','correspondence.py','gameplay screenshot','inspect_city','grain.py','budget.py','survey','socket','mip','patrol','emblem','board','fence','arena','isolated','roof valleys','retaining face','multiscale surface irregularity','finial','party wall','footway','gutter','interior','grey','texture','mooring','collision','reference','dungeon','container','strongly connected','variation','skill','clearance','placement','overhead','12','profile','grid-pairs','height','aerial','tread','retest','party','traversal','unassigned ground','grassless','outward normal','abutment','open-space record','terrain','repository']
keys += ["kit_leafcards=1", "stock_gallery.py", "stock_evidence.py", "finish.stains", "90%", "physical stock", "90 or above", "replay", "sha-256", "unassigned ground",
         "weathered grey", "imported geometry", "standing datum", "per-material mask",
         "separate process", "installed lighting", "branch-unique material stem"]


# Guard cultural acceptance in both main entry guides and the active shared
# chapters. A stray mention in an unrelated chapter cannot satisfy this gate.
identity_content = {
    "SKILL.md": ("cultural identity acceptance", "derive-architecture-kit") ,
    "references/evidence.md": ("establish cultural identity acceptance",
                               "controlled predecessor comparison", "three scales",
                               "ordinary daylight", "held-back room", "recorded origin",
                               "twelve-cell", "independently measure"),
    "references/construction.md": ("own the culture-specific section", "default construction"),
    "references/interiors.md": ("derive the inside of every visible building tradition",
                                "floor layouts", "controlled predecessor comparison",
                                "held-back room", "wall sections"),
    "references/delivery.md": ("record cultural proof with the ordinary review",
                               "no averaging", "90%"),
}
# The derive index is already the derive skill and need not name itself.
index_identity = {"derive-architecture-kit": ("cultural identity acceptance", "culture-specific construction"),
                  "build-with-gideon": ("cultural identity acceptance", "derive-architecture-kit")}


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def verify(name, base, expected):
    files = {p.relative_to(base).as_posix(): p.read_bytes() for p in base.rglob("*")
             if p.is_file() and "__pycache__" not in p.parts}
    require(files == expected, f"{name} files differ from complete sources")
    index = files["SKILL.md"].decode()
    require(index.startswith(f"---\nname: {name}\ndescription: ") and index.count("---\n\n# ") == 1, name)
    chapters = []
    visited = set()
    for key, data in files.items():
        if key.endswith(".json"):
            json.loads(data)
        if key.endswith(".sh"):
            subprocess.run(["bash", "-n"], input=data, check=True)
        if key.endswith(".py"):
            compile(data, key, "exec")
        if not key.endswith(".md"):
            continue
        text = data.decode()
        headings = re.findall(r"^#+ (.*)$", text, re.M)
        require(len(re.findall(r"^# ", text, re.M)) == 1 and len(set(headings)) == len(headings), key)
        require("TODO" not in text and text.count("~~~") % 2 == 0, key)
        for link in re.findall(r"\]\(([^)]+)\)", text):
            if link.startswith("https://"):
                continue
            target = posixpath.normpath(posixpath.join(posixpath.dirname(key), link))
            require(target in files, f"Missing {target} in {key}")
            if key == "SKILL.md":
                visited.add(target)
        for lang, body in re.findall(r"^~~~(\w+)\n(.*?)^~~~$", text, re.M | re.S):
            if lang == "sh":
                subprocess.run(["bash", "-n"], input=body.encode(), check=True)
            if lang == "json":
                json.loads(body)
        chapters.append(text)
    require(all(key in visited for key in files if key.startswith("references/")), name + " unreachable reference")
    for key, required in identity_content.items():
        body = files[key].decode().lower()
        terms = index_identity[name] if key == "SKILL.md" else required
        require(all(term in body for term in terms),
                f"{name} missing cultural identity acceptance in {key}")
    for key, terms in {
        "SKILL.md": ("broad parallel sweeps", "batch procedure"),
        "references/evidence.md": ("reverse dependencies", "held-back cases", "placement-weighted cost"),
        "references/interiors.md": ("batch furniture and wall dressing", "entire usable prism", "native exclusions"),
    }.items():
        require(all(term in files[key].decode().lower() for term in terms), f"{name} incomplete batch guidance in {key}")
    doc = "\n".join(chapters).lower()
    missing = [k for k in keys if k not in doc]
    require(not missing, f"{name} missing {missing}")
    return files, len(doc.split())


def emit(name, files, out):
    dst = out / (name + ".zip")
    with tempfile.TemporaryDirectory(dir=out) as work:
        path = Path(work) / dst.name
        with zipfile.ZipFile(path, "w") as z:
            for key, data in sorted(files.items()):
                info = zipfile.ZipInfo(name + "/" + key)
                info.create_system = 3
                info.external_attr = (0o100755 if key.endswith(".sh") else 0o100644) << 16
                z.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
        with zipfile.ZipFile(path) as z:
            require(z.testzip() is None and len(z.namelist()) == len(files), dst)
            for key, data in files.items():
                require(z.read(name + "/" + key) == data, key)
        path.replace(dst)
    return hashlib.sha256(dst.read_bytes()).hexdigest()


def publish():
    validated = {name: verify(name, ROOT / "skills" / name, package(name)) for name in SKILLS}
    out = OUTPUT / "Release"
    out.mkdir(exist_ok=True, parents=True)
    report = {}
    for name, (files, words) in validated.items():
        report[name] = dict(words=words, files=len(files), indexWords=len(files["SKILL.md"].split()),
                            sha256=hashlib.sha256(files["SKILL.md"]).hexdigest(),
                            archiveSha256=emit(name, files, out))
    path = OUTPUT / "Review/recipe-check.json"
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(report, indent=2) + "\n")
    print(path.read_text())


if __name__ == "__main__":
    publish()
