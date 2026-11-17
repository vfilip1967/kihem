import unittest

from src.music_labels import short_music_label


REAL_TITLES = (
    "Κοινωνικόν «Ἀγαλλιᾶσθε δίκαιοι», ἦχος α΄ · Ἀνδρέου Τσικνοπούλου (ψηφιακή)",
    "Χερουβικόν, ἦχος πλ. α΄ · Πέτρου Λαμπαδαρίου (ψηφιακή)",
    "Ὁ Μονογενής, ἦχος β΄ · Πέτρου Λαμπαδαρίου (ψηφιακή)",
    "Ἀπολυτίκιον Γενεθλίου Θεοτόκου · ἦχος δ΄ · Μηναία",
    "Κοντάκιον Σταυροῦ «Ὁ ὑψωθείς», ἦχος δ΄ · Κωνσταντίνου Πρίγγου (ψηφιακή)",
    "Ἄξιόν ἐστιν, ἦχος βαρύς · Βασιλείου Νικολαΐδου (ψηφιακή)",
    "Εἰσοδικόν · Μουσικὴ Πανδέκτη",
    "Κοινωνικὸν · Αἰνεῖτε τὸν Κύριον · ἦχος α΄ · Μελωδός",
    "Χερουβικὸν · σύντομον · ἦχος πλ. δ΄ · Μελωδός",
    "Ἀναστάσιμον Ἀπολυτίκιον, πλ. β΄",
    "Μεγάλη Δοξολογία, πλ. β΄ · Μανουὴλ Πρωτοψάλτου",
    "Καθίσματα Κυριακῆς · ἦχος α΄",
    "Ἀναστάσιμος Κανών · ᾨδὴ γ΄ · ἦχος α΄",
    "Ἡ Τιμιωτέρα, δ΄ ἦχος",
    "Ἀναβαθμοί · α΄ Ἀντίφωνον δ΄ ἤχου",
    "Ἄξιον καὶ δίκαιον · ἦχος α΄ · Μελωδός",
    "Τρισάγιος ὕμνος · ἀργός (κλασικά) · ἦχος β΄ · Γεωργίου Πρωγάκη · πρόχειρη αυτόματη μεταγραφή",
)


