#!/usr/bin/env python3
"""
mixcheck.py — harmonic + BPM compatibility engine for DJ mixing.

Give it a CURRENT track and one or more CANDIDATE tracks (key + BPM).
It converts musical keys to the Camelot wheel, scores the harmonic
relationship and the tempo gap, and ranks the candidates.

This handles the deterministic MATH only. Qualitative judgment
(vocals, track type, energy, transition choice) lives in SKILL.md.

Usage:
  mixcheck.py --current "Am 124" --to "C 126" --to "Em 128"
  mixcheck.py --current "F#m,90" --to "Bm,92" --to "A,120" --json

Track format: "KEY BPM" or "KEY,BPM"
  KEY accepts classical (Am, F#, C, Bbm, Dbm...) OR Camelot (8A, 5B).
  Minor keys end in 'm' in classical notation (Am, F#m). Major has no suffix.
  BPM is optional; omit it to score harmony only ("Am" or "Am ?").
"""
import argparse
import json
import re
import sys

# --- classical key -> Camelot ---------------------------------------------
# Outer wheel = B (major), inner wheel = A (minor).
MAJOR = {
    'B': '1B', 'CB': '1B',
    'F#': '2B', 'GB': '2B',
    'DB': '3B', 'C#': '3B',
    'AB': '4B', 'G#': '4B',
    'EB': '5B', 'D#': '5B',
    'BB': '6B', 'A#': '6B',
    'F': '7B',
    'C': '8B',
    'G': '9B',
    'D': '10B',
    'A': '11B',
    'E': '12B',
}
MINOR = {
    'AB': '1A', 'G#': '1A',
    'EB': '2A', 'D#': '2A',
    'BB': '3A', 'A#': '3A',
    'F': '4A',
    'C': '5A',
    'G': '6A',
    'D': '7A',
    'A': '8A',
    'E': '9A',
    'B': '10A',
    'F#': '11A', 'GB': '11A',
    'DB': '12A', 'C#': '12A',
}
CAMELOT_RE = re.compile(r'^(1[0-2]|[1-9])([AB])$', re.I)


def to_camelot(key):
    """Normalize a key string to a Camelot code like '8A'. Returns None if unparseable."""
    if key is None:
        return None
    k = key.strip()
    if not k:
        return None
    m = CAMELOT_RE.match(k)
    if m:
        return m.group(1) + m.group(2).upper()
    # classical
    is_minor = k[-1] in ('m', 'M') and len(k) > 1 and not CAMELOT_RE.match(k)
    # treat trailing 'm' as minor only when it's not a standalone note edge case
    raw = k
    minor = False
    if raw.lower().endswith('min'):
        raw = raw[:-3]
        minor = True
    elif raw.endswith('m'):
        raw = raw[:-1]
        minor = True
    elif raw.lower().endswith('maj'):
        raw = raw[:-3]
    note = raw.strip().upper().replace('♯', '#').replace('♭', 'B')
    # normalize: first char is letter, optional accidental
    table = MINOR if minor else MAJOR
    return table.get(note)


def parse_camelot(code):
    m = CAMELOT_RE.match(code)
    return int(m.group(1)), m.group(2)


# --- harmonic scoring ------------------------------------------------------
def harmonic(cur, cand):
    """Return (label, score 0-100, note) for moving cur -> cand on the wheel."""
    if not cur or not cand:
        return ("unknown key", 0, "couldn't read one of the keys")
    n1, l1 = parse_camelot(cur)
    n2, l2 = parse_camelot(cand)
    diff = (n2 - n1) % 12
    if l1 == l2:
        if diff == 0:
            return ("perfect — same key", 100, "energy-neutral, will sound like one track")
        if diff == 1:
            return ("+1 adjacent", 92, "smooth; nudges energy UP")
        if diff == 11:
            return ("-1 adjacent", 92, "smooth; nudges energy DOWN")
        if diff == 7:
            return ("+7 energy boost", 78, "dominant jump — lifts energy, slightly bolder move")
        if diff == 5:
            return ("-5 subdominant", 72, "gentle energy drop, relaxes the room")
        if diff in (2, 10):
            return ("±2 two-step", 55, "noticeable shift — works but get the EQ clean")
        return ("clash risk", 20, "not wheel-adjacent; expect dissonance unless one part is instrumental")
    else:
        if diff == 0:
            return ("relative major/minor", 88, "same number, switches mood (bright<->moody); very usable")
        if diff == 3 and l1 == 'A' and l2 == 'B':
            return ("minor->major +3", 60, "mood lift; advanced, keep vocals out of the overlap")
        if diff == 9 and l1 == 'B' and l2 == 'A':
            return ("major->minor -3", 60, "mood drop; advanced, keep vocals out of the overlap")
        return ("cross-wheel clash risk", 25, "different letter & number — only blend if one side is drums/instrumental")


