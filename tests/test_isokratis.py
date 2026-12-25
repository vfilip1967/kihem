import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.isokratis import (
    ISON_GAINS,
    ISON_GENUS_VALUES,
    ISON_MARK_NUMBERS,
    ISON_NOTES,
    ISON_NUMBERS,
    ISON_OCTAVE_UP,
    MODE_DEFAULT_ISON,
    IsokratisLibrary,
    default_ison_for,
    mode_key_from_tone_label,
)


class IsokratisLibraryTests(unittest.TestCase):
    def setUp(self):
        self.temporary = TemporaryDirectory()
        self.root = Path(self.temporary.name)
        (self.root / "isokratis").mkdir()
        (self.root / "prosomia").mkdir()
        (self.root / "isokratis" / "60.mp3").write_bytes(b"ison")
        (self.root / "isokratis" / "chant.mp3").write_bytes(b"not a numbered ison")
        (self.root / "prosomia" / "6-αγγελικαί δυνάμεις .mp3").write_bytes(b"mode six")
        (self.root / "prosomia" / "ηχος_πλ.β_θεος_κυριος.m4a").write_bytes(b"mode six m4a")
        (self.root / "prosomia" / "6-αναβαθμοί πλ β.mp3").write_bytes(b"mode six anavathmoi")
        (self.root / "prosomia" / "6-ai-aggelikai.mp3").write_bytes(b"mode six prosomion")
        (self.root / "prosomia" / "1-1.mp3").write_bytes(b"hidden setup recording")
        (self.root / "prosomia" / "2-stauros.mp3").write_bytes(b"unlisted duplicate recording")
        (self.root / "prosomia" / "liturgy.mp3").write_bytes(b"other")
        (self.root / "prosomia" / "book.pdf").write_bytes(b"excluded")
        self.library = IsokratisLibrary(self.root)

    def tearDown(self):
        self.temporary.cleanup()

    def test_indexes_only_direct_mp3_media(self):
        self.assertEqual(self.library.ison_numbers, frozenset({60}))
        self.assertEqual(
            [(mode, len(tracks)) for mode, tracks in self.library.prosomia_by_mode()],
            [("6", 4)],
        )
        tone_six = dict(self.library.prosomia_by_mode())["6"]
        self.assertEqual(
            [track.filename for track in tone_six],
            [
                "6-αναβαθμοί πλ β.mp3",
                "ηχος_πλ.β_θεος_κυριος.m4a",
                "6-αγγελικαί δυνάμεις .mp3",
                "6-ai-aggelikai.mp3",
            ],
        )
        self.assertIn(
            ("Αι αγγελικαί προπορεύεσθε δυνάμεις", "6-ai-aggelikai.mp3"),
            [(track.label, track.filename) for track in tone_six],
        )
        self.assertIsNone(self.library.prosomia_path("1-1.mp3"))
        self.assertIsNone(self.library.prosomia_path("2-stauros.mp3"))
        self.assertIsNone(self.library.prosomia_path("liturgy.mp3"))

    def test_catalog_membership_prevents_arbitrary_paths(self):
        self.assertEqual(self.library.ison_path(60), self.root / "isokratis" / "60.mp3")
        self.assertIsNone(self.library.ison_path(61))
        self.assertEqual(
            self.library.prosomia_path("6-αγγελικαί δυνάμεις .mp3"),
            self.root / "prosomia" / "6-αγγελικαί δυνάμεις .mp3",
        )
        self.assertEqual(
            self.library.prosomia_path("ηχος_πλ.β_θεος_κυριος.m4a"),
            self.root / "prosomia" / "ηχος_πλ.β_θεος_κυριος.m4a",
        )
        self.assertIsNone(self.library.prosomia_path("book.pdf"))
        self.assertIsNone(self.library.prosomia_path("../isokratis/60.mp3"))


class ModeDefaultIsonTests(unittest.TestCase):
    def test_default_ison_table_covers_all_eight_modes(self):
        self.assertEqual(
            MODE_DEFAULT_ISON,
            {
                "1": "Ison.Pa",
                "2": "Ison.Thi",
                "3": "Ison.Ga",
                "4": "Ison.Vou",
                "5": "Ison.Pa",
                "6": "Ison.Pa",
                "7": "Ison.Zo",
                "8": "Ison.Ni",
            },
        )

    def test_tone_labels_are_parsed_including_plagal_and_barys(self):
        cases = {
            "Ἦχος α΄": "1",
            "Ἦχος β΄": "2",
            "Ἦχος γ΄": "3",
            "Ἦχος δ΄": "4",
            "Ἦχος πλ. α΄": "5",
            "Ἦχος πλ.β΄": "6",
            "Ἦχος βαρύς": "7",
            "Ἦχος πλ. δ΄": "8",
            "Ἦχος δ΄ · Vou · διατονικός": "4",
            "Ἦχος πλ.δ΄ · Ni · Diatonic": "8",
            "Ἦχος πλ. α΄ · Πα · διατονικός": "5",
            "Ἦχος βαρύς · Γα · διατονικός": "7",
            "Ἦχος β΄ · Δι · μαλακό χρωματικό": "2",
            "Ἦχος πλ. δ΄ (ἐκ τοῦ Γα) · Γα · διατονικός": "8",
            "Βαρύς · Γα · διατονικός": "7",
        }
        for label, expected in cases.items():
            with self.subTest(label=label):
                self.assertEqual(mode_key_from_tone_label(label), expected)
        self.assertIsNone(mode_key_from_tone_label("Δεν δηλώνεται μαρτυρία/ήχος στην απομονωμένη φόρμουλα"))
        self.assertIsNone(mode_key_from_tone_label(""))
        self.assertIsNone(mode_key_from_tone_label(None))


