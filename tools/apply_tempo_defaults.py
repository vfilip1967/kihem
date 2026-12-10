"""Write the default playback speed of every digital score into the catalogue.

The owner asked that every piece play at the tempo of the «Ἐπικρατήσασα»
column of the printed «Χρονικὴ Ἀγωγή».  Neanes multiplies the tempo of a score
by ``audioOptions.speed``, so the catalogue stores one ``playback_speed`` per
score instead of editing the ``.byzx`` files:

    playback_speed = prevailing_bpm / start_bpm

``start_bpm`` is the tempo in force before the score's first note (the first
Tempo element when the score opens with one, otherwise Neanes' own 120).  The
Tempo elements inside a score are therefore scaled by the same factor, exactly
as when a singer moves the player's speed control — the internal tempo changes
keep their proportion and the piece opens at the prevailing tempo.

Scores are read from the running library (``/var/lib/kihem/digital-scores``)
because that is the directory the generator's ``byzx_filename`` fields point
to.  An unknown score id is a hard error: a new score must be classified in
``src/tempo_defaults.py`` before it can ship.

Run from the repository root:

    python tools/apply_tempo_defaults.py                # rewrite the catalogue
    python tools/apply_tempo_defaults.py --check        # verify, write nothing
    python tools/apply_tempo_defaults.py --scores-dir /path/to/scores
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from tempo_defaults import (  # noqa: E402  (path setup must come first)
    default_bpm,
    iter_elements,
    playback_speed,
    start_bpm,
)

CATALOGUE_PATH = ROOT / "src" / "data" / "digital_scores.json"
DEFAULT_SCORES_DIR = Path("/var/lib/kihem/digital-scores")


def with_speed(entry: dict, speed: float) -> dict:
    """Return the entry with ``playback_speed`` placed right after ``id``."""

    updated: dict = {}
    for key, value in entry.items():
        if key == "playback_speed":
            continue
        updated[key] = value
        if key == "id":
            updated["playback_speed"] = speed
    if "playback_speed" not in updated:
        updated["playback_speed"] = speed
    return updated


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--scores-dir",
        type=Path,
        default=DEFAULT_SCORES_DIR,
        help="directory holding the .byzx files (default: %(default)s)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="report differences instead of writing the catalogue",
    )
    args = parser.parse_args(argv)

    raw = CATALOGUE_PATH.read_text(encoding="utf-8")
    catalogue = json.loads(raw)
    scores = catalogue["scores"]

    updated_scores = []
    missing = []
    changes = []
    for entry in scores:
        filename = entry.get("byzx_filename") or f"{entry['id']}.byzx"
        path = args.scores_dir / filename
        if not path.is_file():
            missing.append(str(path))
            updated_scores.append(entry)
            continue
        document = json.loads(path.read_text(encoding="utf-8"))
        start = start_bpm(iter_elements(document))
        bpm = default_bpm(entry["id"], entry.get("title", ""), entry.get("incipit", ""))
        speed = 1.0 if bpm is None else playback_speed(bpm, start)
        if abs(float(entry.get("playback_speed", 1.0)) - speed) > 1e-9:
            changes.append((entry["id"], entry.get("playback_speed"), speed, bpm, start))
        updated_scores.append(with_speed(entry, speed))

    if missing:
        print("Λείπουν αρχεία παρτιτούρας:", file=sys.stderr)
        for item in missing:
            print(f"  {item}", file=sys.stderr)
        return 2

    serialized = json.dumps(
        {"schema": catalogue.get("schema"), "scores": updated_scores},
        ensure_ascii=False,
        indent=2,
    ) + "\n"

    if args.check:
        if serialized == raw:
            print(f"Εντάξει: {len(scores)} τεκμήρια με τη σωστὴ ταχύτητα.")
            return 0
        print(f"Διαφορὲς σὲ {len(changes)} τεκμήρια:", file=sys.stderr)
        for score_id, old, new, bpm, start in changes[:40]:
            print(f"  {score_id}: {old} → {new} (bpm {bpm}, αρχή {start:g})", file=sys.stderr)
        if len(changes) > 40:
            print(f"  … καὶ {len(changes) - 40} ἀκόμη", file=sys.stderr)
        return 1

    CATALOGUE_PATH.write_text(serialized, encoding="utf-8")
    print(f"Γράφτηκαν {len(scores)} ταχύτητες ({len(changes)} ἀλλαγές).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
