# Ison (isokratima) rules used by Kihem

Status: working defaults, **not psaltis-verified**. Recorded 2026-11-07, re-measured 2026-12-03.

## Where the ison comes from
1. **Marks in the PDF** (40 catalogue entries, 38 unique scores): the small blue ison letters of the papline PDFs are converted to `ison: "Ison.X"` events of the `.byzx`. They always win. Neanes plays them with its own synth; the public page also offers «Ίσον mp3» (numbered mp3 loops, `src/isokratis.py ISON_MARK_NUMBERS`).
2. **Automatic default** for scores without marks (338): `DigitalScoreCatalog.auto_ison_marks` in `src/digital_scores.py`, using `default_ison_for` in `src/isokratis.py` and the genus table `src/data/ison_genus.json`. When the table has no entry, the unambiguous genus word of the tone label («διατονικός», «εναρμόνιος») is used instead.

## Numbered MP3 drones
The filename formula is `base + register + semitone × 6` (Byzantine moria), inherited unchanged from the legacy `oldapp/isokratis_new.aia` app. Two source-media defects are corrected at playback time, without touching the files (which live outside Git):

- `144.mp3` (high Κε) decodes to bit-identical PCM to `72.mp3` (low Κε) — the high recording was never made and the low one was copied as a placeholder. `ISON_OCTAVE_UP` makes the player set `preservesPitch = false; playbackRate = 2` for that number only, restoring the missing octave (53.98 → ~108 Hz). The rest of the set remains one octave below the Neanes synth.
- The drones were not loudness-normalised (steady-state RMS from −13.0 dBFS for Πα/Δη to −14.1 dBFS for Νη). `ISON_GAINS` levels them to about −13.5 dBFS; the slider gain is applied on top, in both the manual player and the score page (including the Web Audio route used on iOS).

## Neanes itself
Neanes has no mode→ison table and no melody-following rule: an ison applies from the note that carries it until the next mark; before the first mark there is none; `Ison.Unison` makes the drone double the melody (the mp3 mode keeps silent there).

## Automatic defaults (current)
| Mode | Default | Notes |
|---|---|---|
| α΄ | Πα | real marks: Πα 61 %, Νη 23 %, Δι 9 % |
| β΄ hard chromatic | Πα | |
| β΄ soft chromatic | per Martyria segment: median melody ≤ Δι → Βου, above → Δι | 0.85–0.86 note agreement (4 pieces, 187 notes); the Δι threshold is only ~1 mark better than Γα |
| γ΄ | Γα | no real data |
| δ΄ | follows the opening note: Δι→Δι, Πα→Πα, else Βου | real marks (Δι-start pieces): Δι 57 %, Πα 22 %, Βου 17 % ; Πα for Βου-start pieces was NOT testable (no data) |
| πλ. α΄ | Πα | real: Πα 70 % |
| πλ. β΄ hard | Πα | real: Πα 76 % |
| πλ. β΄ soft | Δι | no real data (theory: Δι or Βου) |
| βαρύς enharmonic | Γα | the genus comes from the label when the table has no entry |
| βαρύς diatonic / no genus | Ζω | 9 pieces: Ζω 51 %, Πα 43 % — pieces differ, no single constant fits (leave-one-piece-out 0.37) |
| πλ. δ΄ | Νη; «ἐκ τοῦ Γα» (label or start Γα) → Γα | real isons move a lot (Δι 39, Νη 22, ΔιLow 14, Πα 12 %); no constant fits (Δι alone 0.39) |
Extra rule (modes δ΄ and πλ. δ΄ only): a Martyria segment whose median melody lies **above the mode threshold** gets Δι — Δι for δ΄, **Πα for πλ. δ΄** (`_DI_RULE_THRESHOLDS` in `src/digital_scores.py`). Agreement with the real marks: πλ. δ΄ 0.22 → 0.48 (with the older Δι threshold only 0.33); δ΄ stays 0.57 because those pieces already open on Δι. It lowered agreement in πλ. α΄/πλ. β΄, so it is not used there.

## Re-measurement 2026-12-03
Method: the 40 marked catalogue entries deduplicate to **38 unique scores** (same marks and same written notes, e.g. `papline-cher-t7-lampadarios-private-draft` = `papline-cherubikon-lambadarios-varys-private-draft`), **7 469 notes**, **440 marks** (28 of them `Unison`). Agreement is note-weighted: every mark counts from its note to the next one, `Unison` excluded from pitch statistics.

What the marks show:
- The first mark sits on the first note in 35/38 scores; a mark lasts 8–12 notes on average.
- Only **36/440** marks fall on the first note after a Martyria, so the Martyria-segment split in `auto_ison_marks` is a convenient approximation, not something the PDFs do. «Ison = note of the Martyria» scored 0.12–0.43 and «ison = most frequent melody note of the segment» 0.09–0.31, so neither is used.
- The drone changes 2–6 times per score and moves by a fourth/fifth with the melody's register (e.g. α΄ Πα with Κε/ΚεLow, πλ. α΄ Πα with ΚεLow/Ζω, δ΄ Δι with Πα/Βου). A two-band «median ≤ threshold → low, else high» rule reaches 0.60–0.83 in α΄/β΄/δ΄/πλ. α΄/πλ. β΄, but 0.37 in βαρύς and 0.41 in πλ. δ΄.
- Overall agreement of the automatic defaults with the real marks rose from 0.487 to 0.607 with the 2026-12-03 changes (label genus, βαρύς → Ζω, πλ. δ΄ Πα threshold, β΄ soft Δι threshold).

## Checking a new transcription
`digital_scores/check_auto_ison.py` prints the automatic ison Kihem would apply, without writing anything:

```sh
# a draft .byzx that is not in the catalogue yet
python3 digital_scores/check_auto_ison.py my-hymn.byzx --tone-label "Ἦχος δ΄ · Δι · διατονικός"

# a score that is already in the catalogue
python3 digital_scores/check_auto_ison.py --score-id <score-id>

# all 338 unmarked scores
python3 digital_scores/check_auto_ison.py
```

It shows the mode, the genus actually used and its origin (`πίνακας`, `ετικέτα` or `—`), the default note and the marks with their element positions. It warns when the tone label names no mode, when the `.notes.json` sidecar is missing (one mark for the whole piece), when a mode that needs the genus has none, and that mode 3 rests on theory. `--genus` / `--start` override the table for a single run, so a draft can be checked with the genus read from the PDF before `ison_genus.json` is updated. The checker never edits the catalogue or the `.byzx`.

## Genus detection
In the papline PDFs the genus is printed as the small note letters/fthora signs beside the martyria (e.g. the small Πα of plagal-2 = hard chromatic, the small Γα = enharmonic). `src/data/ison_genus.json` (303 scores) was made by reading them (opencode, `lib/genus_scan.py` in the private workspace /root/anast-work).

## Sources
byzantinechant.org (Takis/Melling, «Reading Psalmodia»), analogion.com (Isokratema, Ison for second mode, Barys), kelfar.net Byzantine music guide, Wikipedia «Ison (music)», Unicode TN20; Neanes issues #1588 and #2138. No source gives a complete machine-readable table; practice differs by school.

## Caveat
The evaluation sample is small: 38 unique marked scores (7 469 notes, 440 marks), almost all from one edition (papline: Lambadarios, Nikolaidis, Karakasis). They are the editor's marks, not a universal tradition, and the counts are note-weighted rather than duration-weighted. βαρύς, δ΄ and πλ. δ΄ rest on 2–9 scores. Re-measure when more scores with real marks exist.