class ShortMusicLabelTests(unittest.TestCase):
    def test_owner_examples(self):
        self.assertEqual(
            short_music_label(
                "Κοινωνικόν «Ἀγαλλιᾶσθε δίκαιοι», ἦχος α΄ · Ἀνδρέου Τσικνοπούλου (ψηφιακή)"
            ),
            "Κοιν. α΄ ψηφ.",
        )
        self.assertEqual(
            short_music_label("Χερουβικόν … ἦχος πλ. α΄ … (ψηφιακή)"),
            "Χερ. πλ.α΄ ψηφ.",
        )

    def test_genre_abbreviations(self):
        cases = {
            "Χερουβικὸν · σύντομον · ἦχος α΄ · Μελωδός": "Χερ. σύντ. α΄",
            "Κοινωνικόν · ἦχος β΄": "Κοιν. β΄",
            "Τρισάγιος ὕμνος · ἦχος β΄": "Τρισ. β΄",
            "Ὁ Μονογενής, ἦχος β΄": "Μονογ. β΄",
            "Ἀπολυτίκιον · ἦχος δ΄": "Απολ. δ΄",
            "Κοντάκιον · ἦχος γ΄": "Κοντ. γ΄",
            "Δύναμις · ἦχος α΄": "Δύν. α΄",
            "Ἀλληλούϊα · ἦχος πλ. α΄": "Ἀλλ. πλ.α΄",
            "Ἄξιόν ἐστιν · ἦχος βαρύς": "Ἄξ. βαρ.",
            "Εἰσοδικόν · ἦχος δ΄": "Εἰσ. δ΄",
            "Προκείμενον · ἦχος πλ. δ΄": "Προκ. πλ.δ΄",
            "Ἀντίφωνον · ἦχος β΄": "Ἀντ. β΄",
        }
        for title, expected in cases.items():
            with self.subTest(title=title):
                self.assertEqual(short_music_label(title), expected)

    def test_variant_markers_disambiguate_settings(self):
        cases = {
            "Τρισάγιος ὕμνος · ἀργός (κλασικά), ἦχος β΄ (ψηφιακή)": "Τρισ. αργ. β΄ ψηφ.",
            "Τρισάγιος ὕμνος · σύντομος, ἦχος β΄ · Γεωργίου Πρωγάκη (ψηφιακή)": "Τρισ. σύντ. β΄ ψηφ.",
            "Χερουβικὸν · σύντομον · ἦχος πλ. δ΄ · Μελωδός": "Χερ. σύντ. πλ.δ΄",
        }
        for title, expected in cases.items():
            with self.subTest(title=title):
                self.assertEqual(short_music_label(title), expected)
                self.assertLessEqual(len(expected), 24)

    def test_unknown_genre_uses_two_significant_words(self):
        cases = {
            "Κύριε ἐλέησον · σύντομα": "Κύρι. ἐλέη.",
            "Ταῖς πρεσβείαις": "Ταῖς. πρεσ.",
            "Σῶσον ἡμᾶς": "Σῶσο. ἡμᾶς.",
        }
        for title, expected in cases.items():
            with self.subTest(title=title):
                self.assertEqual(short_music_label(title), expected)
                self.assertLessEqual(len(expected), 24)

    def test_tone_short_forms(self):
        cases = {
            "Χερουβικόν · ἦχος α΄": "Χερ. α΄",
            "Χερουβικόν · ἦχος β΄": "Χερ. β΄",
            "Χερουβικόν · ἦχος γ΄": "Χερ. γ΄",
            "Χερουβικόν · ἦχος δ΄": "Χερ. δ΄",
            "Χερουβικόν · ἦχος πλ. α΄": "Χερ. πλ.α΄",
            "Χερουβικόν · ἦχος πλ. β΄": "Χερ. πλ.β΄",
            "Χερουβικόν · ἦχος βαρύς": "Χερ. βαρ.",
            "Χερουβικόν · ἦχος πλ. δ΄": "Χερ. πλ.δ΄",
            "Μεγάλη Δοξολογία, πλ. β΄": "Μεγά. Δοξο. πλ.β΄",
            "Ἡ Τιμιωτέρα, δ΄ ἦχος": "Τιμι. δ΄",
        }
        for title, expected in cases.items():
            with self.subTest(title=title):
                self.assertEqual(short_music_label(title), expected)

    def test_plagal_fourth_origin_keeps_both_timiotera_sources_apart(self):
        # Both Papagiannis plagal-fourth Timiotera settings are attached on the
        # same Orthros; the origin («Γα» / «Νη») must survive the short label.
        ga = (
            "Ὠδὴ θ΄ · Μεγαλύνει ἡ ψυχή μου · Ἡ Τιμιωτέρα · ἦχος πλ. δ΄ (ἐκ τοῦ Γα) "
            "· Κωνσταντίνου Παπαγιάννη (ψηφιακή) · πρόχειρη αυτόματη μεταγραφή"
        )
        ni = ga.replace("(ἐκ τοῦ Γα)", "(ἐκ τοῦ Νη)")
        self.assertEqual(short_music_label(ga), "Ὠδὴ. Μεγα. πλ.δ΄ Γα ψηφ.")
        self.assertEqual(short_music_label(ni), "Ὠδὴ. Μεγα. πλ.δ΄ Νη ψηφ.")
        self.assertNotEqual(short_music_label(ga), short_music_label(ni))
        for title in (ga, ni):
            with self.subTest(title=title):
                self.assertLessEqual(len(short_music_label(title)), 24)

    def test_origin_label_on_a_non_digital_title(self):
        # No «ψηφ.» marker here; the origin is kept and the tone is never cut.
        title = (
            "Ὠδὴ θ΄ · Μεγαλύνει ἡ ψυχή μου · Ἡ Τιμιωτέρα · ἦχος πλ. δ΄ (ἐκ τοῦ Γα) "
            "· Κωνσταντίνου Παπαγιάννη · πρόχειρη"
        )
        self.assertEqual(short_music_label(title), "Ὠδὴ. Μεγα. πλ.δ΄ Γα")

    def test_digital_marker_only_for_digital_titles(self):
        self.assertEqual(short_music_label("Ἄξιόν ἐστιν · ἦχος βαρύς (ψηφιακή)"), "Ἄξ. βαρ. ψηφ.")
        self.assertEqual(short_music_label("Ἄξιόν ἐστιν · ἦχος βαρύς (Ψηφιακή)"), "Ἄξ. βαρ. ψηφ.")
        self.assertEqual(short_music_label("Ἄξιόν ἐστιν · ἦχος βαρύς"), "Ἄξ. βαρ.")

    def test_real_titles(self):
        expected = {
            "Κοινωνικόν «Ἀγαλλιᾶσθε δίκαιοι», ἦχος α΄ · Ἀνδρέου Τσικνοπούλου (ψηφιακή)": "Κοιν. α΄ ψηφ.",
            "Χερουβικόν, ἦχος πλ. α΄ · Πέτρου Λαμπαδαρίου (ψηφιακή)": "Χερ. πλ.α΄ ψηφ.",
            "Ὁ Μονογενής, ἦχος β΄ · Πέτρου Λαμπαδαρίου (ψηφιακή)": "Μονογ. β΄ ψηφ.",
            "Ἀπολυτίκιον Γενεθλίου Θεοτόκου · ἦχος δ΄ · Μηναία": "Απολ. δ΄",
            "Κοντάκιον Σταυροῦ «Ὁ ὑψωθείς», ἦχος δ΄ · Κωνσταντίνου Πρίγγου (ψηφιακή)": "Κοντ. δ΄ ψηφ.",
            "Ἄξιόν ἐστιν, ἦχος βαρύς · Βασιλείου Νικολαΐδου (ψηφιακή)": "Ἄξ. βαρ. ψηφ.",
            "Εἰσοδικόν · Μουσικὴ Πανδέκτη": "Εἰσ.",
            "Κοινωνικὸν · Αἰνεῖτε τὸν Κύριον · ἦχος α΄ · Μελωδός": "Κοιν. α΄",
            "Χερουβικὸν · σύντομον · ἦχος πλ. δ΄ · Μελωδός": "Χερ. σύντ. πλ.δ΄",
            "Ἀναστάσιμον Ἀπολυτίκιον, πλ. β΄": "Απολ. πλ.β΄",
            "Μεγάλη Δοξολογία, πλ. β΄ · Μανουὴλ Πρωτοψάλτου": "Μεγά. Δοξο. πλ.β΄",
            "Καθίσματα Κυριακῆς · ἦχος α΄": "Καθί. Κυρι. α΄",
            "Ἀναστάσιμος Κανών · ᾨδὴ γ΄ · ἦχος α΄": "Ἀνασ. Κανώ. α΄",
            "Ἡ Τιμιωτέρα, δ΄ ἦχος": "Τιμι. δ΄",
            "Ἀναβαθμοί · α΄ Ἀντίφωνον δ΄ ἤχου": "Ἀντ. δ΄",
            "Ἄξιον καὶ δίκαιον · ἦχος α΄ · Μελωδός": "Ἄξ. α΄",
            "Τρισάγιος ὕμνος · ἀργός (κλασικά) · ἦχος β΄ · Γεωργίου Πρωγάκη · πρόχειρη αυτόματη μεταγραφή": "Τρισ. αργ. β΄",
        }
        for title, label in expected.items():
            with self.subTest(title=title):
                self.assertEqual(short_music_label(title), label)

    def test_every_label_is_short_and_non_empty(self):
        for title in REAL_TITLES:
            with self.subTest(title=title):
                label = short_music_label(title)
                self.assertTrue(label)
                self.assertLessEqual(len(label), 24)

    def test_fallback_caps_label_length(self):
        label = short_music_label("123456789012345678901234567890")
        self.assertEqual(label, "1234567890123456789012…")
        self.assertLessEqual(len(label), 24)

    def test_empty_title_still_has_a_label(self):
        self.assertEqual(short_music_label("   "), "Μουσικό")


if __name__ == "__main__":
    unittest.main()