class DefaultIsonForTests(unittest.TestCase):
    def test_modes_two_and_six_follow_the_genus(self):
        cases = {
            ("2", "hard-chromatic"): "Ison.Pa",
            ("2", "soft-chromatic"): "Ison.Thi",
            ("2", "unknown"): "Ison.Thi",
            ("2", None): "Ison.Thi",
            ("6", "hard-chromatic"): "Ison.Pa",
            ("6", "soft-chromatic"): "Ison.Thi",
            ("6", "unknown"): "Ison.Pa",
            ("6", None): "Ison.Pa",
        }
        for (mode, genus), expected in cases.items():
            with self.subTest(mode=mode, genus=genus):
                self.assertEqual(default_ison_for(mode, genus, "Ἦχος β΄", None), expected)

    def test_barys_follows_the_genus(self):
        cases = {
            "enharmonic": "Ison.Ga",
            "diatonic": "Ison.Zo",
            "unknown": "Ison.Zo",
            None: "Ison.Zo",
        }
        for genus, expected in cases.items():
            with self.subTest(genus=genus):
                self.assertEqual(default_ison_for("7", genus, "Ἦχος βαρύς", "Ga"), expected)

    def test_barys_reads_a_genus_missing_from_the_table(self):
        # The nine real-marked βαρύς scores are absent from ison_genus.json,
        # but their tone labels carry «διατονικός».
        self.assertEqual(
            default_ison_for("7", None, "Ἦχος βαρύς · Ζω · διατονικός", None),
            "Ison.Zo",
        )
        self.assertEqual(
            default_ison_for("7", "", "Βαρύς · Γα · εναρμόνιος", None),
            "Ison.Ga",
        )
        self.assertEqual(default_ison_for("7", None, "Ἦχος βαρύς", None), "Ison.Zo")

    def test_plagal_fourth_is_ni_except_when_it_is_ek_tou_ga(self):
        self.assertEqual(default_ison_for("8", "diatonic", "Ἦχος πλ. δ΄ · Ni", "Ni"), "Ison.Ni")
        self.assertEqual(default_ison_for("8", None, "Ἦχος πλ. δ΄", None), "Ison.Ni")
        self.assertEqual(default_ison_for("8", "diatonic", "Ἦχος πλ. δ΄ · Ga", "Ga"), "Ison.Ga")
        self.assertEqual(default_ison_for("8", "diatonic", "Ἦχος πλ. δ΄ · Γα", "Γα"), "Ison.Ga")
        labels = (
            "Ἦχος πλ. δ΄ (ἐκ τοῦ Γα) · Γα · διατονικός",
            "Ηχος πλ.δ΄ εκ του Γα",
            "Ἦχος πλ. δ΄ ἐκ τοῦ ga · Ga · Diatonic",
            "Ἦχος πλ. δ΄ εκ του  Γα",
        )
        for label in labels:
            with self.subTest(label=label):
                self.assertEqual(default_ison_for("8", "diatonic", label, "Ni"), "Ison.Ga")

    def test_mode_four_follows_its_opening_note(self):
        cases = {
            ("Ἦχος δ΄", None): "Ison.Vou",
            ("Ἦχος δ΄ · Vou · Diatonic", "Vou"): "Ison.Vou",
            ("Ἦχος δ΄ · Βου · διατονικός", None): "Ison.Vou",
            ("Ἦχος δ΄ · Δι · μαλακό χρωματικό", None): "Ison.Thi",
            ("Ἦχος δ΄ · Δι · διατονικός", "Thi"): "Ison.Thi",
            ("Ἦχος δ΄ · Πα · διατονικός", None): "Ison.Pa",
            ("Ἦχος δ΄", "Pa"): "Ison.Pa",
        }
        for (label, start), expected in cases.items():
            with self.subTest(label=label, start=start):
                self.assertEqual(default_ison_for("4", "diatonic", label, start), expected)

    def test_modes_one_three_five_and_unknown_are_unchanged(self):
        for mode, expected in {"1": "Ison.Pa", "3": "Ison.Ga", "5": "Ison.Pa"}.items():
            with self.subTest(mode=mode):
                self.assertEqual(default_ison_for(mode, "diatonic", "Ἦχος", "Pa"), expected)
        self.assertIsNone(default_ison_for(None, "diatonic", "Δεν δηλώνεται ήχος", "Pa"))
        self.assertIsNone(default_ison_for("9", "diatonic", "Ἦχος", "Pa"))


