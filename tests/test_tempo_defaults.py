"""The printed «Χρονικὴ Ἀγωγή» and the playback speed it produces."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from tempo_defaults import (  # noqa: E402
    GENRE_BPM,
    NEANES_DEFAULT_BPM,
    PREVAILING,
    TEMPO_TABLE,
    default_bpm,
    iter_elements,
    playback_speed,
    resolve,
    score_genre,
    start_bpm,
)

CATALOGUE = ROOT / "src" / "data" / "digital_scores.json"
LIVE_SCORES = Path("/var/lib/kihem/digital-scores")


class TableTests(unittest.TestCase):
    """Values read from the photographed pages 119–122."""

    def test_spot_values_match_the_photographs(self):
        self.assertEqual(PREVAILING["Ἀναβαθμοί"], 160)
        self.assertEqual(PREVAILING["Α΄ Ἀντίφωνον Δ΄ ἤχου"], 60)
        self.assertEqual(PREVAILING["Κεκραγάρια Στιχηραρικά"], 92)
        self.assertEqual(PREVAILING["Κοινωνικά"], 56)
        self.assertEqual(PREVAILING["Τρισάγιον"], 112)
        self.assertEqual(PREVAILING["Κανὼν Ἀκαθίστου"], 44)
        self.assertEqual(PREVAILING["Ὁ Μονογενής"], 168)
        self.assertEqual(PREVAILING["Στιχηρὰ Κατανυκτικά"], 160)

    def test_ranges_use_the_midpoint(self):
        self.assertEqual(PREVAILING["Χερουβικά"], 74)          # 72-76
        self.assertEqual(PREVAILING["Ἄξιον ἐστὶν Θ. Λειτουργίας"], 102)  # 84-120
        self.assertEqual(PREVAILING["Λειτουργικά"], 92)        # 84-100
        self.assertEqual(PREVAILING["Στιχηρὰ Αἴνων"], 121)     # 116-126
        self.assertEqual(resolve((48, 50)), 49)
        self.assertEqual(resolve(160), 160)

    def test_every_genre_points_at_a_printed_row(self):
        for genre, bpm in GENRE_BPM.items():
            with self.subTest(genre=genre):
                self.assertIn(bpm, set(PREVAILING.values()))
                self.assertGreaterEqual(bpm, 40)
                self.assertLessEqual(bpm, 208)
        self.assertEqual(TEMPO_TABLE["Ἀναβαθμοί"], 160)


class ClassifierTests(unittest.TestCase):
    def test_known_scores(self):
        cases = {
            "papline-ephesios-t2-anavathmoi-full-private-draft": "anavathmoi",
            "papline-t4-anavathmoi-first-antiphon-private-draft": "antiphon-t4-alpha",
            "papline-koinonikon-aineite-lambadarios-full-private-draft": "koinonikon",
            "papline-cherubikon-lambadarios-line1-private-draft": "cheroubikon",
            "papline-dox-2-lambadarios-private-draft": "doxologia-argi",
            "papline-doxologia-manuel1-tone4-private-draft": "doxologia-syntomi",
            "lithou-sfragisthentos-tone1": "apolytikion-orthrou",
            "ote-katilthes-tone2": "apolytikion-orthrou",
            "papline-ephesios-t1ain-stich-all-private-draft": "ainoi",
            "papline-tim-1-private-draft": "timiotera",
            "papline-kat-megsab-s-α-private-draft": "katavasia-megalis-ebdomados",
            "formula1p-ez-word-short-pilot": "pilot",
        }
        for score_id, genre in cases.items():
            with self.subTest(score_id=score_id):
                self.assertEqual(score_genre(score_id), genre)

    def test_unknown_score_is_an_error(self):
        with self.assertRaises(KeyError):
            score_genre("some-new-score-private-draft")

    def test_the_first_antiphon_of_tone_four_takes_sixty(self):
        self.assertEqual(default_bpm("papline-t4-anavathmoi-first-antiphon-private-draft"), 60)
        self.assertEqual(
            default_bpm("papline-ephesios-t4-anavathmoi-08-private-draft"), 160
        )


class SpeedTests(unittest.TestCase):
    def test_start_bpm_uses_the_tempo_before_the_first_note(self):
        self.assertEqual(
            start_bpm([{"elementType": "Martyria"}, {"elementType": "Note"}]),
            NEANES_DEFAULT_BPM,
        )
        self.assertEqual(
            start_bpm([{"elementType": "Tempo", "bpm": 208}, {"elementType": "Note"}]),
            208.0,
        )
        # A tempo mark after the music has started must not count.
        self.assertEqual(
            start_bpm(
                [
                    {"elementType": "Note"},
                    {"elementType": "Tempo", "bpm": 168},
                ]
            ),
            NEANES_DEFAULT_BPM,
        )

    def test_playback_speed_is_the_ratio_to_the_start(self):
        self.assertAlmostEqual(playback_speed(160, 120), 4 / 3, places=4)
        self.assertEqual(playback_speed(56, 120), 0.4667)
        self.assertEqual(playback_speed(74, 120), 0.6167)

    def test_playback_speed_is_bounded(self):
        with self.assertRaises(ValueError):
            playback_speed(400, 120)
        with self.assertRaises(ValueError):
            playback_speed(40, 0)

    def test_elements_are_read_from_the_staff(self):
        document = {
            "staff": {
                "elements": [
                    {"elementType": "Martyria"},
                    {"elementType": "Note"},
                ]
            }
        }
        self.assertEqual(len(list(iter_elements(document))), 2)


class CatalogueTests(unittest.TestCase):
    def setUp(self):
        self.scores = json.loads(CATALOGUE.read_text(encoding="utf-8"))["scores"]

    def test_every_score_is_classified_and_has_a_speed(self):
        for score in self.scores:
            with self.subTest(score=score["id"]):
                genre = score_genre(score["id"], score["title"], score.get("incipit", ""))
                speed = score["playback_speed"]
                self.assertGreaterEqual(speed, 0.1)
                self.assertLessEqual(speed, 3)
                if genre == "pilot":
                    self.assertEqual(speed, 1.0)
                else:
                    self.assertIn(genre, GENRE_BPM)

    @unittest.skipUnless(LIVE_SCORES.is_dir(), "χρειάζεται ἡ βιβλιοθήκη παρτιτούρων")
    def test_speeds_match_the_live_scores(self):
        for score in self.scores:
            filename = score.get("byzx_filename") or f"{score['id']}.byzx"
            path = LIVE_SCORES / filename
            with self.subTest(score=score["id"]):
                document = json.loads(path.read_text(encoding="utf-8"))
                bpm = default_bpm(score["id"], score["title"], score.get("incipit", ""))
                expected = 1.0 if bpm is None else playback_speed(bpm, start_bpm(iter_elements(document)))
                self.assertAlmostEqual(score["playback_speed"], expected, places=6)


if __name__ == "__main__":
    unittest.main()