# --- bpm scoring -----------------------------------------------------------
def bpm_score(b1, b2):
    """Return (label, score 0-100, note, adjusted_pct)."""
    if not b1 or not b2:
        return ("bpm unknown", 50, "no BPM to compare — match by ear", None)
    # consider half/double time
    candidates = [(b2, ''), (b2 * 2, ' (double-time)'), (b2 / 2, ' (half-time)')]
    best = None
    for tgt, tag in candidates:
        pct = abs(tgt - b1) / b1 * 100
        if best is None or pct < best[0]:
            best = (pct, tgt, tag)
    pct, tgt, tag = best
    if pct <= 1:
        return (f"locked{tag}", 100, "near-identical tempo, trivial beatmatch", pct)
    if pct <= 3:
        return (f"easy{tag}", 92, "small nudge, very mixable", pct)
    if pct <= 6:
        return (f"comfortable{tag}", 80, "fine with a tempo adjust / sync", pct)
    if pct <= 8:
        return (f"stretch{tag}", 55, "noticeable pitch shift if beatmatched — consider a cut/echo transition", pct)
    return (f"far apart{tag}", 25, "too far to beatmatch cleanly — use filter/echo/cut or a tempo bridge", pct)


def overall(h_score, b_score):
    # harmony weighted a bit heavier than tempo for open-format selection
    return round(h_score * 0.55 + b_score * 0.45)


def parse_track(s):
    s = s.strip()
    parts = re.split(r'[,\s]+', s, maxsplit=1)
    key = parts[0]
    bpm = None
    if len(parts) > 1:
        m = re.search(r'[\d.]+', parts[1])
        if m:
            bpm = float(m.group())
    return key, bpm


def main():
    ap = argparse.ArgumentParser(description="DJ harmonic + BPM compatibility checker")
    ap.add_argument('--current', '-c', required=True, help='current track "KEY BPM"')
    ap.add_argument('--to', '-t', action='append', default=[], help='candidate track "KEY BPM" (repeatable)')
    ap.add_argument('--json', action='store_true', help='emit JSON')
    args = ap.parse_args()

    ck, cb = parse_track(args.current)
    cur_cam = to_camelot(ck)
    results = []
    for cand in args.to:
        tk, tb = parse_track(cand)
        cand_cam = to_camelot(tk)
        h_label, h_score, h_note = harmonic(cur_cam, cand_cam)
        b_label, b_score, b_note, pct = bpm_score(cb, tb)
        results.append({
            'input': cand,
            'key': tk, 'camelot': cand_cam, 'bpm': tb,
            'harmony': {'label': h_label, 'score': h_score, 'note': h_note},
            'tempo': {'label': b_label, 'score': b_score, 'note': b_note,
                      'pct': round(pct, 1) if pct is not None else None},
            'overall': overall(h_score, b_score),
        })
    results.sort(key=lambda r: r['overall'], reverse=True)

    payload = {
        'current': {'key': ck, 'camelot': cur_cam, 'bpm': cb},
        'candidates': results,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
        return

    print(f"\nCURRENT: {ck} ({cur_cam or '??'})" + (f" @ {cb:g} BPM" if cb else ""))
    print("=" * 60)
    if not results:
        print("No candidates given. Add with --to \"KEY BPM\".")
        return
    for i, r in enumerate(results, 1):
        cam = r['camelot'] or '??'
        bpm = f"{r['bpm']:g}" if r['bpm'] else '?'
        print(f"\n{i}. {r['key']} ({cam}) @ {bpm} BPM   ── score {r['overall']}/100")
        print(f"   harmony: {r['harmony']['label']} ({r['harmony']['score']}) — {r['harmony']['note']}")
        t = r['tempo']
        pct = f" [{t['pct']}%]" if t['pct'] is not None else ""
        print(f"   tempo:   {t['label']} ({t['score']}){pct} — {t['note']}")
    print()


if __name__ == '__main__':
    main()
