# dj-mix

A Claude Code **skill** that acts as an open-format DJ mixing assistant.

Screenshot rekordbox, tell it the vibe, and it tells you **what to play next and how to mix it** —
harmonic (Camelot wheel) + tempo compatibility, EQ/transition steps, energy arc, and risk flags.
Built beginner-first and genre-aware: house/techno, indie rock, Hindi/Tamil, general pop.

## What's inside

```
dj-mix/
├── SKILL.md                 # the skill: workflow, key map, mixing rules, track-type logic
├── scripts/mixcheck.py      # deterministic Camelot + BPM compatibility engine
└── reference/playbook.md    # step-by-step transition recipes (bass swap, echo-out, filter fade…)
```

## Install (as a Claude Code skill)

Symlink (or copy) the folder into your skills directory:

```bash
ln -s "$PWD/dj-mix" ~/.claude/skills/dj-mix
```

Then in Claude Code just talk to it: *"Here's my rekordbox — I'm playing Am at 124, building energy,
what's next?"* (attach a screenshot).

## Use the engine standalone

```bash
python3 scripts/mixcheck.py --current "Am 124" --to "C 126" --to "Em 124" --to "Dm 128"
```

Accepts classical (`Am`, `F#`, `Bbm`) or Camelot (`8A`, `5B`) keys. BPM optional.
Detects half/double-time matches and ranks candidates by combined harmonic + tempo score.
Add `--json` for machine-readable output.

## How it splits work

- The **script** owns the math (Camelot conversion, wheel adjacency, BPM %, scoring) so it's never wrong.
- The **skill** owns the judgment the math can't see: track type (grid-locked vs. live drummer vs.
  vocal pop), which transition technique fits, energy direction, and when to flag a risky blend.
