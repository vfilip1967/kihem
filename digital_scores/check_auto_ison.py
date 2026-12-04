#!/usr/bin/env python3
"""Report the automatic ison (isokratima) that Kihem would apply to a score.

Use it before publishing a new transcription, on a draft that is not in the
catalogue yet:

    python3 digital_scores/check_auto_ison.py my-hymn.byzx \\
        --tone-label "Ἦχος δ΄ · Δι · διατονικός"

or on scores that are already in the catalogue:

    python3 digital_scores/check_auto_ison.py --score-id <score-id>
    python3 digital_scores/check_auto_ison.py          # every unmarked score

The report shows the mode, the genus actually used (table, tone label or
none), the resulting marks and the data that is missing: an unreadable tone
label, an absent ``.notes.json`` sidecar (which would leave a single mark for
the whole piece) or a genus the source does not state.  It only reads files;
it never writes to the catalogue or the ``.byzx``.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.digital_scores import (  # noqa: E402
    DigitalScore,
    DigitalScoreCatalog,
    ison_genus_table,
    parallage_label,
)
from src.isokratis import (  # noqa: E402
    ISON_GENUS_VALUES,
    _genus_from_tone_label,
    default_ison_for,
    mode_key_from_tone_label,
)

DEFAULT_CATALOG: Path = ROOT / "src" / "data" / "digital_scores.json"
DEFAULT_ASSETS: Path = Path(
    os.environ.get("KIHEM_DIGITAL_SCORES_DIR", "/var/lib/kihem/digital-scores")
)

# Modes whose automatic ison depends on the genus (soft vs hard chromatic).
_GENUS_SENSITIVE_MODES = ("2", "6")


def _note_name(mark: str) -> str:
    """Return «Δι», «Κε κάτω» … for an ``Ison.*`` value or a ScaleNote name."""

    name = mark[len("Ison.") :] if mark.startswith("Ison.") else mark
    return parallage_label(name) or name


class _SingleScoreCatalog(DigitalScoreCatalog):
    """A catalogue of one draft ``.byzx`` that need not be published yet."""

    def __init__(
        self,
        storage_dir: Path,
        score: DigitalScore,
        *,
        genus_override: bool = False,
        start_override: bool = False,
    ) -> None:
        self.catalog_path = Path()
        self.storage_dir = Path(storage_dir)
        self._score = score
        self.genus_override = genus_override
        self.start_override = start_override

    def scores(self) -> tuple[DigitalScore, ...]:
        return (self._score,)


def _genus_of(score: DigitalScore) -> tuple[str | None, str]:
    """Return the genus that will be used and where it came from."""

    entry = ison_genus_table().get(score.score_id, {})
    if entry.get("genus"):
        return entry["genus"], "πίνακας"
    label_genus = _genus_from_tone_label(score.tone_label)
    if label_genus:
        return label_genus, "ετικέτα"
    return None, "—"


def report(score: DigitalScore, catalog: DigitalScoreCatalog) -> bool:
    """Print the automatic ison for one score.  False when nothing applies."""

    print(score.score_id)
    print(f"  ετικέτα: {score.tone_label or '—'}")
    mode = mode_key_from_tone_label(score.tone_label)
    if mode is None:
        print("  ⚠ Δεν αναγνωρίζεται ήχος στην ετικέτα· δεν θα εφαρμοστεί ίσον.")
        return False

    genus, genus_source = _genus_of(score)
    entry = ison_genus_table().get(score.score_id, {})
    start = entry.get("start")
    parts = [f"ήχος: {mode}"]
    if mode in _GENUS_SENSITIVE_MODES or mode == "7":
        if genus is not None and getattr(catalog, "genus_override", False):
            genus_source = "παράμετρος"
        parts.append(f"γένος: {genus or '—'} ({genus_source})")
    if mode in ("4", "8"):
        start_text = start or "—"
        if start and getattr(catalog, "start_override", False):
            start_text += " (παράμετρος)"
        parts.append(f"αρχή: {start_text}")
    print("  " + " · ".join(parts))

    real = catalog.ison_marks(score)
    if real:
        print(f"  πραγματικά σημάδια: {len(real)}· οι αυτόματοι κανόνες δεν εφαρμόζονται.")
        return True

    default = default_ison_for(mode, genus, score.tone_label, start)
    marks = catalog.auto_ison_marks(score)
    if default is None or not marks:
        print("  ⚠ Δεν βγήκε ίσον (λείπει το .byzx ή ο ήχος).")
        return False

    print(f"  προεπιλογή: {_note_name(default)} ({default})")
    shown = " · ".join(f"[{index}] {_note_name(name)}" for index, name in marks)
    print(f"  σημάδια ({len(marks)}): {shown}")

    byzx = catalog.asset_path(score, "byzx")
    if byzx is not None and not byzx.with_suffix(".notes.json").is_file():
        print("  ⚠ Λείπει το .notes.json· θα εφαρμοστεί ένα μόνο σημάδι για όλο το μέλος.")
    if genus is None and mode in _GENUS_SENSITIVE_MODES:
        print("  ⚠ Δεν δηλώνεται γένος· ο ήχος δεν ξεχωρίζει μαλακό/σκληρό χρωματικό.")
    if genus is None and mode == "7":
        print("  ⚠ Δεν δηλώνεται γένος· μπαίνει Ζω (ο βαρύς εναρμόνιος θέλει Γα).")
    if mode == "3":
        print("  ⚠ Ο γ΄ δεν έχει πραγματικά σημάδια· το Γα είναι θεωρητική προεπιλογή.")
    return True


def _draft_score(path: Path, tone_label: str, score_id: str | None) -> DigitalScore:
    return DigitalScore(
        score_id=score_id or path.stem,
        title="",
        incipit="",
        tone_label=tone_label,
        source_description="",
        source_reference=None,
        source_url=None,
        transcription_by="",
        review_state="needs_review",
        reviewed_by=None,
        notes=None,
        byzx_filename=path.name,
        ocr_filename=None,
        musicxml_filename=None,
        preview_filename=None,
        source_scan_filenames=(),
    )


class _GenusOverride:
    """Temporarily add one genus row to the cached table (CLI overrides)."""

    def __init__(self, score_id: str, genus: str | None, start: str | None) -> None:
        self.score_id = score_id
        self.row = {key: value for key, value in {"genus": genus, "start": start}.items() if value}
        self.table: dict[str, dict[str, str]] = {}
        self.previous: dict[str, str] | None = None

    def __enter__(self) -> None:
        if not self.row:
            return
        self.table = ison_genus_table()
        self.previous = self.table.get(self.score_id)
        self.table[self.score_id] = {**(self.previous or {}), **self.row}

    def __exit__(self, *exc_info: object) -> None:
        if not self.row:
            return
        if self.previous is None:
            self.table.pop(self.score_id, None)
        else:
            self.table[self.score_id] = self.previous


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("byzx", nargs="?", type=Path, help="Δοκίμιο .byzx εκτός καταλόγου")
    parser.add_argument("--tone-label", help="Ετικέτα ήχου, π.χ. «Ἦχος δ΄ · Δι · διατονικός»")
    parser.add_argument(
        "--genus", choices=sorted(ISON_GENUS_VALUES), help="Γένος όταν δεν υπάρχει στον πίνακα"
    )
    parser.add_argument("--start", help="Αρχική νότα όταν δεν υπάρχει στον πίνακα (Thi, Pa, …)")
    parser.add_argument(
        "--score-id",
        action="append",
        default=[],
        help="Καταχώριση καταλόγου (μπορεί να δοθεί πολλές φορές)",
    )
    parser.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG)
    parser.add_argument("--assets", type=Path, default=DEFAULT_ASSETS)
    args = parser.parse_args(argv)

    if args.byzx is not None:
        if not args.tone_label:
            parser.error("χρειάζεται --tone-label μαζί με αρχείο .byzx")
        if not args.byzx.is_file():
            print(f"Δεν βρέθηκε το {args.byzx}", file=sys.stderr)
            return 2
        score = _draft_score(
            args.byzx, args.tone_label, args.score_id[0] if args.score_id else None
        )
        catalog = _SingleScoreCatalog(
            args.byzx.parent,
            score,
            genus_override=bool(args.genus),
            start_override=bool(args.start),
        )
        with _GenusOverride(score.score_id, args.genus, args.start):
            return 0 if report(score, catalog) else 1

    if args.tone_label or args.genus or args.start:
        parser.error("--tone-label/--genus/--start χρειάζονται αρχείο .byzx")

    catalog = DigitalScoreCatalog(args.catalog, args.assets)
    scores = catalog.scores()
    if args.score_id:
        known = {score.score_id for score in scores}
        missing = [score_id for score_id in args.score_id if score_id not in known]
        if missing:
            print("Δεν υπάρχουν στον κατάλογο: " + ", ".join(missing), file=sys.stderr)
            return 2
        chosen = [score for score in scores if score.score_id in set(args.score_id)]
    else:
        chosen = [score for score in scores if not catalog.ison_marks(score)]

    failed = 0
    for position, score in enumerate(chosen):
        if position:
            print()
        if not report(score, catalog):
            failed += 1
    if args.score_id and failed:
        return 1
    print(f"\n{len(chosen)} κομμάτια · {failed} χωρίς ίσον")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
