---
name: dj-mix
description: Open-format DJ mixing assistant. Reads rekordbox screenshots (track list, key, BPM, waveforms, hot cues) and tells you what to play next and how to mix it — harmonic (Camelot) + tempo compatibility, EQ/transition how-to, energy arc, and risk flags. Beginner-friendly, genre-aware (house/techno, indie rock, Hindi/Tamil, pop). Triggers for "what can I mix", "what should I play next", "mix this", "rekordbox", "harmonic mixing", "what key goes with", "plan my set", "is this a good transition".
---

# dj-mix

Helps a **beginner, open-format** DJ decide what to play next and how to blend it. The user
screenshots rekordbox and describes the moment ("building energy", "peak", "winding down");
you read the tracks, run the compatibility engine, and give concrete, do-this-next advice.

The user plays a wide range: **house/techno, indie rock, Hindi & Tamil music, general Spotify pop.**
That mix of genres is the whole point — the hard part isn't the Camelot math, it's knowing
*which transition technique fits which kind of track*. See "Track types" below.

## Workflow

1. **Read the screenshot.** Pull out, per track: title, artist, **BPM**, **key**, and anything
   visible — waveform color/energy, hot cues, phrase markers, track length, comment/rating.
   rekordbox shows key in **classical notation** (Am, F#, C, Bbm…). Minor keys end in `m`.
2. **Identify the moment.** Ask or infer: current track + where they are in the set + the vibe
   they want next (build / hold / drop energy). If unclear, ask one short question.
3. **Run the engine** for the hard numbers — never eyeball Camelot neighbors:
   ```bash
   python3 ~/.claude/skills/dj-mix/scripts/mixcheck.py \
     --current "Am 124" --to "C 126" --to "Em 124" --to "Dm 128"
   ```
   It returns harmonic relationship, tempo gap, and a ranked score per candidate.
4. **Layer the judgment.** The engine knows key+BPM only. YOU add: track type, vocals,
   energy direction, transition technique, and risk flags. This is where the value is.
5. **Answer in this shape** (keep it tight — they're mid-set):
   - **Top pick(s)** ranked, with the *why* in one line each (harmony + tempo + energy).
   - **How to mix it**: where to bring it in, EQ moves, transition style. Step-by-step for beginners.
   - **Energy**: does this raise / hold / lower the room?
   - **⚠ Risk flags** only when real (tempo stretched too far, key clash, double vocals).

## Reading keys → Camelot (what the engine uses internally)

The engine converts for you, but know the map so you can sanity-check.

| Minor (inner / A) | Camelot | | Major (outer / B) | Camelot |
|---|---|---|---|---|
| Abm/G#m | 1A | | B | 1B |
| Ebm/D#m | 2A | | F#/Gb | 2B |
| Bbm/A#m | 3A | | Db/C# | 3B |
| Fm | 4A | | Ab/G# | 4B |
| Cm | 5A | | Eb/D# | 5B |
| Gm | 6A | | Bb/A# | 6B |
| Dm | 7A | | F | 7B |
| Am | 8A | | C | 8B |
| Em | 9A | | G | 9B |
| Bm | 10A | | D | 10B |
| F#m/Gbm | 11A | | A | 11B |
| Dbm/C#m | 12A | | E | 12B |

## Harmonic rules (Camelot wheel), beginner version

From any track, these next-keys sound good — in rough order of safety:
- **Same key** (8A→8A): perfect, invisible blend. Energy-neutral.
- **±1 same letter** (8A→9A or 7A): one step around the wheel. Smooth. `+1` lifts energy, `-1` settles it.
- **Same number, switch letter** (8A→8B): relative major/minor — same notes, brighter/moodier feel. Very usable.
- **+7 "energy boost"** (8A→3A): a bolder lift. Works, but keep the EQ clean and avoid overlapping vocals.
- **Anything else**: treat as a clash — only blend if one side is drums/instrumental, or use a cut/echo
  so the two keys never ring together.

## Tempo rules

- **≤3% BPM gap**: easy, just beatmatch/sync.
- **3–6%**: fine with a tempo nudge.
- **6–8%**: noticeable pitch shift if you beatmatch — prefer a quick transition (cut/echo/filter).
- **>8%**: don't try to beatmatch. Use a filter/echo/cut transition, a **tempo bridge** track, or
  **half/double-time** (e.g. a 140 track sits over a 70 track — the engine flags this automatically).

## Track types — pick the transition to match (the open-format core)

rekordbox BPM/key is only trustworthy for **grid-locked** tracks. Judge each track:

- **Grid-locked electronic (house/techno, most EDM):** steady computer-made beat, long intro/outro.
  → Long beatmatched blends. **Bass swap** is your bread and butter. Mix over 16–32 bars on phrase lines.
- **Live-drummer tracks (indie rock, classic rock, much older music):** tempo *drifts*; the rekordbox
  grid will slowly slip. Don't trust auto-sync for a long blend. → Mix in/out on the **intro/outro or a
  breakdown**, ride the tempo by ear, or do a **clean cut / echo-out** on a phrase end. Keep blends short.
- **Vocal-heavy pop (Hindi, Tamil, indie, Top-40):** vocals run through most of the track and **two
  vocals at once = mush**. → Bring the new track in during its **intro before the vocal starts**, or mix
  out during an instrumental break. **Echo-out** the outgoing vocal and cut. Never overlap two lead vocals.
- **Cross-genre jumps (rock → house, Tamil → techno, etc.):** tempo and grid won't line up. → Use a
  **filter sweep**, **echo-out + cut on the drop**, or bridge through a track that sits between the two
  tempos/energies. Match **energy and key** first; perfect beatmatch is optional here.

When unsure what type a track is, say so and give the safer (shorter/cut-based) option.

## Energy arc / set planning

- Track the room's energy as a line: warm-up → build → peak → comedown.
- `+1` and `+7` moves and faster/brighter tracks push energy **up**; `-1`, relative-minor, and
  slower/moodier tracks bring it **down**.
- For a full crate, sequence so each step is harmonically legal AND moves energy the intended direction.
  Avoid big tempo jumps back-to-back; spread your biggest tracks out rather than front-loading them.

## Risk flags — call these out when present

- ⚠ **Tempo stretch >6%** if beatmatching — pitch/vocals will sound off; suggest a cut/echo instead.
- ⚠ **Key clash** (not same/±1/relative/+7) — only safe if one side is instrumental during the overlap.
- ⚠ **Double vocals** — two lead vocals overlapping; stagger them or cut.
- ⚠ **Live-drummer long blend** — grid will drift; keep it short or beat-ride by ear.
- ⚠ **Energy whiplash** — huge jump up/down that could clear the floor; flag if it doesn't match the stated vibe.

## Transition recipes

Detailed, beginner step-by-step recipes (bass swap, echo-out, filter fade, cut-on-the-one, looping,
tempo bridge) live in `reference/playbook.md` — read it when giving how-to-mix instructions.

## Notes

- Always run `mixcheck.py` for the numbers; don't compute Camelot in your head.
- If the user's rekordbox shows Camelot instead of classical, the engine accepts both — no problem.
- Be concrete and brief. A beginner mid-set wants "bring it in on the intro, kill the bass, swap on the
  next drop" — not a theory lecture.
