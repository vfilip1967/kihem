"""Default Neanes playback tempo per genre, from the printed «Χρονικὴ Ἀγωγή».

The owner photographed the printed table (pp. 119–122) and asked that every
piece play at its «Ἐπικρατήσασα» tempo — the tempo that has prevailed in
practice, not the «Παραδόσεως» one.  The values below transcribe that column in
«κτύποι τὸ λεπτόν» (Maelzel beats per minute, 40–208); the single zig-zag glyph
in the printed table marks a return to the piece's starting tempo and needs no
number here.

Neanes treats the tempo of a score as *its own*: the player multiplies the bpm
in effect by ``audioOptions.speed``.  We therefore do not rewrite the Tempo
elements of a ``.byzx`` (the printed and verified tempo changes inside a score
must keep their proportion); instead each catalogue entry gets a
``playback_speed`` so that the tempo heard at the first note is the prevailing
one:

    playback_speed = prevailing_bpm / start_bpm

``start_bpm`` is the tempo in effect before the score's first ``Note`` — the
first Tempo element when the score opens with one, otherwise Neanes' own 120.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from typing import Any

#: Neanes' tempo when a score opens without an explicit Tempo element.
NEANES_DEFAULT_BPM = 120.0

#: The «Ἐπικρατήσασα» column, verbatim.  A single number is printed once; a
#: pair is the printed range.  The printed table spans pp. 119–122.
TEMPO_TABLE: dict[str, int | tuple[int, int]] = {
    "Ἀναβαθμοί": 160,
    "Καθίσματα Ὄρθρου": 126,
    "Ἐξαποστειλάρια Ὄρθρου": (88, 92),
    "Ἀπολυτίκια Ὄρθρου": 160,
    "Ἀπολυτίκια Ἑσπερινοῦ": 126,
    "Ἀπολυτίκια μετὰ τὴν Εἴσοδον": (126, 132),
    "Στιχηρὰ Αἴνων": (116, 126),
    "Στιχηρὰ Ἀποστίχων": (132, 138),
    "Στιχηρὰ Ἑσπερινῶν": 120,
    "Στιχηρὰ Κατανυκτικά": 160,
    "Δοξαστικὰ Αἴνων": (70, 80),
    "Δοξαστικὰ Ἀποστίχων": (108, 112),
    "Δοξαστικὰ Ἑσπερινῶν": (70, 80),
    "Θεοτοκία Ἑσπερινῶν": 96,
    "Θεοτοκία Ἀποστίχων": (120, 138),
    "Θεοτοκία Αἴνων": 108,
    "Ἐωθινὰ τῆς Ὀκτωήχου": (70, 80),
    "Ἰδιόμελα Αἴνων καὶ Ἑσπερινῶν": (120, 126),
    "Ἰδιόμελα Ἀποστίχων": (176, 184),
    "Μακαρισμοὶ Θ. Λειτουργίας": 152,
    "Προκείμενα Ἑβδομάδος": (112, 116),
    "Προκείμενα Μ. Τεσσαρακοστῆς": (48, 50),
    "Προκείμενα Διακαινησίμου": 132,
    "Πολυέλεοι": (112, 120),
    "Θεὸς Κύριος Ὄρθρου": 160,
    "Δοξολογίαι ἀργές": 112,
    "Δοξολογίαι σύντομες": (116, 120),
    "Ἀσματικὸν Δοξολογίας": (88, 92),
    "Χερουβικά": (72, 76),
    "Κοινωνικά": 56,
    "Λειτουργικά": (84, 100),
    "Λειτουργικὰ Μ. Βασιλείου": (216, 224),
    "Λειτουργικὰ Μ. Βασιλείου (δίσημα)": (108, 112),
    "Ἀντίφωνα Θ. Λειτουργίας": (138, 144),
    "Ἄξιον ἐστὶν Θ. Λειτουργίας": (84, 120),
    "Τρισάγιον": 112,
    "Μεγαλυνάρια Θ. Λειτουργίας": 120,
    "Εὐλογητάρια σύντομα": 152,
    "Εὐλογητάρια ἀργά": 144,
    "Εὐλογητάρια Μ. Σαββάτου": 168,
    "Ν΄ Ψαλμὸς Β΄": (176, 184),
    "Ν΄ Ψαλμὸς (βαρύ)": 168,
    "Α΄ Ἀντίφωνον Δ΄ ἤχου": 60,
    "Κεκραγάρια Ἰακώβου": (100, 104),
    "Κεκραγάρια Εἱρμολογικά": 152,
    "Κεκραγάρια Κατανυκτικῶν": 152,
    "Κεκραγάρια Στιχηραρικά": 92,
    "Κανὼν Ὄρθρου": 144,
    "Καταβασίες": (108, 112),
    "Καταβασίες Μ. Ἑβδομάδος": (108, 116),
    "Καταβασίες «Τῷ Σωτῆρι Θεῷ»": (80, 84),
    "Θ΄ Ὠδὴ (Τιμιωτέρα)": 156,
    "Ὕμνοι Ἀπολύσεως": 164,
    "Τυπικά": 164,
    "Ὑπερευλογημένη": 138,
    "Φῶς ἱλαρόν": 104,
    "Φῶς ἱλαρὸν (σύντομον)": (88, 92),
    "Χριστὸς ἀνέστη": (96, 100),
    "Δεῦτε λάβετε φῶς": 66,
    "Ὁ Μονογενής": 168,
    "Νῦν αἱ Δυνάμεις": (56, 60),
    "Ὅτε ἐκ τοῦ ξύλου": 80,
    "Πάντων προστατεύεις": 80,
    "Σὲ τὸν ἀναβαλλόμενον": 84,
    "Σήμερον σωτηρία": 160,
    "Τὸν Κύριον Ὑμνεῖτε": 160,
    "Κανὼν Ἀκαθίστου": (42, 46),
    "Ἰδοὺ ὁ Νυμφίος": 96,
    "Ἰδοὺ ὁ Νυμφίος (δεύτερον)": 80,
    "Κρατήματα": 100,
    "Προσόμοια γενικῶς": 116,
    "Προσόμοια ἀργά": (116, 120),
    "Πασαπνοάρια Ἰακώβου": 104,
    "Πασαπνοάρια Εἱρμολογικά": (144, 160),
    "Πασαπνοάρια Στιχηραρικά": (116, 126),
    "Ἀλληλούϊα Ἀποστόλου": (100, 108),
    "Ἀνάστα ὁ Θεός": 88,
    "Ἐγκώμια Ἐπιταφίου": 120,
    "Εἰσόδια": 88,
    "Κοντάκια ἀργά": (80, 92),
    "Κοντάκια σύντομα": (112, 128),
    "Καθίσματα Μ. Ἑβδομάδος": 104,
    "Καθίσματα Μ. Πέμπτης": 100,
    "Καθίσματα Χριστουγέννων": 56,
    "Ἀσματικὸν Νεκρώσιμον": (58, 66),
    "Ἀσματικὸν Σταυροῦ": (58, 66),
    "Δύναμις": 104,
    "Γεύσασθε": (84, 88),
    "Δόξα σοι, Κύριε (Εὐαγγελίου)": 76,
}


def resolve(value: int | tuple[int, int]) -> int:
    """Resolve a printed value or range to one bpm (ranges by midpoint)."""

    if isinstance(value, tuple):
        low, high = value
        return int(round((low + high) / 2))
    return int(value)


#: A resolved number for every printed row, e.g. ``PREVAILING["Ἀναβαθμοί"]``.
PREVAILING: dict[str, int] = {name: resolve(value) for name, value in TEMPO_TABLE.items()}

#: The genre of a catalogue entry mapped to its default bpm.
GENRE_BPM: dict[str, int] = {
    "apolytikion-orthrou": PREVAILING["Ἀπολυτίκια Ὄρθρου"],
    "anastasis-o-theos": PREVAILING["Ἀνάστα ὁ Θεός"],
    "anavathmoi": PREVAILING["Ἀναβαθμοί"],
    "antiphon-t4-alpha": PREVAILING["Α΄ Ἀντίφωνον Δ΄ ἤχου"],
    "ainoi": PREVAILING["Στιχηρὰ Αἴνων"],
    "pasa-pnoi": PREVAILING["Πασαπνοάρια Στιχηραρικά"],
    "eothina": PREVAILING["Ἐωθινὰ τῆς Ὀκτωήχου"],
    "doxologia-argi": PREVAILING["Δοξολογίαι ἀργές"],
    "doxologia-syntomi": PREVAILING["Δοξολογίαι σύντομες"],
    "cheroubikon": PREVAILING["Χερουβικά"],
    "koinonikon": PREVAILING["Κοινωνικά"],
    "leitourgika": PREVAILING["Λειτουργικά"],
    "axion-estin": PREVAILING["Ἄξιον ἐστὶν Θ. Λειτουργίας"],
    "trisagion": PREVAILING["Τρισάγιον"],
    "monogenis": PREVAILING["Ὁ Μονογενής"],
    "evlogitaria-syntoma": PREVAILING["Εὐλογητάρια σύντομα"],
    "evlogitaria-arga": PREVAILING["Εὐλογητάρια ἀργά"],
    "kanon-orthrou": PREVAILING["Κανὼν Ὄρθρου"],
    "psalmos-50": PREVAILING["Ν΄ Ψαλμὸς Β΄"],
    "timiotera": PREVAILING["Θ΄ Ὠδὴ (Τιμιωτέρα)"],
    "katavasia": PREVAILING["Καταβασίες"],
    "katavasia-megalis-ebdomados": PREVAILING["Καταβασίες Μ. Ἑβδομάδος"],
    "katavasia-to-sotiri": PREVAILING["Καταβασίες «Τῷ Σωτῆρι Θεῷ»"],
    # The printed table splits kontakia into a slow (80–92) and a short
    # (112–128) family, but the catalogue entries carry no style marker; the
    # short family's resolved value is the neutral default used here.
    "kontakion": PREVAILING["Κοντάκια σύντομα"],
}

#: Technical EZ pilot scores, not chants: they keep Neanes' own 120 bpm.
PILOT_GENRES = frozenset({"pilot"})


def _has(score_id: str, *needles: str) -> bool:
    return any(needle in score_id for needle in needles)


def score_genre(score_id: str, title: str = "", incipit: str = "") -> str:
    """Classify one catalogue entry into a :data:`GENRE_BPM` key.

    The catalogue ids are stable and encode the source collection and piece
    family, so they are matched first; the title is only used for the
    Psalm-50/katavasia exceptions.  Unknown ids raise ``KeyError`` so a new
    score cannot silently take the wrong default.
    """

    if "formula1p-ez" in score_id:
        return "pilot"
    if score_id.startswith("papline-kat-") or score_id.startswith("papline-katavasies-"):
        # Great Saturday's katavasies are the printed «Μ. Ἑβδομάδος» family;
        # the slow «Τῷ Σωτῆρι Θεῷ» row is the Ascension forefeast's first ode.
        if "-megsab-" in score_id:
            return "katavasia-megalis-ebdomados"
        if "Τῷ Σωτῆρι" in incipit:
            return "katavasia-to-sotiri"
        return "katavasia"
    if "anavathmoi" in score_id:
        # The printed table singles out «Α΄ Ἀντίφωνον Δ΄ ἤχου» (60) — the slow
        # traditional setting of «Ἐκ νεότητός μου».  Only the standalone score
        # of that name takes it; the three antiphonus of a tone's ἀναβαθμοί are
        # one continuous setting and follow the general 160.
        if "first-antiphon" in score_id:
            return "antiphon-t4-alpha"
        return "anavathmoi"
    if _has(score_id, "cher"):
        return "cheroubikon"
    if _has(score_id, "koin"):
        return "koinonikon"
    if _has(score_id, "tim-"):
        return "timiotera"
    if _has(score_id, "eothinon"):
        return "eothina"
    if _has(score_id, "pasa-pnoi"):
        return "pasa-pnoi"
    if _has(score_id, "ainoi", "ain-stich", "stich-all"):
        return "ainoi"
    if _has(score_id, "evlogitaria"):
        return "evlogitaria-syntoma" if "short" in score_id else "evlogitaria-arga"
    if _has(score_id, "canon-ode"):
        return "kanon-orthrou"
    if _has(score_id, "psalm-50"):
        return "psalmos-50"
    if _has(score_id, "monogenis"):
        return "monogenis"
    if _has(score_id, "trisagion"):
        return "trisagion"
    if _has(score_id, "kontakion"):
        return "kontakion"
    if score_id.startswith("papline-dox-"):
        return "doxologia-argi"
    if _has(score_id, "doxologia"):
        return "doxologia-syntomi"
    if _has(score_id, "axion-estin"):
        return "axion-estin"
    if "ananas-line7" in score_id:
        return "anastasis-o-theos"
    if _has(score_id, "apolytikion", "lithou-sfragisthentos", "ote-katilthes"):
        # Checked before the generic "lit" match: "lithou-sfragisthentos"
        # contains "lit" and is the resurrectional apolytikion of tone 1.
        return "apolytikion-orthrou"
    if _has(score_id, "lit"):
        return "leitourgika"
    raise KeyError(f"Δεν υπάρχει χρονικὴ ἀγωγὴ γιὰ τὸ τεκμήριο {score_id!r}")


def default_bpm(score_id: str, title: str = "", incipit: str = "") -> int | None:
    """Return the prevailing bpm for a catalogue entry, or ``None`` for pilots."""

    genre = score_genre(score_id, title, incipit)
    if genre in PILOT_GENRES:
        return None
    return GENRE_BPM[genre]


def iter_elements(document: Any) -> Iterator[dict[str, Any]]:
    """Yield the musical elements of a parsed ``.byzx`` in reading order."""

    staff = document.get("staff") if isinstance(document, dict) else None
    if isinstance(staff, dict) and isinstance(staff.get("elements"), list):
        staves: Iterable[Any] = (staff,)
    elif isinstance(staff, dict):
        staves = (staff[key] for key in sorted(staff))
    elif isinstance(staff, list):
        staves = staff
    else:
        return
    for stave in staves:
        if isinstance(stave, dict):
            for element in stave.get("elements") or ():
                if isinstance(element, dict):
                    yield element


def start_bpm(elements: Iterable[dict[str, Any]]) -> float:
    """Tempo in effect before the first note (Neanes' 120 when unmarked)."""

    for element in elements:
        kind = element.get("elementType")
        if kind == "Tempo":
            bpm = element.get("bpm")
            if isinstance(bpm, (int, float)) and bpm > 0:
                return float(bpm)
        elif kind == "Note":
            break
    return NEANES_DEFAULT_BPM


def playback_speed(bpm: int, start: float) -> float:
    """Multiplier that makes the score open at ``bpm``."""

    if not 0 < start <= 500:
        raise ValueError(f"Μη έγκυρη αρχικὴ χρονικὴ ἀγωγή: {start!r}")
    speed = round(bpm / start, 4)
    if not 0.1 <= speed <= 3:
        raise ValueError(f"Ταχύτητα εκτός ορίων γιὰ {bpm} bpm καὶ αρχὴ {start}: {speed}")
    return speed
