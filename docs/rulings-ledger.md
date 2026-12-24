# The owner's rulings your session is held to

For every session that builds a city's outside, its rooms or a shared kit. The owner's rulings are kept in skyrim-argonia, on its main branch, in `docs/rulings-for-current-work.md`. Your checkout of it is at `work/project`. No text of them is ever committed here, or written on a pull request: this repository is public.

You keep a ledger: the rows that are yours, word for word, each with how the work meets it. It lives in `work/rulings-ledger.md`, which git ignores. The way it is written and used is skyrim-argonia's skill `rulings-ledger` (`.claude/skills/rulings-ledger/SKILL.md`). What differs here:

1. **At the start.** Bring `work/project` up to date with its main (`git -C work/project pull --ff-only`), then take your rows. The outside of a city:

   ~~~sh
   python work/project/tooling/rulings_ledger.py take work/rulings-ledger.md "Kit exteriors"
   ~~~

   The rooms: `"Kit interiors" "Furnishing"`. A shared kit: `"Kit exteriors" "Kit interiors"`. The rows for every agent come with each. Read the file whole before you change anything.
2. **After every compaction.** When your conversation opens with a summary of earlier work, read `work/rulings-ledger.md` whole in your next turn, then carry on.
3. **Before every hand-over and every merge to main.** Bring `work/project` up to date, run the same `take` again (what you have written stays), settle each row (`met: <how checked>` or `short: <what is being changed>`), and run `python work/project/tooling/rulings_ledger.py check work/rulings-ledger.md` until it says ok. On the pull request say `rulings: ok`, or the ids of the rows still short, and nothing of their text.

A new container starts without `work`: take the rows again and settle them afresh from the work as it stands.
