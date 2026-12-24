"""Recount the head of progress/WORKLOG.md from its own rows. Edit the rows by hand; run this before each commit."""
import re
from pathlib import Path
F = Path(__file__).resolve().parents[1]/'progress/WORKLOG.md'


def main():
    T = F.read_text(); rows = [(int(m[2]), m[1].strip()) for m in re.finditer(r'^\| ([^|]+) \| (\d+) \|', T, re.M)]; low = sorted(rows)[:3]; un = len(re.findall(r'^\| [^|]+ \| not looked at \|', T, re.M))
    head = f"**At 90 or over: {sum(p >= 90 for p, _ in rows)}. Under 90: {sum(p < 90 for p, _ in rows)}. Not looked at since the last change: {un}.** Furthest behind: "+', '.join(f'{n} ({p})' for p, n in low)+'.'
    F.write_text(re.sub(r'<!-- count -->.*?<!-- /count -->', lambda m: f'<!-- count -->\n{head}\n<!-- /count -->', T, flags=re.S)); print(head)


if __name__ == '__main__': main()
