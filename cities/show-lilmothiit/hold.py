"""python cities/show-lilmothiit/hold.py FOLDER OUT [study ...]     The messages for fresh readers that hold the renders in FOLDER (shots.py, WIDE=2560) against their studies with tools/closeup.py: three studies to a reader, OUT-0.md and on."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
S = ROOT/"docs/identities/lilmothiit/studies"
SEE = {"den-village": ("den-village", "from the path", "at the great door", "the fallen dome"), "warren": ("den-village", "at the hearth"), "kite-hill": ("kite-hall", "from the hollow way", "at the door"),
       "kite-hall": ("kite-hall", "from the ramp's head", "half way down"), "school": ("kite-hall", "the school"), "sickroom": ("kite-hall", "the sickroom"), "shell-bank": ("shell-pits", "from the beach", "the broken pit", "the sunken domes"),
       "shell-pit": ("shell-pits", "the great pit"), "lake-landing": ("lake-tavern", "from the landing", "from a boat"), "lake-tavern": ("lake-tavern", "along the room", "from the counter"), "half-shop": ("lake-tavern", "from the door", "from the back"),
       "drowned-room": ("lake-tavern", "in the drowned room", "from the water"), "mould-hall": ("mould-halls", "the coast on the wall", "the first hall"), "bone-hill": ("mould-halls", "the bone hill", "among the plates"), "backbone": ("mould-halls", "under the backbone")}

if __name__ == "__main__":
    folder, out, want = Path(sys.argv[1]), sys.argv[2], sys.argv[3:] or list(SEE)
    of = {Path(r["picture"]).stem: r["of"][0] for r in json.loads((S/"studies.json").read_text())}
    for i in range(0, len(want), 3):
        T = ["You built none of this. For each job below, hold the RENDER against the STUDY by `python tools/closeup.py --help`, steps 1 to 3, run from "+str(ROOT)+". Read that help and the section 'What the study is held against' in docs/identities/README.md first. Open every picture the tool makes, at full size. Write the form yourself, square by square; never by a script that fills verdicts. Do the jobs one after another. A `short` names the piece and what it lacks, in one sentence. Return only what is short, worst first, a line each with the study's name and the square.", ""]
        for k in want[i:i+3]:
            sc, *views = SEE[k]
            R = [str(folder/f"{sc}--{v.replace(' ', '-')}.jpg") for v in views]
            T += [f"## {k}", f"DIR: work/close/{k}", f"STUDY: docs/identities/lilmothiit/studies/{k}.jpg", "RENDERS: "+" ".join(f'"{r}"' for r in R), "STUDIES.json: docs/identities/lilmothiit/studies/studies.json", f'NAME: "{of[k]}"', ""]
        Path(f"{out}-{i//3}.md").write_text("\n".join(T))
        print(f"{out}-{i//3}.md", want[i:i+3])