class IsonGenusDataTests(unittest.TestCase):
    def test_the_real_genus_table_matches_the_catalogue(self):
        data = Path(__file__).resolve().parents[1] / "src" / "data"
        genus = json.loads((data / "ison_genus.json").read_text(encoding="utf-8"))
        catalogue = json.loads((data / "digital_scores.json").read_text(encoding="utf-8"))
        catalogue_ids = {score["id"] for score in catalogue["scores"]}

        self.assertEqual(sorted(set(genus) - catalogue_ids), [])
        for score_id, entry in genus.items():
            with self.subTest(score_id=score_id):
                self.assertIn(entry.get("genus"), ISON_GENUS_VALUES)
                self.assertIsInstance(entry.get("start"), str)

    def test_the_two_questioned_scores_start_and_end_on_di(self):
        # «Δόξα σοι τῷ δείξαντι» πλ. β΄ (Πέτρος Λαμπαδάριος) and «Εἴη τὸ ὄνομα
        # Κυρίου» δ΄ both begin on Δι and close on Δι, so the automatic ison is
        # the fixed Δι (Neanes «Thi») for the whole piece.
        data = Path(__file__).resolve().parents[1] / "src" / "data"
        genus = json.loads((data / "ison_genus.json").read_text(encoding="utf-8"))
        self.assertEqual(
            genus["papline-dox-6-lambadarios-private-draft"],
            {"genus": "soft-chromatic", "start": "Thi"},
        )
        self.assertEqual(
            genus["papline-lit-eie-to-onoma-private-draft"],
            {"genus": "diatonic", "start": "Thi"},
        )


class IsonMarkMappingTests(unittest.TestCase):
    def test_mark_numbers_use_the_ison_bases_at_register_and_semitone_zero(self):
        bases = {note["label"]: note["base"] for note in ISON_NOTES}
        self.assertEqual(
            ISON_MARK_NUMBERS,
            {
                "Ison.Pa": bases["Πα"],
                "Ison.Ni": bases["Νη"],
                "Ison.Zo": bases["Ζω"],
                "Ison.Vou": bases["Βου"],
                "Ison.Ga": bases["Γα"],
                "Ison.Thi": bases["Δι"],
                "Ison.Ke": bases["Και"],
                "Ison.KeLow": bases["Κε"],
                "Ison.ThiLow": bases["Δη"],
            },
        )

    def test_mark_labels_show_the_sounding_note_not_the_neanes_name(self):
        # Neanes calls the Δι drone «Ison.Thi»; the status line must read Δι.
        self.assertEqual(ISON_NUMBERS[ISON_MARK_NUMBERS["Ison.Thi"]], "Δι")
        self.assertEqual(ISON_NUMBERS[ISON_MARK_NUMBERS["Ison.ThiLow"]], "Δη")
        self.assertEqual(ISON_NUMBERS[ISON_MARK_NUMBERS["Ison.Ke"]], "Και")
        self.assertEqual(ISON_NUMBERS[ISON_MARK_NUMBERS["Ison.Pa"]], "Πα")

    def test_every_mark_number_exists_in_the_installed_media_library(self):
        byz = Path(__file__).resolve().parents[1] / "byz"
        if not (byz / "isokratis").is_dir():
            self.skipTest("ison media library is not installed")
        library = IsokratisLibrary(byz)
        missing = {
            name: number
            for name, number in ISON_MARK_NUMBERS.items()
            if number not in library.ison_numbers
        }
        self.assertEqual(missing, {})


class IsonPlaybackLevelTests(unittest.TestCase):
    def test_gains_cover_every_marked_drone(self):
        self.assertTrue(set(ISON_MARK_NUMBERS.values()) <= ISON_GAINS.keys())
        for number, gain in ISON_GAINS.items():
            with self.subTest(number=number):
                self.assertGreater(gain, 0.5)
                self.assertLessEqual(gain, 1.2)

    def test_loud_drones_attenuated_and_quiet_drone_boosted(self):
        # Measured steady-state RMS: Πα and Δη loudest, Νη quietest.
        self.assertLess(ISON_GAINS[102], 1)
        self.assertLess(ISON_GAINS[60], 1)
        self.assertGreater(ISON_GAINS[90], 1)

    def test_only_the_duplicated_high_ke_file_is_pitched_up(self):
        # 144.mp3 decodes to the same PCM as 72.mp3; only it needs the octave.
        self.assertEqual(ISON_OCTAVE_UP, frozenset({ISON_MARK_NUMBERS["Ison.Ke"]}))
        self.assertNotIn(ISON_MARK_NUMBERS["Ison.KeLow"], ISON_OCTAVE_UP)
