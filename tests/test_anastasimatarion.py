import json
import re
import unittest
from datetime import date
from pathlib import Path

from src.anastasimatarion import (
    BOOK_ID,
    IRMOLOGION_BOOK_ID,
    KYPSELI_BOOK_ID,
    MusicBookmark,
    PANDEKTI_LITOURGIA_BOOK_ID,
    PANDEKTI_BOOK_ID,
    catalog_books,
    catalog_pieces,
    enrich_service_html,
    get_piece,
)


class AnastasimatarionTests(unittest.TestCase):
    def test_pilot_catalog_uses_verified_pages(self):
        pieces = {piece.piece_id: piece for piece in catalog_pieces()}
        self.assertEqual(len(pieces), 134)
        self.assertEqual(
            [region.printed_page for region in pieces["eothinon-4"].regions],
            [198, 199, 200],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["tone6-great-doxology"].regions],
            [305, 306, 307, 308, 309, 310],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["tone1-ainoi"].regions],
            [39, 40, 41, 42, 43],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["tone2-ainoi"].regions],
            [86, 87, 88, 89, 90, 91],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["tone3-ainoi"].regions],
            [138, 139, 140, 141, 142, 143, 144, 145],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["tone4-ainoi"].regions],
            [193, 194, 195, 196, 197, 198],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["tone5-ainoi"].regions],
            [244, 245, 246, 247, 248, 249, 250, 251],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["tone6-ainoi"].regions],
            [298, 299, 300, 301, 302, 303, 304],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["tone7-ainoi"].regions],
            [360, 361, 362, 363, 364, 365],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["eothinon-7"].regions],
            [365, 366],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["tone1-great-doxology"].regions],
            [45, 46, 47, 48],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["tone2-great-doxology"].regions],
            [93, 94, 95, 96, 97],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["plagal4-timiotera"].regions],
            [418, 419],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["tone4-timiotera"].regions],
            [191, 192],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["tone4-anavathmoi-first-antiphon"].regions],
            [176, 177],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["resurrectional-evlogitaria"].regions],
            [17, 18, 19, 20],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["psalm-50-tone2"].regions],
            [490, 491, 492, 493, 494],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["cross-katavasies"].regions],
            [225, 226, 227, 227, 228, 228, 229, 230, 231, 232, 233, 234, 235],
        )
        self.assertEqual(get_piece(BOOK_ID, "tone6-apolytikion").incipit, "Ἀγγελικαὶ Δυνάμεις")
        self.assertEqual(get_piece(PANDEKTI_BOOK_ID, "psalm-50-tone2").book_id, PANDEKTI_BOOK_ID)
        self.assertEqual(get_piece(IRMOLOGION_BOOK_ID, "cross-katavasies").book_id, IRMOLOGION_BOOK_ID)
        self.assertEqual(len(catalog_books()), 16)
        self.assertEqual(
            get_piece(PANDEKTI_LITOURGIA_BOOK_ID, "litourgia-eisodikon-pandekti").book_id,
            PANDEKTI_LITOURGIA_BOOK_ID,
        )
        self.assertEqual(
            [region.printed_page for region in pieces["litourgia-eisodikon-pandekti"].regions],
            [41],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["litourgia-patera-pandekti"].regions],
            [255],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["litourgia-agapiso-pandekti"].regions],
            [251, 252],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["litourgia-trisagion-argon-pandekti"].regions],
            [43, 44, 45],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["litourgia-tone-1-amin-se-ymnoumen"].regions],
            [11, 12],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["litourgia-tone-1-axion-estin"].regions],
            [12, 13, 14],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["litourgia-tone-6-eis-mnimosynon"].regions],
            [72, 73, 74, 75],
        )
        self.assertEqual(
            [region.printed_page for region in pieces["kypseli-09-doxastikon"].regions],
            [57, 58],
        )
        self.assertEqual(
            get_piece(KYPSELI_BOOK_ID, "kypseli-08-apolytikion").book_id,
            KYPSELI_BOOK_ID,
        )

    def test_matching_is_driven_by_content_not_weekday_or_date(self):
        source = (
            "Ήχος εβδομάδος πλ β΄.<br>"
            "Ἀγγελικαὶ Δυνάμεις, ὁ ἀναστὰς ἐκ των νεκρῶν, Κύριε δόξα σοί.<br>"
        )
        result = enrich_service_html(date(2026, 9, 14), "orthros", source)
        self.assertEqual(result.attachment_count, 1)

    def test_music_is_inserted_after_matching_hymn_not_as_an_appendix(self):
        source = (
            "Ήχος εβδομάδος πλ β΄.<br><span>Ἀπολυτίκιον</span><br>"
            "Ἀγγελικαὶ Δυνάμεις, ὁ ἀναστὰς ἐκ των νεκρῶν, Κύριε δόξα σοί.<br>"
            '<span class="ep">Ἀπολυτίκιον τῶν Ἐγκαινίων.</span>'
        )
        result = enrich_service_html(date(2026, 9, 13), "orthros", source)
        self.assertEqual(result.attachment_count, 1)
        self.assertLess(result.html.index("Κύριε δόξα σοί"), result.html.index("music-attachment"))
        self.assertLess(result.html.index("music-attachment"), result.html.index("τῶν Ἐγκαινίων"))
        self.assertIn("music/ioannis-protopsaltis-1905/tone6-apolytikion/1.png", result.html)
        self.assertIn('id="music-tone6-apolytikion-1"', result.html)
        self.assertIn('href="#music-tone6-apolytikion-1"', result.html)
        self.assertIn("Σελιδοδείκτης · Ἀναστάσιμον Ἀπολυτίκιον", result.html)

    def test_repeated_liturgy_apolytikion_gets_an_attachment_each_time(self):
        line = "Ἀγγελικαὶ Δυνάμεις, ὁ ἀναστὰς ἐκ των νεκρῶν, Κύριε δόξα σοί.<br>"
        result = enrich_service_html(date(2026, 9, 13), "litourgia", line * 3)
        self.assertEqual(result.attachment_count, 3)
        self.assertEqual(result.html.count('class="music-attachment"'), 3)

    def test_bookmarks_keep_unique_ids_when_services_are_combined(self):
        source = "Ἀγγελικαὶ Δυνάμεις, ὁ ἀναστὰς ἐκ των νεκρῶν, Κύριε δόξα σοί.<br>"
        result = enrich_service_html(
            date(2026, 9, 13), "litourgia", source, instance_offset=11
        )

        self.assertEqual(result.bookmarks[0].anchor_id, "music-tone6-apolytikion-12")
        self.assertIn('id="music-tone6-apolytikion-12"', result.html)

    def test_bookmarks_follow_excerpt_order_in_the_finished_litourgia(self):
        # The matching rules are intentionally not the display order.  The
        # menu must follow the inserted excerpts in the returned document.
        source = (
            "ψάλλονται σε ήχο πλ β΄.<br>"
            "Οἱ τὰ Χερουβεὶμ μυστικῶς εἰκονίζοντες.<br>"
            "Κύριε, ἐλέησον.<br>"
            "Μονογενὴς Υἱὸς καὶ Λόγος.<br>"
            "Χριστιανὰ τὰ τέλη τῆς ζωῆς ἡμῶν.<br>"
            "Παράσχου Κύριε.<br>"
            "Ποτήριον σωτηρίου λήψομαι, καὶ τὸ ὄνομα Κυρίου ἐπικαλέσομαι.<br>"
        )
        result = enrich_service_html(date(2026, 9, 8), "litourgia", source)

        self.assertEqual(
            [bookmark.title for bookmark in result.bookmarks],
            [
                "Χερουβικὸν · σύντομον · ἦχος πλ. β΄ · Μελωδός",
                "Κύριε ἐλέησον · σύντομα · Μουσικὴ Πανδέκτη",
                "Ὁ Μονογενὴς Υἱὸς καὶ Λόγος · Μουσικὴ Πανδέκτη",
                "Κύριε ἐλέησον καὶ Παράσχου Κύριε · ἦχος πλ. β΄ · Μελωδός",
            ],
        )

    def test_great_doxology_requires_the_matching_tone_context(self):
        doxology_end = "γιος ὁ Θεός, Ἅγιος Ἰσχυρός, Ἅγιος Ἀθάνατος, ἐλέησον ἡμᾶς.<br>"
        without_tone = enrich_service_html(date(2026, 9, 8), "orthros", doxology_end)
        with_tone = enrich_service_html(
            date(2026, 9, 8),
            "orthros",
            "Ήχος εβδομάδος πλ β΄.<br>"
            "Σύμφωνα με το άγραφο τυπικό, η δοξολογία σήμερα ψάλλεται στον ήχο του δοξαστικού.<br>"
            "<span>Ἦχος πλ β΄</span><br>"
            "ἐν τῷ φωτί σου ὀψόμεθα φῶς.<br>" + doxology_end,
        )
        self.assertEqual(without_tone.attachment_count, 0)
        self.assertEqual(with_tone.attachment_count, 1)

    def test_great_doxology_does_not_attach_to_the_opening_trisagion(self):
        trisagion = "γιος ὁ Θεός, Ἅγιος Ἰσχυρός, Ἅγιος Ἀθάνατος, ἐλέησον ἡμᾶς.<br>"
        late_marker = "ἐν τῷ φωτί σου ὀψόμεθα φῶς.<br>"
        result = enrich_service_html(
            date(2026, 9, 8),
            "orthros",
            "Ήχος εβδομάδος πλ β΄.<br>"
            "Σύμφωνα με το άγραφο τυπικό, η δοξολογία σήμερα ψάλλεται στον ήχο του δοξαστικού.<br>"
            "<span>Ἦχος πλ β΄</span><br>"
            + trisagion + "Μεσότητα του Όρθρου<br>" + late_marker + trisagion,
        )

        self.assertEqual(result.attachment_count, 1)
        self.assertLess(result.html.index(late_marker[:-4]), result.html.index('data-music-piece="tone6-great-doxology"'))

    def test_local_plagal_second_doxology_overrides_a_different_weekly_tone(self):
        source = (
            "Ήχος εβδομάδος α΄.<br>"
            "Σύμφωνα με το άγραφο τυπικό, η δοξολογία σήμερα ψάλλεται στον ήχο του δοξαστικού.<br>"
            "Ἦχος πλ β΄<br>ΜΕΓΑΛΗ ΔΟΞΟΛΟΓΙΑ<br>"
            "Ὅτι παρὰ σοὶ πηγὴ ζωῆς, ἐν τῷ φωτί σου ὀψόμεθα φῶς.<br>"
            "Παράτεινον τὸ ἔλεός σου τοῖς γινώσκουσί σε.<br>"
            "Ἅγιος ὁ Θεός, Ἅγιος Ἰσχυρός, Ἅγιος Ἀθάνατος, ἐλέησον ἡμᾶς.<br>"
            "Ἀπολυτίκιον."
        )
        result = enrich_service_html(date(2026, 9, 28), "orthros", source)

        self.assertEqual(result.attachment_count, 1)
        self.assertIn('data-music-piece="tone6-great-doxology"', result.html)
        self.assertLess(
            result.html.index("Ἅγιος ὁ Θεός"),
            result.html.index('data-music-piece="tone6-great-doxology"'),
        )
        self.assertLess(
            result.html.index('data-music-piece="tone6-great-doxology"'),
            result.html.index("Ἀπολυτίκιον"),
        )

    def test_plagal_fourth_great_doxology_is_attached_from_its_local_melodos_tone(self):
        source = (
            '<span class="melodos-audio-context">Μουσικό απόσπασμα Μεγάλης Δοξολογίας · '
            'Ἦχος πλ. δ΄</span><select class="melodos-audio-picker"><option>Χορός</option></select><br>'
            '<span class="ep">ΜΕΓΑΛΗ ΔΟΞΟΛΟΓΙΑ</span><br>Δόξα σοι τῷ δείξαντι τὸ φῶς.<br>'
            'Ὅτι παρὰ σοὶ πηγὴ ζωῆς, ἐν τῷ φωτί σου ὀψόμεθα φῶς.<br>'
            '<span class="ar">Π</span>αράτεινον τὸ ἔλεός σου τοὶς γινώσκουσί σε.<br>'
            '<span class="ar">Ἅ</span>γιος ὁ Θεός.'
        )
        result = enrich_service_html(date(2026, 9, 26), "orthros", source)

        self.assertEqual(result.attachment_count, 1)
        self.assertIn('data-music-piece="plagal4-great-doxology"', result.html)
        self.assertLess(
            result.html.index("αράτεινον τὸ ἔλεός σου τοὶς γινώσκουσί σε."),
            result.html.index('data-music-piece="plagal4-great-doxology"'),
        )
        self.assertLess(
            result.html.index('data-music-piece="plagal4-great-doxology"'),
            result.html.index("γιος ὁ Θεός."),
        )
        self.assertEqual(
            result.bookmarks,
            (MusicBookmark("music-plagal4-great-doxology-1", "Μεγάλη Δοξολογία, πλ. δ΄ · Μανουὴλ Πρωτοψάλτου"),),
        )

    def test_first_tone_great_doxology_is_attached_from_melodos_local_selector(self):
        source = (
            '<span class="melodos-audio-context">Μουσικό απόσπασμα Μεγάλης Δοξολογίας · '
            'Ἦχος α΄</span><select class="melodos-audio-picker"><option>Χορός</option></select><br>'
            '<span class="ep">ΜΕΓΑΛΗ ΔΟΞΟΛΟΓΙΑ</span><br>Δόξα σοι τῷ δείξαντι τὸ φῶς.<br>'
            'Ὅτι παρὰ σοὶ πηγὴ ζωῆς, ἐν τῷ φωτί σου ὀψόμεθα φῶς.<br>'
            '<span class="ar">Π</span>αράτεινον τὸ ἔλεός σου τοὶς γινώσκουσί σε.<br>'
            '<span class="ar">Ἅ</span>γιος ὁ Θεός.<br>Σήμερον σωτηρία τῷ κόσμῳ γέγονεν.'
        )
        result = enrich_service_html(date(2026, 10, 4), "orthros", source)

        self.assertEqual(result.attachment_count, 1)
        self.assertIn('data-music-piece="tone1-great-doxology"', result.html)
        self.assertLess(
            result.html.index("αράτεινον τὸ ἔλεός σου τοὶς γινώσκουσί σε."),
            result.html.index('data-music-piece="tone1-great-doxology"'),
        )
        self.assertLess(
            result.html.index('data-music-piece="tone1-great-doxology"'),
            result.html.index("Σήμερον σωτηρία"),
        )
        self.assertEqual(
            result.bookmarks,
            (MusicBookmark("music-tone1-great-doxology-1", "Μεγάλη Δοξολογία, ἦχος α΄ · Μανουὴλ Πρωτοψάλτου"),),
        )

    def test_fourth_tone_sunday_doxology_uses_the_verified_digital_score(self):
        source = (
            '<span class="melodos-audio-context">Μουσικό απόσπασμα Μεγάλης Δοξολογίας · '
            'Ἦχος δ΄</span><select class="melodos-audio-picker"><option>Χορός</option></select><br>'
            '<span class="ep">ΜΕΓΑΛΗ ΔΟΞΟΛΟΓΙΑ</span><br>Δόξα σοι τῷ δείξαντι τὸ φῶς.<br>'
            '<span class="ar">Π</span>αράτεινον τὸ ἔλεός σου τοὶς γινώσκουσί σε.<br>'
            '<span class="ar">Ἅ</span>γιος ὁ Θεός.<br>Σήμερον σωτηρία τῷ κόσμῳ γέγονεν.'
        )
        score_id = "papline-dox-4-lambadarios-private-draft"
        # Never attached until the catalogue reports the score as verified.
        self.assertEqual(enrich_service_html(date(2026, 10, 25), "orthros", source).attachment_count, 0)
        verified = {score_id}
        result = enrich_service_html(date(2026, 10, 25), "orthros", source, verified_digital_scores=verified)

        self.assertEqual(result.attachment_count, 1)
        self.assertIn(f'src="digital-scores/{score_id}/"', result.html)
        self.assertLess(
            result.html.index("αράτεινον τὸ ἔλεός σου"), result.html.index(f'data-music-piece="{score_id}"')
        )
        self.assertLess(result.html.index(f'data-music-piece="{score_id}"'), result.html.index("Σήμερον σωτηρία"))
        self.assertEqual(len(result.bookmarks), 1)
        self.assertEqual(result.bookmarks[0].anchor_id, f"music-{score_id}-1")

    def test_fourth_tone_sunday_ainoi_use_the_verified_digital_score(self):
        source = (
            "Ήχος εβδομάδος δ΄.<br>Αἶνοι<br>Στιχηρὰ Ἀναστάσιμα Ἦχος δ΄<br>"
            "Πᾶσα πνοὴ αἰνεσάτω τὸν Κύριον. Αἰνεῖτε τὸν Κύριον ἐκ τῶν οὐρανῶν.<br>"
            "Ὁ σταυρὸν ὑπομεῖνας καὶ θάνατον.<br>Σωτὴρ ἡμῶν δόξα σοί.<br>"
            "ΔΟΞΑΣΤΙΚΟΝ ΕΩΘΙΝΟΝ Ι'"
        )
        score_id = "papline-ainoi-lambadarios-tone4-private-draft"
        self.assertNotIn(score_id, enrich_service_html(date(2026, 10, 25), "orthros", source).html)
        weekday = enrich_service_html(date(2026, 10, 26), "orthros", source, verified_digital_scores={score_id})
        self.assertNotIn(score_id, weekday.html)
        result = enrich_service_html(date(2026, 10, 25), "orthros", source, verified_digital_scores={score_id})

        self.assertIn(f'src="digital-scores/{score_id}/"', result.html)
        self.assertLess(result.html.index("Σωτὴρ ἡμῶν δόξα σοί."), result.html.index(f'data-music-piece="{score_id}"'))
        self.assertLess(result.html.index(f'data-music-piece="{score_id}"'), result.html.index("ΔΟΞΑΣΤΙΚΟΝ"))
        # the digital score replaces the scanned setting of the same hymn (owner, 2026-10-30)
        self.assertNotIn('data-music-piece="tone4-ainoi"', result.html)
        self.assertIn('data-music-piece="tone4-ainoi"', enrich_service_html(date(2026, 10, 25), "orthros", source).html)

    def test_trisagion_digital_settings_are_tone_2_on_any_day_and_replace_the_scan(self):
        line = "Ἅγιος ὁ Θεός, ἅγιος ἰσχυρός, ἅγιος ἀθάνατος, ἐλέησον ἡμᾶς.<br>"
        source = "Ήχος εβδομάδος πλ α΄.<br>" + line * 3 + "Δύναμις<br>"
        ids = {"papline-trisagion-progakis-tone2-private-draft", "papline-trisagion-klasika-tone2-private-draft"}
        for day in (date(2026, 11, 1), date(2026, 11, 2)):
            result = enrich_service_html(day, "litourgia", source, verified_digital_scores=ids)
            for score_id in ids:
                self.assertIn(f'data-music-piece="{score_id}"', result.html)
            self.assertNotIn('data-music-piece="litourgia-trisagion-argon-pandekti"', result.html)

    def test_tone1_liturgy_digital_scores_replace_the_scans_and_leave_tone2_unchanged(self):
        sanctus = (
            "Ἅγιος, ἅγιος, ἅγιος Κύριος Σαβαώθ· πλήρης ὁ οὐρανὸς καὶ ἡ γῆ "
            "τῆς δόξης σου, ὡσαννὰ ἐν τοῖς ὑψίστοις. Εὐλογημένος ὁ ἐρχόμενος "
            "ἐν ὀνόματι Κυρίου. Ὡσαννὰ ὁ ἐν τοῖς ὑψίστοις."
        )
        axion = (
            "Ἄξιόν ἐστιν ὡς ἀληθῶς μακαρίζειν σε τὴν Θεοτόκον, τὴν "
            "ἀειμακάριστον καὶ παναμώμητον καὶ μητέρα τοῦ Θεοῦ ἡμῶν. Τὴν "
            "τιμιωτέραν τῶν Χερουβεὶμ καὶ ἐνδοξοτέραν ἀσυγκρίτως τῶν Σεραφείμ· "
            "τὴν ἀδιαφθόρως Θεὸν Λόγον τεκοῦσαν, τὴν ὄντως Θεοτόκον, σὲ μεγαλύνομεν."
        )
        body = (
            "Οἱ τὰ Χερουβεὶμ μυστικῶς εἰκονίζοντες.<br>"
            "Χριστιανὰ τὰ τέλη τῆς ζωῆς ἡμῶν.<br>Παράσχου Κύριε.<br>"
            "Πατέρα, Υἱὸν καὶ Ἅγιον Πνεῦμα, Τριάδα ὁμοούσιον καὶ ἀχώριστον.<br>"
            + sanctus + "<br>"
            "Σὲ ὑμνοῦμεν, σὲ εὐλογοῦμεν, σοὶ εὐχαριστοῦμεν, Κύριε, καὶ δεόμεθά σου, "
            "ὁ Θεὸς ἡμῶν.<br>" + axion
        )
        ids = {
            "papline-lit1-kyrie-parashou-private-draft",
            "papline-lit1-patera-private-draft",
            "papline-lit1-axion-dikaion-private-draft",
            "papline-lit1-se-ymnoumen-private-draft",
            "papline-lit1-axion-estin-private-draft",
        }
        scans = {
            "litourgia-tone-1-kyrie-paraschou",
            "litourgia-patera-pandekti",
            "litourgia-tone-1-axion-kai-dikaion",
            "litourgia-tone-1-amin-se-ymnoumen",
            "litourgia-tone-1-axion-estin",
        }
        tone1_sources = (
            (date(2026, 11, 2), "Ήχος εβδομάδος α΄.<br>Σήμερα, απλή Δευτέρα, ψάλλονται σε ήχο α΄.<br>"),
            (
                date(2026, 11, 1),
                "Ήχος εβδομάδος α΄.<br>το Χερουβικό, τα Λειτουργικά και το Κοινωνικό σήμερα, "
                "ψάλλονται στον κύριο ήχο της ημέρας, ήχο α΄.<br>",
            ),
        )
        for day, prefix in tone1_sources:
            source = prefix + body
            without_digital = enrich_service_html(day, "litourgia", source)
            for scan_id in scans:
                self.assertIn(f'data-music-piece="{scan_id}"', without_digital.html)
            result = enrich_service_html(day, "litourgia", source, verified_digital_scores=ids)
            for score_id in ids:
                self.assertIn(f'data-music-piece="{score_id}"', result.html)
            for scan_id in scans:
                self.assertNotIn(f'data-music-piece="{scan_id}"', result.html)

        tone2 = (
            "Ήχος εβδομάδος β΄.<br>Σήμερα, απλή Τρίτη, ψάλλονται σε ήχο β΄.<br>" + body
        )
        result = enrich_service_html(date(2026, 11, 3), "litourgia", tone2, verified_digital_scores=ids)
        for score_id in ids:
            self.assertNotIn(score_id, result.html)
        for scan_id in (
            "litourgia-tone-2-kyrie-paraschou",
            "litourgia-patera-pandekti",
            "litourgia-tone-2-axion-kai-dikaion",
            "litourgia-tone-2-amin-se-ymnoumen",
            "litourgia-tone-2-axion-estin",
        ):
            self.assertIn(f'data-music-piece="{scan_id}"', result.html)

    def test_tone2_liturgy_digital_scores_replace_the_scans_and_leave_tone1_unchanged(self):
        sanctus = (
            "Ἅγιος, ἅγιος, ἅγιος Κύριος Σαβαώθ· πλήρης ὁ οὐρανὸς καὶ ἡ γῆ "
            "τῆς δόξης σου, ὡσαννὰ ἐν τοῖς ὑψίστοις. Εὐλογημένος ὁ ἐρχόμενος "
            "ἐν ὀνόματι Κυρίου. Ὡσαννὰ ὁ ἐν τοῖς ὑψίστοις."
        )
        axion = (
            "Ἄξιόν ἐστιν ὡς ἀληθῶς μακαρίζειν σε τὴν Θεοτόκον, τὴν "
            "ἀειμακάριστον καὶ παναμώμητον καὶ μητέρα τοῦ Θεοῦ ἡμῶν. Τὴν "
            "τιμιωτέραν τῶν Χερουβεὶμ καὶ ἐνδοξοτέραν ἀσυγκρίτως τῶν Σεραφείμ· "
            "τὴν ἀδιαφθόρως Θεὸν Λόγον τεκοῦσαν, τὴν ὄντως Θεοτόκον, σὲ μεγαλύνομεν."
        )
        body = (
            "Οἱ τὰ Χερουβεὶμ μυστικῶς εἰκονίζοντες.<br>"
            "Χριστιανὰ τὰ τέλη τῆς ζωῆς ἡμῶν.<br>Παράσχου Κύριε.<br>"
            "Πατέρα, Υἱὸν καὶ Ἅγιον Πνεῦμα, Τριάδα ὁμοούσιον καὶ ἀχώριστον.<br>"
            + sanctus + "<br>"
            "Σὲ ὑμνοῦμεν, σὲ εὐλογοῦμεν, σοὶ εὐχαριστοῦμεν, Κύριε, καὶ δεόμεθά σου, "
            "ὁ Θεὸς ἡμῶν.<br>" + axion
        )
        ids = {
            "papline-lit2-kyrie-parashou-private-draft",
            "papline-lit2-patera-private-draft",
            "papline-lit2-axion-dikaion-private-draft",
            "papline-lit2-se-ymnoumen-private-draft",
            "papline-lit2-axion-estin-private-draft",
        }
        scans = {
            "litourgia-tone-2-kyrie-paraschou",
            "litourgia-patera-pandekti",
            "litourgia-tone-2-axion-kai-dikaion",
            "litourgia-tone-2-amin-se-ymnoumen",
            "litourgia-tone-2-axion-estin",
        }
        tone2_sources = (
            (date(2026, 11, 3), "Ήχος εβδομάδος β΄.<br>Σήμερα, απλή Τρίτη, ψάλλονται σε ήχο β΄.<br>"),
            (
                date(2026, 11, 1),
                "Ήχος εβδομάδος β΄.<br>το Χερουβικό, τα Λειτουργικά και το Κοινωνικό σήμερα, "
                "ψάλλονται στον κύριο ήχο της ημέρας, ήχο β΄.<br>",
            ),
        )
        for day, prefix in tone2_sources:
            source = prefix + body
            without_digital = enrich_service_html(day, "litourgia", source)
            for scan_id in scans:
                self.assertIn(f'data-music-piece="{scan_id}"', without_digital.html)
            result = enrich_service_html(day, "litourgia", source, verified_digital_scores=ids)
            for score_id in ids:
                self.assertIn(f'data-music-piece="{score_id}"', result.html)
            for scan_id in scans:
                self.assertNotIn(f'data-music-piece="{scan_id}"', result.html)

        tone1 = (
            "Ήχος εβδομάδος α΄.<br>Σήμερα, απλή Δευτέρα, ψάλλονται σε ήχο α΄.<br>" + body
        )
        result = enrich_service_html(date(2026, 11, 2), "litourgia", tone1, verified_digital_scores=ids)
        for score_id in ids:
            self.assertNotIn(score_id, result.html)
        for scan_id in (
            "litourgia-tone-1-kyrie-paraschou",
            "litourgia-patera-pandekti",
            "litourgia-tone-1-axion-kai-dikaion",
            "litourgia-tone-1-amin-se-ymnoumen",
            "litourgia-tone-1-axion-estin",
        ):
            self.assertIn(f'data-music-piece="{scan_id}"', result.html)

        tone1_ids = {
            "papline-lit1-kyrie-parashou-private-draft",
            "papline-lit1-patera-private-draft",
            "papline-lit1-axion-dikaion-private-draft",
            "papline-lit1-se-ymnoumen-private-draft",
            "papline-lit1-axion-estin-private-draft",
        }
        result = enrich_service_html(
            date(2026, 11, 2), "litourgia", tone1, verified_digital_scores=ids | tone1_ids
        )
        for score_id in tone1_ids:
            self.assertIn(f'data-music-piece="{score_id}"', result.html)
        for score_id in ids:
            self.assertNotIn(score_id, result.html)

    def test_tone3_liturgy_uses_the_merged_digital_score_and_hides_the_duplicate_scans(self):
        sanctus = (
            "Ἅγιος, ἅγιος, ἅγιος Κύριος Σαβαώθ· πλήρης ὁ οὐρανὸς καὶ ἡ γῆ "
            "τῆς δόξης σου, ὡσαννὰ ἐν τοῖς ὑψίστοις. Εὐλογημένος ὁ ἐρχόμενος "
            "ἐν ὀνόματι Κυρίου. Ὡσαννὰ ὁ ἐν τοῖς ὑψίστοις."
        )
        axion = (
            "Ἄξιόν ἐστιν ὡς ἀληθῶς μακαρίζειν σε τὴν Θεοτόκον, τὴν "
            "ἀειμακάριστον καὶ παναμώμητον καὶ μητέρα τοῦ Θεοῦ ἡμῶν. Τὴν "
            "τιμιωτέραν τῶν Χερουβεὶμ καὶ ἐνδοξοτέραν ἀσυγκρίτως τῶν Σεραφείμ· "
            "τὴν ἀδιαφθόρως Θεὸν Λόγον τεκοῦσαν, τὴν ὄντως Θεοτόκον, σὲ μεγαλύνομεν."
        )
        source = (
            "Ήχος εβδομάδος γ΄.<br>"
            "το Χερουβικό, τα Λειτουργικά και το Κοινωνικό σήμερα, "
            "ψάλλονται στον κύριο ήχο της ημέρας, ήχο γ΄.<br>"
            "Οἱ τὰ Χερουβεὶμ μυστικῶς εἰκονίζοντες.<br>"
            "Χριστιανὰ τὰ τέλη τῆς ζωῆς ἡμῶν.<br>Παράσχου Κύριε.<br>"
            "Πατέρα, Υἱὸν καὶ Ἅγιον Πνεῦμα, Τριάδα ὁμοούσιον καὶ ἀχώριστον.<br>"
            + sanctus + "<br>"
            "Σὲ ὑμνοῦμεν, σὲ εὐλογοῦμεν, σοὶ εὐχαριστοῦμεν, Κύριε, καὶ δεόμεθά σου, "
            "ὁ Θεὸς ἡμῶν.<br>" + axion + "<br>"
            "Τῇ Κυριακῇ ψάλλεται το Κοινωνικόν.<br>Αἰνεῖτε τὸν Κύριον ἐκ τῶν οὐρανῶν"
        )
        ids = {
            "papline-lit3-litourgika-private-draft",
            "papline-cher-t3-dositheos-private-draft",
            "papline-koin-t3-dositheos-private-draft",
        }
        scans = {
            "litourgia-tone-3-cherouvikon",
            "litourgia-tone-3-kyrie-paraschou",
            "litourgia-patera-pandekti",
            "litourgia-tone-3-axion-estin",
            "litourgia-tone-3-koinonikon",
        }
        without_digital = enrich_service_html(date(2026, 12, 13), "litourgia", source)
        for scan_id in scans:
            self.assertIn(f'data-music-piece="{scan_id}"', without_digital.html)

        result = enrich_service_html(
            date(2026, 12, 13), "litourgia", source, verified_digital_scores=ids
        )
        for score_id in ids:
            self.assertIn(f'data-music-piece="{score_id}"', result.html)
            self.assertEqual(result.html.count(f'data-music-piece="{score_id}"'), 1)
        for scan_id in scans:
            self.assertNotIn(f'data-music-piece="{scan_id}"', result.html)
        # The merged score does not contain the Sanctus or «Σὲ ὑμνοῦμεν».
        self.assertIn('data-music-piece="litourgia-tone-3-axion-kai-dikaion"', result.html)
        self.assertIn('data-music-piece="litourgia-tone-3-amin-se-ymnoumen"', result.html)

        # A tone-2 day keeps the generic «Πατέρα» scan even when the tone-3
        # merged score is installed: the suppression is local-tone specific.
        tone2 = (
            "Ήχος εβδομάδος β΄.<br>Σήμερα, απλή Τρίτη, ψάλλονται σε ήχο β΄.<br>"
            "Χριστιανὰ τὰ τέλη τῆς ζωῆς ἡμῶν.<br>Παράσχου Κύριε.<br>"
            "Πατέρα, Υἱὸν καὶ Ἅγιον Πνεῦμα, Τριάδα ὁμοούσιον καὶ ἀχώριστον.<br>"
            "Οἱ τὰ Χερουβεὶμ μυστικῶς εἰκονίζοντες"
        )
        result = enrich_service_html(
            date(2026, 12, 15), "litourgia", tone2, verified_digital_scores=ids
        )
        self.assertIn('data-music-piece="litourgia-patera-pandekti"', result.html)

    def test_plagal_second_liturgy_digital_scores_replace_the_scans(self):
        page = Path(
            "/tmp/kihem-cache/melodos/"
            "2026-11-08-litourgia-gregorian-defaults-c53fe2c732a0.html"
        )
        if not page.is_file():
            self.skipTest("cached Melodos page for 2026-11-08 is not installed")
        score_ids = {
            "papline-cher-pl2-gregorios-private-draft",
            "papline-koin-pl2-karakasis-private-draft",
        }
        source = page.read_text(encoding="utf-8")

        without_digital = enrich_service_html(date(2026, 11, 8), "litourgia", source)
        self.assertIn('data-music-piece="litourgia-tone-6-cherouvikon"', without_digital.html)
        self.assertIn('data-music-piece="litourgia-tone-6-koinonikon"', without_digital.html)

        result = enrich_service_html(
            date(2026, 11, 8), "litourgia", source, verified_digital_scores=score_ids
        )
        for score_id in score_ids:
            self.assertEqual(result.html.count(f'data-music-piece="{score_id}"'), 1)
        self.assertNotIn('data-music-piece="litourgia-tone-6-cherouvikon"', result.html)
        self.assertNotIn('data-music-piece="litourgia-tone-6-koinonikon"', result.html)
        self.assertLess(
            result.html.index('data-music-piece="papline-cher-pl2-gregorios-private-draft"'),
            result.html.index('data-music-piece="papline-koin-pl2-karakasis-private-draft"'),
        )

    def test_weekday_tone6_liturgy_gets_no_sunday_koinonikon_digital(self):
        score_id = "papline-koin-pl2-karakasis-private-draft"
        source = (
            "Ήχος εβδομάδος πλ β΄.<br>"
            "Σήμερα, απλή Δευτέρα, ψάλλονται σε ήχο πλ β΄.<br>"
            "Οἱ τὰ Χερουβεὶμ μυστικῶς εἰκονίζοντες.<br>"
            "Τῇ Κυριακῇ ψάλλεται το Κοινωνικόν "
            "Αἰνεῖτε τὸν Κύριον ἐκ τῶν οὐρανῶν.<br>"
        )
        result = enrich_service_html(
            date(2026, 11, 9), "litourgia", source, verified_digital_scores={score_id}
        )
        self.assertNotIn(f'data-music-piece="{score_id}"', result.html)

    def test_sunday_eothinon_doxastikon_uses_the_verified_digital_score(self):
        source = (
            "Ήχος εβδομάδος δ΄.<br>ΔΟΞΑΣΤΙΚΟΝ ΕΩΘΙΝΟΝ Ι'<br>Ἦχος πλ β' Ἰδιόμελον<br>"
            "Μετὰ τὴν εἰς ᾍδου κάθοδον, ἐντρυφῆσαι φιλάνθρωπε Κύριε.<br>Μεγάλη Δοξολογία"
        )
        score_id = "papline-doxastikon-eothinon10-lambadarios-private-draft"
        self.assertNotIn(score_id, enrich_service_html(date(2026, 10, 25), "orthros", source).html)
        weekday = enrich_service_html(date(2026, 10, 26), "orthros", source, verified_digital_scores={score_id})
        self.assertNotIn(score_id, weekday.html)
        result = enrich_service_html(date(2026, 10, 25), "orthros", source, verified_digital_scores={score_id})
        self.assertIn(f'src="digital-scores/{score_id}/"', result.html)
        self.assertLess(result.html.index("φιλάνθρωπε Κύριε."), result.html.index(f'data-music-piece="{score_id}"'))

    def test_unreviewed_public_draft_is_labelled_in_the_service(self):
        source = (
            "Ήχος εβδομάδος δ΄.<br>ΔΟΞΑΣΤΙΚΟΝ ΕΩΘΙΝΟΝ Ι'<br>Ἦχος πλ β' Ἰδιόμελον<br>"
            "Μετὰ τὴν εἰς ᾍδου κάθοδον, ἐντρυφῆσαι φιλάνθρωπε Κύριε.<br>Μεγάλη Δοξολογία"
        )
        score_id = "papline-doxastikon-eothinon10-lambadarios-private-draft"
        label = "δεν έχει ελεγχθεί από ψάλτη"
        plain = enrich_service_html(date(2026, 10, 25), "orthros", source, verified_digital_scores={score_id})
        self.assertNotIn(label, plain.html)
        draft = enrich_service_html(
            date(2026, 10, 25), "orthros", source,
            verified_digital_scores={score_id}, unreviewed_digital_scores={score_id},
        )
        self.assertIn(label, draft.html)

    def test_plain_weekday_liturgy_digital_drafts_follow_the_day_instruction(self):
        source = (
            "Σύμφωνα με το άγραφο Τυπικό, το Χερουβικό και το Κοινωνικό σήμερα, απλή Τρίτη, "
            "ψάλλονται σε ήχο βαρύ.<br>Καὶ ψάλλει τὸν Χερουβικὸν ὕμνον ἀργῶς.<br>"
            "Οἱ τὰ Χερουβεὶμ μυστικῶς εἰκονίζοντες, καὶ τῇ ζωοποιῷ Τριάδι.<br>Και γίνεται η μεγάλη είσοδος.<br>"
            "Κοινωνικόν της εορτής της ημέρας.<br>"
            "Ἀγαλλιᾶσθε , δίκαιοι, ἐν Κυρίῳ· τοῖς εὐθέσι πρέπει αἴνεσις. Ἀλληλούϊα.<br>Μετὰ φόβου Θεοῦ."
        )
        cherubikon = "papline-cherubikon-lambadarios-varys-private-draft"
        koinonikon = "papline-koinonikon-agalliasthe-protopsaltes-varys-private-draft"
        ids = {cherubikon, koinonikon}
        tuesday = enrich_service_html(date(2026, 10, 27), "litourgia", source, verified_digital_scores=ids)
        self.assertIn(f'data-music-piece="{cherubikon}"', tuesday.html)
        self.assertIn(f'data-music-piece="{koinonikon}"', tuesday.html)
        self.assertLess(tuesday.html.index("ζωοποιῷ Τριάδι"), tuesday.html.index(f'data-music-piece="{cherubikon}"'))
        self.assertLess(tuesday.html.index("πρέπει αἴνεσις"), tuesday.html.index(f'data-music-piece="{koinonikon}"'))
        # the same Melodos text on another weekday, or without the verified/public
        # flag, never receives the Tuesday settings
        for other in (date(2026, 10, 28), date(2026, 10, 25)):
            result = enrich_service_html(other, "litourgia", source, verified_digital_scores=ids)
            self.assertNotIn(cherubikon, result.html)
            self.assertNotIn(koinonikon, result.html)
        self.assertNotIn(cherubikon, enrich_service_html(date(2026, 10, 27), "litourgia", source).html)

    def test_apostles_kontakion_draft_attaches_only_on_plain_thursday(self):
        source = (
            "Σύμφωνα με το άγραφο Τυπικό, το Χερουβικό και το Κοινωνικό σήμερα, απλή Πέμπτη, "
            "ψάλλονται σε ήχο πλ δ΄.<br>Το Κοντάκιον. Τη Πέμπτη τῶν Ἁγίων Ἀποστόλων Ἦχος β΄<br>"
            "Τοὺς ἀσφαλεῖς καὶ θεοφθόγγους κήρυκας, τὴν κορυφὴν τῶν μαθητῶν σου, Κύριε."
        )
        piece = "papline-kontakion-apostolon-papachristou-tone2-private-draft"
        thursday = enrich_service_html(date(2026, 10, 29), "litourgia", source, verified_digital_scores={piece})
        self.assertIn(f'data-music-piece="{piece}"', thursday.html)
        other = enrich_service_html(date(2026, 10, 28), "litourgia", source, verified_digital_scores={piece})
        self.assertNotIn(piece, other.html)

    def test_monogenes_and_axion_estin_drafts_follow_the_leitourgika_tone(self):
        axion = (
            "Ἄξιόν ἐστιν ὡς ἀληθῶς μακαρίζειν σε τὴν Θεοτόκον, τὴν ἀειμακάριστον καὶ παναμώμητον "
            "καὶ μητέρα τοῦ Θεοῦ ἡμῶν. Τὴν τιμιωτέραν τῶν Χερουβεὶμ καὶ ἐνδοξοτέραν ἀσυγκρίτως τῶν Σεραφείμ· "
            "τὴν ἀδιαφθόρως Θεὸν Λόγον τεκοῦσαν, τὴν ὄντως Θεοτόκον, σὲ μεγαλύνομεν."
        )
        source = (
            "Σήμερα, απλή Τρίτη, ψάλλονται σε ήχο βαρύ.<br>"
            "Ὁ Μονογενὴς Υἱὸς καὶ Λόγος τοῦ Θεοῦ, ἀθάνατος ὑπάρχων.<br>" + axion
        )
        mono = "papline-monogenis-lambadarios-tone2-private-draft"
        varys = "papline-axion-estin-nikolaidis-varys-private-draft"
        ids = {mono, varys}
        tuesday = enrich_service_html(date(2026, 10, 27), "litourgia", source, verified_digital_scores=ids)
        self.assertIn(f'data-music-piece="{mono}"', tuesday.html)
        self.assertIn(f'data-music-piece="{varys}"', tuesday.html)
        wednesday = enrich_service_html(date(2026, 10, 28), "litourgia", source, verified_digital_scores=ids)
        self.assertIn(f'data-music-piece="{mono}"', wednesday.html)  # fixed every day
        self.assertNotIn(varys, wednesday.html)  # the Axion Estin follows the day's tone

    def test_monday_koinonikon_draft_needs_plain_monday_in_tone_one(self):
        source = (
            "Σήμερα, απλή Δευτέρα, ψάλλονται σε ήχο α΄.<br>Κοινωνικόν της εορτής της ημέρας.<br>"
            "Ἀγαλλιᾶσθε , δίκαιοι, ἐν Κυρίῳ· τοῖς εὐθέσι πρέπει αἴνεσις. Ἀλληλούϊα."
        )
        piece = "papline-koinonikon-agalliasthe-tsiknopoulos-tone1-private-draft"
        monday = enrich_service_html(date(2026, 11, 2), "litourgia", source, verified_digital_scores={piece})
        self.assertIn(f'data-music-piece="{piece}"', monday.html)
        tuesday = enrich_service_html(date(2026, 11, 3), "litourgia", source, verified_digital_scores={piece})
        self.assertNotIn(piece, tuesday.html)

    def test_plagal_fourth_ainoi_follow_their_final_sticheron(self):
        source = (
            "Ήχος εβδομάδος πλ δ΄.<br>Αἶνοι<br>Στιχηρὰ Ἀναστάσιμα Ἦχος πλ δ΄<br>"
            "Πᾶσα πνοὴ αἰνεσάτω τὸν Κύριον. Αἰνεῖτε τὸν Κύριον ἐκ τῶν οὐρανῶν.<br>"
            "Κύριε, εἰ καὶ κριτηρίῳ παρέστης, ὑπὸ Πιλάτου κρινόμενος.<br>"
            "Παντοδύναμε Σωτὴρ ἐλέησον ἡμᾶς.<br>"
            "ΔΟΞΑΣΤΙΚΟΝ ΕΩΘΙΝΟΝ ΣΤ'"
        )
        result = enrich_service_html(date(2026, 9, 27), "orthros", source)

        self.assertEqual(result.attachment_count, 1)
        self.assertIn('data-music-piece="tone8-ainoi"', result.html)
        self.assertLess(
            result.html.index("Παντοδύναμε Σωτὴρ ἐλέησον ἡμᾶς."),
            result.html.index('data-music-piece="tone8-ainoi"'),
        )
        self.assertLess(
            result.html.index('data-music-piece="tone8-ainoi"'),
            result.html.index("ΔΟΞΑΣΤΙΚΟΝ ΕΩΘΙΝΟΝ ΣΤ'"),
        )

    def test_sunday_ainoi_always_use_the_verified_slow_or_short_setting(self):
        expected = (
            ("α΄", "tone1-ainoi", "slow"),
            ("β΄", "tone2-ainoi", "slow"),
            ("γ΄", "tone3-ainoi", "short"),
            ("δ΄", "tone4-ainoi", "short"),
            ("πλ α΄", "tone5-ainoi", "slow"),
            ("πλ β΄", "tone6-ainoi", "slow"),
            ("βαρύς", "tone7-ainoi", "short"),
            ("πλ δ΄", "tone8-ainoi", "short"),
        )
        for tone, piece_id, form in expected:
            with self.subTest(tone=tone):
                source = (
                    f"Ήχος εβδομάδος {tone}.<br>"
                    f"Στιχηρὰ Ἀναστάσιμα Ἦχος {tone}<br>"
                    "Πᾶσα πνοὴ αἰνεσάτω τὸν Κύριον.<br>"
                    "ΔΟΞΑΣΤΙΚΟΝ ΕΩΘΙΝΟΝ"
                )
                result = enrich_service_html(date(2026, 10, 4), "orthros", source)

                self.assertEqual(result.attachment_count, 1)
                self.assertIn(f'data-music-piece="{piece_id}"', result.html)
                self.assertIn(f"μέλος {('ἀργόν' if form == 'slow' else 'σύντομον')}", result.html)
                self.assertLess(
                    result.html.index(f'data-music-piece="{piece_id}"'),
                    result.html.index("ΔΟΞΑΣΤΙΚΟΝ ΕΩΘΙΝΟΝ"),
                )

    def test_holy_fathers_sunday_uses_tone_two_core_scores_at_their_real_boundaries(self):
        source = (
            "Ήχος εβδομάδος β΄.<br>Καθίσματα Αναστάσιμα<br>Ἦχος β΄<br>"
            "Τῶν Μαθητῶν σου ὁ χορός, τῶ λαῶ σου παράσχου τὸ μέγα ἔλεος.<br>"
            "Ἐν συνεχεία ψάλλονται τά Ἀναστάσιμα εὐλογητάρια.<br>"
            "Προκείμενον Ἦχος β΄<br>ΩΔΗ Α΄ ΚΑΝΟΝΩΝ<br>Κανὼν Ἀναστάσιμος<br>"
            "Ὁ Κανὼν τῶν Ἁγίων Πατέρων.<br>"
            "ΩΔΗ Γ΄ ΚΑΝΟΝΩΝ<br>Κανὼν Ἀναστάσιμος<br>"
            "Ὁ Κανὼν τῶν Ἁγίων Πατέρων.<br>"
            "Στιχηρὰ Ἀναστάσιμα Ἦχος β΄<br>Στιχηρὰ Προσόμοια τῶν Πατέρων.<br>"
            '<span class="melodos-audio-context">Μουσικό απόσπασμα Μεγάλης Δοξολογίας · '
            "Ἦχος β΄</span><br>ΜΕΓΑΛΗ ΔΟΞΟΛΟΓΙΑ<br>"
            "Παράτεινον τὸ ἔλεός σου τοῖς γινώσκουσί σε.<br>"
            "Ἅγιος ὁ Θεός, Ἅγιος Ἰσχυρός, Ἅγιος Ἀθάνατος.<br>"
        )
        result = enrich_service_html(date(2026, 10, 11), "orthros", source)

        for piece_id in (
            "tone2-kathismata", "tone2-anavathmoi", "tone2-canon-ode-1",
            "tone2-canon-ode-3", "tone2-ainoi", "tone2-great-doxology",
        ):
            self.assertIn(f'data-music-piece="{piece_id}"', result.html)
        self.assertLess(result.html.index("τῶ λαῶ σου παράσχου"), result.html.index("tone2-kathismata"))
        self.assertLess(result.html.index("tone2-kathismata"), result.html.index("Ἀναστάσιμα εὐλογητάρια"))
        self.assertLess(result.html.index("tone2-anavathmoi"), result.html.index("Προκείμενον"))
        first_fathers_canon = result.html.index("Ὁ Κανὼν τῶν Ἁγίων Πατέρων.")
        second_fathers_canon = result.html.rindex("Ὁ Κανὼν τῶν Ἁγίων Πατέρων.")
        self.assertLess(result.html.index("tone2-canon-ode-1"), first_fathers_canon)
        self.assertLess(result.html.index("tone2-canon-ode-3"), second_fathers_canon)
        self.assertLess(result.html.index("tone2-ainoi"), result.html.index("Στιχηρὰ Προσόμοια"))
        self.assertLess(result.html.index("Παράτεινον"), result.html.index("tone2-great-doxology"))
        self.assertLess(result.html.index("tone2-great-doxology"), result.html.index("Ἅγιος ὁ Θεός"))

    def test_archangels_sunday_ainoi_precede_the_feast_prosomoia(self):
        # 8 November 2026: the Synaxis of the Archangels replaces the Eothinon
        # Doxastikon, so Melodos prints no «ΔΟΞΑΣΤΙΚΟΝ ΕΩΘΙΝΟΝ» heading.  The
        # resurrectional Ainoi of the week (plagal second, slow setting) still
        # belong immediately before the feast Prosomoia.
        source = (
            "Ήχος εβδομάδος πλ. β΄.<br>"
            "Στιχηρὰ Ἀναστάσιμα Ἦχος πλ β΄<br>"
            "Ὁ Σταυρός σου Κύριε, ζωὴ καὶ ἀνάστασις.<br>"
            "Στιχηρὰ Προσόμοια τῶν Ἀρχιστρατήγων.<br>"
            "Ἦχος α’ Τῶν οὐρανίων.<br>"
            "Τῶν οὐρανίων ταγμάτων ὡς προεξάρχοντα.<br>"
        )
        result = enrich_service_html(date(2026, 11, 8), "orthros", source)

        self.assertIn('data-music-piece="tone6-ainoi"', result.html)
        self.assertLess(result.html.index("tone6-ainoi"), result.html.index("Στιχηρὰ Προσόμοια"))
        self.assertEqual(result.html.count('data-music-piece="tone6-ainoi"'), 1)

    def test_feast_prosomoia_do_not_duplicate_the_eothinon_ainoi(self):
        source = (
            "Ήχος εβδομάδος πλ. β΄.<br>"
            "Στιχηρὰ Ἀναστάσιμα Ἦχος πλ β΄<br>"
            "ΔΟΞΑΣΤΙΚΟΝ ΕΩΘΙΝΟΝ<br>"
            "Στιχηρὰ Προσόμοια τῶν Ἀρχιστρατήγων.<br>"
        )
        result = enrich_service_html(date(2026, 11, 8), "orthros", source)

        self.assertEqual(result.html.count('data-music-piece="tone6-ainoi"'), 1)

    def test_plagal_second_doxology_accepts_the_tone_of_the_day_wording(self):
        # Melodos may state the same plagal-second instruction as «ψάλλεται
        # στην ήχο της ημέρας δηλαδή ήχο πλ β΄ … κατα το ΤΜΕ στον ήχο του
        # δοξαστικού» (8 November 2026).  The verified scan must still follow.
        source = (
            "Ήχος εβδομάδος πλ. β΄.<br>"
            "Στιχηρὰ Ἀναστάσιμα Ἦχος πλ β΄<br>"
            "Σύμφωνα με το άγραφο τυπικό, η δοξολογία σήμερα ψάλλεται "
            "στην ήχο της ημέρας δηλαδή ήχο πλ β΄.<br>"
            "Αλλά, κατα το ΤΜΕ στον ήχο του δοξαστικού.<br>"
            "ΜΕΓΑΛΗ ΔΟΞΟΛΟΓΙΑ<br>"
            "Δόξα σοὶ τῶ δείξαντι τὸ φῶς.<br>"
            "Παράτεινον τὸ ἔλεός σου τοῖς γινώσκουσί σε.<br>"
            "ἐν τῷ φωτὶ σου ὀψόμεθα φῶς.<br>"
            "Ἅγιος ὁ Θεός, Ἅγιος Ἰσχυρός, Ἅγιος Ἀθάνατος, ἐλέησον ἡμᾶς.<br>"
        )
        result = enrich_service_html(date(2026, 11, 8), "orthros", source)

        self.assertIn('data-music-piece="tone6-great-doxology"', result.html)


    def test_sixth_eothinon_is_attached_only_after_its_own_doxastikon(self):
        source = (
            "Κύριε δόξα σοι.<br>"
            "ΔΟΞΑΣΤΙΚΟΝ ΕΩΘΙΝΟΝ ΣΤ'<br>Ἦχος πλ β' Ἰδιόμελον<br>"
            "Ἡ ὄντως εἰρήνη σὺ Χριστέ.<br>Κύριε δόξα σοι.<br>"
            "Ὑπερευλογημένη ὑπάρχεις, Θεοτόκε Παρθένε."
        )
        result = enrich_service_html(date(2026, 9, 27), "orthros", source)

        self.assertEqual(result.attachment_count, 1)
        self.assertIn('data-music-piece="eothinon-6"', result.html)
        self.assertLess(
            result.html.rindex("Κύριε δόξα σοι."),
            result.html.index('data-music-piece="eothinon-6"'),
        )
        self.assertLess(
            result.html.index('data-music-piece="eothinon-6"'),
            result.html.index("Ὑπερευλογημένη"),
        )

    def test_plagal_fourth_kathismata_and_anavathmoi_keep_their_openings(self):
        pieces = {piece.piece_id: piece for piece in catalog_pieces()}
        self.assertEqual(
            [region.printed_page for region in pieces["tone8-kathismata"].regions],
            [396, 397, 398, 399],
        )
        self.assertEqual(pieces["tone8-kathismata"].regions[0].clip[1], .10)
        self.assertEqual(
            [region.printed_page for region in pieces["tone8-anavathmoi"].regions],
            [399, 400, 401, 402],
        )
        self.assertEqual(pieces["tone8-anavathmoi"].regions[0].clip[1], .57)

    def test_plagal_fourth_first_ode_keeps_armaitilatin_and_follows_its_text(self):
        source = (
            "Ήχος εβδομάδος πλ δ΄.<br>ΩΔΗ Α΄ ΚΑΝΟΝΩΝ<br>"
            "Κανὼν Ἀναστάσιμος<br>Ἁρματηλάτην Φαραὼ ἐβύθισε.<br>"
            "τὴν μετὰ Θεὸν προστασίαν ἡμῶν.<br>"
            "Κανόνας τοῦ Ἁγίου Καλλιστράτου."
        )
        result = enrich_service_html(date(2026, 9, 27), "orthros", source)
        pieces = {piece.piece_id: piece for piece in catalog_pieces()}

        self.assertIn('data-music-piece="tone8-canon-ode-1"', result.html)
        self.assertLess(
            result.html.index("τὴν μετὰ Θεὸν προστασίαν ἡμῶν."),
            result.html.index('data-music-piece="tone8-canon-ode-1"'),
        )
        self.assertLess(
            result.html.index('data-music-piece="tone8-canon-ode-1"'),
            result.html.index("Κανόνας τοῦ Ἁγίου Καλλιστράτου."),
        )
        self.assertEqual(pieces["tone8-canon-ode-1"].regions[0].clip[1], .08)

    def test_plagal_fourth_third_ode_is_complete_and_precedes_the_feast_canon(self):
        source = (
            "Ήχος εβδομάδος πλ δ΄.<br>ΩΔΗ Γ΄ ΚΑΝΟΝΩΝ<br>"
            "Κανὼν Ἀναστάσιμος<br>Ὁ στερεώσας κατ’ ἀρχάς.<br>"
            "ὕμνοις ἀεὶ μακαρίζομεν.<br>"
            "Κανόνας τοῦ Ἁγίου Καλλιστράτου.<br>Ἦχος πλ δ΄<br>"
            "Ὁ Εἱρμός. (Ο ειρμός δεν ψάλλεται)"
        )
        result = enrich_service_html(date(2026, 9, 27), "orthros", source)
        pieces = {piece.piece_id: piece for piece in catalog_pieces()}

        self.assertIn('data-music-piece="tone8-canon-ode-3"', result.html)
        self.assertLess(
            result.html.index('data-music-piece="tone8-canon-ode-3"'),
            result.html.index("Κανόνας τοῦ Ἁγίου Καλλιστράτου."),
        )
        self.assertEqual(
            [region.printed_page for region in pieces["tone8-canon-ode-3"].regions],
            [405, 406, 407],
        )
        self.assertEqual(pieces["tone8-canon-ode-3"].regions[0].clip[1], .24)

    def test_plagal_fourth_timiotera_is_attached_after_sixth_refrain(self):
        refrain = (
            "Τὴν Τιμιωτέραν τῶν Χερουβείμ, καὶ ἐνδοξοτέραν ἀσυγκρίτως "
            "τῶν Σεραφείμ, τὴν ἀδιαφθόρως Θεὸν Λόγον τεκοῦσαν, "
            "τὴν ὄντως Θεοτόκον, σὲ μεγαλύνομεν.<br>"
        )
        heading = (
            "Καὶ ψάλλεται ἡ Τιμιωτέρα στον ίδιο ήχο των καταβασιών. "
            "Ἦχος πλ δ΄ Ωδή της θεοτόκου<br>"
        )
        result = enrich_service_html(
            date(2026, 9, 13), "orthros", heading + refrain * 6 + "Θ΄ ᾠδή"
        )

        self.assertEqual(result.attachment_count, 1)
        self.assertNotIn("plagal4-timiotera", result.unmatched_piece_ids)
        self.assertEqual(result.html.count('data-music-piece="plagal4-timiotera"'), 1)
        self.assertLess(result.html.rindex("σὲ μεγαλύνομεν"), result.html.index("plagal4-timiotera"))
        self.assertLess(result.html.index("plagal4-timiotera"), result.html.index("Θ΄ ᾠδή"))

    def test_fourth_tone_timiotera_is_attached_after_sixth_refrain(self):
        refrain = (
            "Τὴν Τιμιωτέραν τῶν Χερουβείμ, καὶ ἐνδοξοτέραν ἀσυγκρίτως "
            "τῶν Σεραφείμ, τὴν ἀδιαφθόρως Θεὸν Λόγον τεκοῦσαν, "
            "τὴν ὄντως Θεοτόκον, σὲ μεγαλύνομεν.<br>"
        )
        heading = "Καὶ ψάλλεται ἡ Τιμιωτέρα στον ίδιο ήχο του Ειρμού. Ἦχος δ΄<br>"
        result = enrich_service_html(
            date(2026, 9, 22), "orthros", heading + refrain * 6 + "Εἰρμός θ΄ ᾠδής"
        )

        self.assertEqual(result.html.count('data-music-piece="tone4-timiotera"'), 1)
        self.assertLess(result.html.rindex("σὲ μεγαλύνομεν"), result.html.index("tone4-timiotera"))
        self.assertLess(result.html.index("tone4-timiotera"), result.html.index("Εἰρμός θ΄"))

    def test_first_tone_timiotera_shows_the_verified_digital_score_instead_of_a_missing_scan(self):
        refrain = (
            "Τὴν Τιμιωτέραν τῶν Χερουβείμ, καὶ ἐνδοξοτέραν ἀσυγκρίτως "
            "τῶν Σεραφείμ, τὴν ἀδιαφθόρως Θεὸν Λόγον τεκοῦσαν, "
            "τὴν ὄντως Θεοτόκον, σὲ μεγαλύνομεν.<br>"
        )
        heading = "Καὶ ψάλλεται ἡ Τιμιωτέρα στον ίδιο ήχο του Ειρμού. Ἦχος α΄<br>"
        source = heading + refrain * 6 + "Εἰρμός θ΄ ᾠδής"
        score_id = "papline-tim-1-private-draft"

        without_digital = enrich_service_html(date(2026, 9, 14), "orthros", source)
        self.assertNotIn(score_id, without_digital.html)

        result = enrich_service_html(
            date(2026, 9, 14), "orthros", source, verified_digital_scores={score_id}
        )
        self.assertEqual(result.attachment_count, 1)
        self.assertIn(f'data-music-piece="{score_id}"', result.html)
        self.assertIn(f'src="digital-scores/{score_id}/"', result.html)
        self.assertLess(result.html.rindex("σὲ μεγαλύνομεν"), result.html.index(score_id))
        self.assertLess(result.html.index(score_id), result.html.index("Εἰρμός θ΄"))
        self.assertEqual(result.bookmarks[0].anchor_id, f"music-{score_id}-1")

    def test_fourth_tone_timiotera_keeps_the_scan_and_adds_the_digital_score(self):
        refrain = (
            "Τὴν Τιμιωτέραν τῶν Χερουβείμ, καὶ ἐνδοξοτέραν ἀσυγκρίτως "
            "τῶν Σεραφείμ, τὴν ἀδιαφθόρως Θεὸν Λόγον τεκοῦσαν, "
            "τὴν ὄντως Θεοτόκον, σὲ μεγαλύνομεν.<br>"
        )
        heading = "Καὶ ψάλλεται ἡ Τιμιωτέρα στον ίδιο ήχο του Ειρμού. Ἦχος δ΄<br>"
        source = heading + refrain * 6 + "Εἰρμός θ΄ ᾠδής"
        score_id = "papline-tim-4-private-draft"

        scan_only = enrich_service_html(date(2026, 9, 22), "orthros", source)
        self.assertIn('data-music-piece="tone4-timiotera"', scan_only.html)
        self.assertNotIn(score_id, scan_only.html)

        result = enrich_service_html(
            date(2026, 9, 22), "orthros", source, verified_digital_scores={score_id}
        )
        self.assertEqual(result.attachment_count, 2)
        self.assertIn('data-music-piece="tone4-timiotera"', result.html)
        self.assertIn(f'data-music-piece="{score_id}"', result.html)
        self.assertIn(f'src="digital-scores/{score_id}/"', result.html)
        self.assertLess(result.html.rindex("σὲ μεγαλύνομεν"), result.html.index(score_id))
        self.assertLess(result.html.index(score_id), result.html.index("Εἰρμός θ΄"))

    def test_plagal_fourth_timiotera_uses_its_local_eirmos_tone_not_an_earlier_fourth_tone(self):
        refrain = (
            "Τὴν Τιμιωτέραν τῶν Χερουβείμ, καὶ ἐνδοξοτέραν ἀσυγκρίτως "
            "τῶν Σεραφείμ, τὴν ἀδιαφθόρως Θεὸν Λόγον τεκοῦσαν, "
            "τὴν ὄντως Θεοτόκον, σὲ μεγαλύνομεν.<br>"
        )
        source = (
            "Ἦχος δ΄ από προηγούμενο μέλος.<br>"
            "Καὶ ψάλλεται ἡ Τιμιωτέρα στον ίδιο ήχο του Ειρμού. "
            "Ἦχος πλ δ΄<br>"
            + refrain * 6
            + "Εἰρμός θ΄ ᾠδής"
        )
        result = enrich_service_html(date(2026, 10, 3), "orthros", source)

        self.assertIn('data-music-piece="plagal4-timiotera"', result.html)
        self.assertNotIn('data-music-piece="tone4-timiotera"', result.html)

    def test_evlogitaria_are_attached_after_the_third_final_alleluia(self):
        ending = "λληλούϊα, Ἀλληλούϊα, Ἀλληλούϊα. Δόξα σοὶ ὁ Θεός.<br>"
        source = (
            "Ἐν συνεχεία ψάλλονται τά Ἀναστάσιμα εὐλογητάρια.<br>"
            + ending * 3
            + "Ἡ Ὑπακοή"
        )
        result = enrich_service_html(date(2026, 9, 13), "orthros", source)

        self.assertEqual(result.attachment_count, 1)
        self.assertEqual(result.html.count('data-music-piece="resurrectional-evlogitaria"'), 1)
        self.assertLess(result.html.rindex("Δόξα σοὶ ὁ Θεός"), result.html.index("resurrectional-evlogitaria"))
        self.assertLess(result.html.index("resurrectional-evlogitaria"), result.html.index("Ἡ Ὑπακοή"))

    def test_sunday_core_members_follow_the_weekly_tone_without_feast_tone_leakage(self):
        source = (
            "Ήχος εβδομάδος Βαρύς.<br>"
            "Καθίσματα Αναστάσιμα<br>"
            "Οἱ Ἀναβαθμοὶ Ἦχος βαρύς<br>"
            "Προκείμενον Ἦχος βαρύς<br>"
            "ΚΑΝΟΝΕΣ<br>ΩΔΗ Α΄ ΚΑΝΟΝΩΝ<br>Κανὼν Ἀναστάσιμος<br>"
            "ΩΔΗ Γ΄ ΚΑΝΟΝΩΝ<br>"
            "Ἐν συνεχεία ψάλλονται τά Ἀναστάσιμα εὐλογητάρια.<br>"
        )
        result = enrich_service_html(date(2026, 9, 20), "orthros", source)

        self.assertIn('data-music-piece="tone7-kathismata"', result.html)
        self.assertIn('data-music-piece="tone7-anavathmoi"', result.html)
        self.assertIn('data-music-piece="tone7-canon-ode-1"', result.html)
        self.assertIn('data-music-piece="tone7-canon-ode-3"', result.html)
        self.assertNotIn('data-music-piece="tone8-kathismata"', result.html)
        self.assertLess(result.html.index("tone7-kathismata"), result.html.index("Ἀναστάσιμα εὐλογητάρια"))

    def test_tone_two_canons_prefer_the_digital_scores_in_both_odes(self):
        source = (
            "Ήχος εβδομάδος Β΄.<br>"
            "ΩΔΗ Α΄ ΚΑΝΟΝΩΝ<br>Κανὼν Ἀναστάσιμος<br>Ἦχος β΄<br>"
            "Ὁ Εἱρμός.<br>"
            "ΩΔΗ Γ΄ ΚΑΝΟΝΩΝ<br>Κανὼν Ἀναστάσιμος<br>Ἦχος β΄<br>"
            "Ὁ Εἱρμός.<br>"
        )
        score1 = "papline-orthros-t2-canon-ode-1-private-draft"
        score3 = "papline-orthros-t2-canon-ode-3-private-draft"
        result = enrich_service_html(
            date(2026, 12, 6),
            "orthros",
            source,
            verified_digital_scores={score1, score3},
        )

        self.assertEqual(result.attachment_count, 2)
        self.assertEqual(result.html.count(f'data-music-piece="{score1}"'), 1)
        self.assertEqual(result.html.count(f'data-music-piece="{score3}"'), 1)
        self.assertNotIn('data-music-piece="tone2-canon-ode-1"', result.html)
        self.assertNotIn('data-music-piece="tone2-canon-ode-3"', result.html)
        self.assertLess(result.html.index(score1), result.html.index(score3))
        self.assertLess(
            result.html.index(score1),
            result.html.index("Ὁ Εἱρμός."),
        )

    def test_tone_two_weekday_without_a_resurrectional_canon_gets_no_digital_canons(self):
        source = (
            "Ήχος εβδομάδος Β΄.<br>Ὄρθρος καθημερινός<br>ΩΔΗ Α΄<br>"
            "Κανὼν τοῦ Ἁγίου<br>Ὁ Εἱρμός.<br>"
        )

        result = enrich_service_html(date(2026, 12, 7), "orthros", source)

        self.assertNotIn("papline-orthros-t2-canon-ode-1", result.html)
        self.assertNotIn("papline-orthros-t2-canon-ode-3", result.html)

    def test_sunday_evlogitaria_use_the_short_kountiadou_setting(self):
        ending = "λληλούϊα, Ἀλληλούϊα, Ἀλληλούϊα. Δόξα σοὶ ὁ Θεός.<br>"
        source = (
            "Ἐν συνεχεία ψάλλονται τά Ἀναστάσιμα εὐλογητάρια.<br>"
            + ending * 3
            + "Ἡ Ὑπακοή"
        )
        score = "papline-orthros-evlogitaria-short-private-draft"
        result = enrich_service_html(
            date(2026, 12, 13),
            "orthros",
            source,
            verified_digital_scores={score},
            unreviewed_digital_scores={score},
        )

        self.assertEqual(result.attachment_count, 1)
        self.assertIn(f'data-music-piece="{score}"', result.html)
        self.assertIn("Ἀναστάσιμα Εὐλογητάρια (σύντομα)", result.html)
        self.assertNotIn('data-music-piece="resurrectional-evlogitaria"', result.html)
        self.assertLess(result.html.rindex("Δόξα σοὶ ὁ Θεός"), result.html.index(score))
        self.assertLess(result.html.index(score), result.html.index("Ἡ Ὑπακοή"))

    def test_merged_sunday_anavathmoi_attach_as_one_piece_per_tone(self):
        source = (
            "Ήχος εβδομάδος γ΄.<br>"
            "Ἐν συνεχεία ψάλλονται τά Ἀναστάσιμα εὐλογητάρια.<br>"
            "Προκείμενον Ἦχος γ΄<br>"
        )
        score = "papline-ephesios-t3-anavathmoi-full-private-draft"
        result = enrich_service_html(
            date(2026, 12, 13),
            "orthros",
            source,
            verified_digital_scores={score},
            unreviewed_digital_scores={score},
        )

        self.assertEqual(result.attachment_count, 1)
        self.assertIn(f'data-music-piece="{score}"', result.html)
        self.assertIn("Οἱ Ἀναβαθμοί, ἀντίφωνα α΄–γ΄ σὲ ἕνα συνεχὲς κομμάτι", result.html)
        self.assertNotIn('data-music-piece="tone3-anavathmoi"', result.html)
        self.assertNotIn("papline-ephesios-t3-anavathmoi-06-private-draft", result.html)
        self.assertLess(result.html.index(score), result.html.index("Προκείμενον"))

    def test_merged_sunday_ainoi_attach_as_one_piece_per_tone(self):
        source = (
            "Ήχος εβδομάδος γ΄.<br>"
            "Στιχηρὰ Ἀναστάσιμα Ἦχος γ΄<br>"
            "Πᾶσα πνοὴ αἰνεσάτω τὸν Κύριον.<br>"
            "Σοὶ πρέπει ὕμνος τῶ Θεῷ.<br>"
            "Αἰνεῖτε αὐτὸν ἐν τυμπάνῳ καὶ χορῷ.<br>"
            "Σοὶ πρέπει ὕμνος τῶ Θεῷ.<br>"
            "ΔΟΞΑΣΤΙΚΟΝ ΕΩΘΙΝΟΝ"
        )
        score = "papline-ephesios-t3-ainoi-full-private-draft"
        result = enrich_service_html(
            date(2026, 12, 13),
            "orthros",
            source,
            verified_digital_scores={score},
            unreviewed_digital_scores={score},
        )

        self.assertEqual(result.attachment_count, 1)
        self.assertIn(f'data-music-piece="{score}"', result.html)
        self.assertIn("Πασαπνοάρια καὶ στιχηρὰ Ἀναστάσιμα σὲ ἕνα κομμάτι", result.html)
        self.assertNotIn('data-music-piece="tone3-ainoi"', result.html)
        self.assertNotIn("papline-ephesios-t3-ainoi-stich-private-draft", result.html)
        self.assertLess(result.html.index(score), result.html.index("ΔΟΞΑΣΤΙΚΟΝ"))

    def test_third_fourth_and_plagal_first_doxologies_use_digital_settings(self):
        for tone, score in (
            ("γ΄", "papline-dox-3-lambadarios-private-draft"),
            ("δ΄", "papline-dox-4-lambadarios-private-draft"),
            ("πλ. α΄", "papline-dox-5-lambadarios-private-draft"),
        ):
            with self.subTest(tone=tone):
                source = (
                    '<span class="melodos-audio-context">Μουσικό απόσπασμα Μεγάλης '
                    f'Δοξολογίας · Ἦχος {tone}</span><br>'
                    "Παράτεινον τὸ ἔλεός σου τοὶς γινώσκουσί σε.<br>"
                    "Σήμερον σωτηρία τῷ κόσμῳ γέγονεν."
                )
                result = enrich_service_html(
                    date(2026, 12, 13), "orthros", source, verified_digital_scores={score}
                )

                self.assertEqual(result.attachment_count, 1)
                self.assertIn(f'data-music-piece="{score}"', result.html)
                self.assertLess(result.html.index("αράτεινον"), result.html.index(score))
                self.assertLess(result.html.index(score), result.html.index("Σήμερον σωτηρία"))

    def test_sunday_doxology_rubric_without_selector_uses_its_named_tone(self):
        source = (
            "Ήχος εβδομάδος α΄.<br>"
            "η δοξολογία σήμερα ψάλλεται στην ήχο της ημέρας δηλαδή ήχο γ΄.<br>"
            "ΜΕΓΑΛΗ ΔΟΞΟΛΟΓΙΑ<br>"
            "Παράτεινον τὸ ἔλεός σου τοὶς γινώσκουσί σε.<br>"
            "Σήμερον σωτηρία τῷ κόσμῳ γέγονεν."
        )
        score = "papline-dox-3-lambadarios-private-draft"
        result = enrich_service_html(
            date(2026, 12, 13), "orthros", source, verified_digital_scores={score}
        )

        self.assertEqual(result.attachment_count, 1)
        self.assertIn(f'data-music-piece="{score}"', result.html)
        self.assertLess(result.html.index("αράτεινον"), result.html.index(score))
        self.assertLess(result.html.index(score), result.html.index("Σήμερον σωτηρία"))

    def test_sunday_doxology_falls_back_to_the_weekly_tone(self):
        source = (
            "Ήχος εβδομάδος γ΄.<br>"
            "ΜΕΓΑΛΗ ΔΟΞΟΛΟΓΙΑ<br>"
            "Παράτεινον τὸ ἔλεός σου τοὶς γινώσκουσί σε.<br>"
            "Σήμερον σωτηρία τῷ κόσμῳ γέγονεν."
        )
        score = "papline-dox-3-lambadarios-private-draft"
        result = enrich_service_html(
            date(2026, 12, 13), "orthros", source, verified_digital_scores={score}
        )
        weekday = enrich_service_html(
            date(2026, 12, 14), "orthros", source, verified_digital_scores={score}
        )

        self.assertEqual(result.attachment_count, 1)
        self.assertIn(f'data-music-piece="{score}"', result.html)
        self.assertEqual(weekday.attachment_count, 0)
        self.assertNotIn(score, weekday.html)

    def test_psalm_50_prefers_the_digital_karamanis_setting(self):
        source = (
            "Οι Χοροί, ψάλλουν σε ήχο β΄ τον Ν΄ Ψαλμόν, κατ’ αντιφωνίαν<br>"
            "Ἐλέησόν με, ὁ Θεός.<br>"
            "Τότε ἀνοίσουσιν ἐπὶ τὸ θυσιαστήριόν σου μόσχους.<br>"
            "Δόξα Πατρί"
        )
        score = "papline-orthros-psalm-50-private-draft"
        result = enrich_service_html(
            date(2026, 12, 13),
            "orthros",
            source,
            verified_digital_scores={score},
            unreviewed_digital_scores={score},
        )

        self.assertEqual(result.attachment_count, 1)
        self.assertIn(f'data-music-piece="{score}"', result.html)
        self.assertIn("Πεντηκοστὸς Ψαλμός (Ν΄)", result.html)
        self.assertNotIn('data-music-piece="psalm-50-tone2"', result.html)
        self.assertLess(result.html.index("μόσχους"), result.html.index(score))
        self.assertLess(result.html.index(score), result.html.index("Δόξα Πατρί"))

    def test_weekday_prokeimenon_does_not_receive_sunday_anavathmoi(self):
        source = "Ήχος εβδομάδος Βαρύς.<br>Προκείμενον Ἦχος βαρύς<br>Καθημερινός Όρθρος"
        result = enrich_service_html(date(2026, 9, 22), "orthros", source)

        self.assertNotIn('data-music-piece="tone7-anavathmoi"', result.html)

    def test_tone_fourth_first_antiphon_is_attached_for_the_feast_day_orthros(self):
        source = (
            "Ἀναβαθμοί τὸ α΄ Ἀντίφωνον τοῦ δ΄ Ἤχου<br>"
            "Ἐκ νεότητός μου πολλὰ πολεμεῖ με πάθη.<br>"
            "Οἱ μισοῦντες Σιών, αἰσχύνθητε ἀπὸ τοῦ Κυρίου.<br>"
            "Ἁγίῳ Πνεύματι, ἀναβλύζει τὰ τῆς χάριτος ῥεῖθρα, "
            "ἀρδεύοντα ἅπασαν τὴν κτίσιν, πρὸς ζωογονίαν.<br>"
            "Προκείμενον Ἦχος δ΄"
        )
        result = enrich_service_html(date(2026, 9, 8), "orthros", source)

        self.assertEqual(result.attachment_count, 1)
        self.assertIn('data-music-piece="tone4-anavathmoi-first-antiphon"', result.html)
        self.assertIn("Ἀναβαθμοί · α΄ Ἀντίφωνον δ΄ ἤχου", result.html)
        self.assertIn("music/ioannis-protopsaltis-1905/tone4-anavathmoi-first-antiphon/1.png", result.html)
        self.assertLess(result.html.index("ζωογονίαν"), result.html.index("tone4-anavathmoi-first-antiphon"))
        self.assertLess(result.html.index("tone4-anavathmoi-first-antiphon"), result.html.index("Προκείμενον"))

    def test_tone_fourth_first_antiphon_prefers_the_digital_score(self):
        source = (
            "Ἀναβαθμοί τὸ α΄ Ἀντίφωνον τοῦ δ΄ Ἤχου<br>"
            "Ἐκ νεότητός μου πολλὰ πολεμεῖ με πάθη.<br>"
            "Οἱ μισοῦντες Σιών, αἰσχύνθητε ἀπὸ τοῦ Κυρίου.<br>"
            "Ἁγίῳ Πνεύματι, ἀναβλύζει τὰ τῆς χάριτος ῥεῖθρα, "
            "ἀρδεύοντα ἅπασαν τὴν κτίσιν, πρὸς ζωογονίαν.<br>"
            "Προκείμενον Ἦχος δ΄"
        )
        score_id = "papline-t4-anavathmoi-first-antiphon-private-draft"
        result = enrich_service_html(
            date(2026, 9, 8),
            "orthros",
            source,
            verified_digital_scores={score_id},
            unreviewed_digital_scores={score_id},
        )

        self.assertEqual(result.attachment_count, 1)
        self.assertNotIn('data-music-piece="tone4-anavathmoi-first-antiphon"', result.html)
        self.assertIn(f'data-music-piece="{score_id}"', result.html)
        self.assertIn("Ἀναβαθμοί · α΄ Ἀντίφωνον δ΄ ἤχου · Ἐκ νεότητός μου (ψηφιακή)", result.html)
        self.assertIn("αυτόματη μεταγραφή, δεν έχει ελεγχθεί από ψάλτη", result.html)
        self.assertIn(f"digital-scores/{score_id}/", result.html)
        self.assertLess(result.html.index("ζωογονίαν"), result.html.index(score_id))
        self.assertLess(result.html.index(score_id), result.html.index("Προκείμενον"))

    def test_psalm_50_uses_the_pandekti_after_its_final_verse(self):
        source = (
            "Οι Χοροί, ψάλλουν σε ήχο β΄ τον Ν΄ Ψαλμόν, κατ’ αντιφωνίαν<br>"
            "Ἐλέησόν με, ὁ Θεός, κατὰ τὸ μέγα ἔλεός σου.<br>"
            "Τότε ἀνοίσουσιν ἐπὶ τὸ θυσιαστήριόν σου μόσχους.<br>"
            "Δόξα Πατρί"
        )
        result = enrich_service_html(date(2026, 9, 13), "orthros", source)

        self.assertEqual(result.attachment_count, 1)
        self.assertIn('data-music-piece="psalm-50-tone2"', result.html)
        self.assertIn("music/pandekti-orthrou-1851/psalm-50-tone2/1.png", result.html)
        self.assertIn("Μουσικὴ Πανδέκτη · Τόμος Β΄", result.html)
        self.assertLess(result.html.index("μόσχους"), result.html.index("psalm-50-tone2"))
        self.assertLess(result.html.index("psalm-50-tone2"), result.html.index("Δόξα Πατρί"))

    def test_ypereulogimeni_uses_its_fixed_second_tone_setting(self):
        source = (
            "Υπερευλογημένη ψάλλεται πάντοτε σε ήχο β΄.<br>"
            "Υπερευλογημένη υπάρχεις, Θεοτόκε Παρθένε.<br>"
            "Εὐλογητὸς Χριστὸς ὁ Θεὸς ἡμῶν, ὁ οὕτως εὐδοκήσας, δόξα σοι.<br>"
            "Δόξα σοι τῷ δείξαντι τὸ φῶς."
        )
        result = enrich_service_html(date(2026, 9, 16), "orthros", source)

        self.assertEqual(result.attachment_count, 1)
        self.assertIn('data-music-piece="ypereulogimeni-tone2"', result.html)
        self.assertIn("music/ypereulogimeni-tone2-pemptousia/ypereulogimeni-tone2/1.png", result.html)

    def test_cross_katavasies_are_inserted_before_timiotera_and_ninth_ode(self):
        source = (
            "Καταβασίες τῆς Ὑψώσεως τοῦ Τιμίου Σταυροῦ<br>"
            "Σταυρὸν χαράξας Μωσῆς.<br>"
            "ἣν πᾶσαι αἱ Δυνάμεις, τῶν οὐρανῶν μεγαλύνουσι.<br>"
            "Καὶ ψάλλεται ἡ Τιμιωτέρα στον ίδιο ήχο των καταβασιών.<br>"
            "Τὴν Τιμιωτέραν τῶν Χερουβείμ.<br>"
            "Κατόπιν ψάλλεται ἡ θ΄ Ωδή των καταβασιών<br>"
            "Ὠδὴ θ΄. Ἦχος πλ. δ΄<br>"
            "Μετὰ τὴν καταβασίαν τῆς θ΄ ᾠδῆς"
        )
        result = enrich_service_html(date(2026, 9, 13), "orthros", source)

        self.assertEqual(result.attachment_count, 1)
        self.assertIn('data-music-piece="cross-katavasies"', result.html)
        self.assertIn(
            "music/ioannis-protopsaltis-eirmologion-1903/cross-katavasies/1.png",
            result.html,
        )
        self.assertIn("Σύντομες Καταβασίαι", result.html)
        self.assertIn("Εἱρμολόγιον Καταβασιῶν Ἰωάννου Πρωτοψάλτου", result.html)
        self.assertLess(result.html.index("cross-katavasies"), result.html.index("Καὶ ψάλλεται"))
        self.assertLess(result.html.index("cross-katavasies"), result.html.index("Ὠδὴ θ΄"))

    def test_tone_fourth_theotokos_katavasies_precede_timiotera(self):
        refrain = "Τὴν ὄντως Θεοτόκον, σὲ μεγαλύνομεν.<br>"
        source = (
            "Καταβασίες Τῆς Θεοτόκου<br>Ἦχος δ΄.<br>"
            "Ἀνοίξω τὸ στόμα μου, καὶ πληρωθήσεται Πνεύματος.<br>"
            "Τὴν Θεοτόκον καὶ Μητέρα τοῦ Φωτός, ἐν ὕμνοις τιμῶντες μεγαλύνωμεν.<br>"
            "Καὶ ψάλλεται ἡ Τιμιωτέρα στον ίδιο ήχο των καταβασιών.<br>"
            "Ἦχος δ΄<br>" + refrain * 6 +
            "Κατόπιν ψάλλεται ἡ θ΄ Ωδή των καταβασιών"
        )
        result = enrich_service_html(date(2026, 9, 26), "orthros", source)
        self.assertEqual(result.attachment_count, 2)
        self.assertIn('data-music-piece="theotokos-katavasies-tone4"', result.html)
        self.assertIn('data-music-piece="tone4-timiotera"', result.html)
        self.assertNotIn('data-music-piece="plagal4-timiotera"', result.html)
        self.assertIn("music/ioannis-protopsaltis-eirmologion-1903/theotokos-katavasies-tone4/1.png", result.html)
        self.assertLess(result.html.index("theotokos-katavasies-tone4"), result.html.index("Τὴν Θεοτόκον"))
        self.assertLess(result.html.index("theotokos-katavasies-tone4"), result.html.index("θ΄ Ωδή"))

    def test_cross_katavasies_precede_the_feast_ninth_ode_when_timiotera_is_omitted(self):
        source = (
            "Καταβασίες τῆς Ὑψώσεως τοῦ Τιμίου Σταυροῦ<br>"
            "Σταυρὸν χαράξας Μωσῆς.<br>"
            "Ἡ Τιμιωτέρα δεν στιχολογεῖται αλλά ψάλλομε την θ΄ Ωδή "
            "των κανόνων της εορτής στον ήχο τους.<br>"
            "Ὠδὴ θ΄. Ἦχος πλ. δ΄"
        )
        result = enrich_service_html(date(2026, 9, 8), "orthros", source)

        self.assertEqual(result.attachment_count, 1)
        self.assertLess(result.html.index("cross-katavasies"), result.html.index("Ἡ Τιμιωτέρα"))
        self.assertLess(result.html.index("cross-katavasies"), result.html.index("Ὠδὴ θ΄"))

    def test_short_first_eirmos_set_is_left_to_the_printed_scan(self):
        # The Palm-Sunday (Βαΐων) set's first eirmos «Ὤφθησαν» is a single
        # word.  A phrase that short cannot safely identify the feast, so the
        # generator leaves the set out and the printed scan stays.
        score_ids = [
            "papline-kat-vaion-s-α-private-draft",
            "papline-kat-vaion-s-γ-private-draft",
            "papline-kat-vaion-s-δ-private-draft",
            "papline-kat-vaion-s-ε-private-draft",
            "papline-kat-vaion-s-ς-private-draft",
            "papline-kat-vaion-s-ζ-private-draft",
            "papline-kat-vaion-s-η-private-draft",
            "papline-kat-vaion-s-θ-private-draft",
        ]
        source = (
            "Καταβασίες<br>"
            "Ὤφθησαν.<br>"
            "Τὴν Θεοτόκον καὶ Μητέρα τοῦ Φωτός, ἐν ὕμνοις τιμῶντες μεγαλύνωμεν.<br>"
            "Κατόπιν ψάλλεται ἡ θ΄ Ωδή των καταβασιών"
        )
        result = enrich_service_html(
            date(2027, 4, 18),
            "orthros",
            source,
            verified_digital_scores=set(score_ids),
        )

        self.assertEqual(result.attachment_count, 0)
        for score_id in score_ids:
            self.assertNotIn(score_id, result.html)

    def test_christmas_eirmos_katavasies_attach_on_an_ordinary_day_before_advent_sunday(self):
        # Owner, 21/11/2026: from the feast of the Entry (21/11) the ordinary
        # Theotokos katavasies are replaced by the Christmas-canon eirmoi
        # («Χριστὸς γεννᾶται, δοξάσατε») on every day up to (but not
        # including) the Sunday before Christmas, which has its own set
        # (see test_sunday_before_christmas_digital_katavasies_use_the_first_eirmos_in_ode_order).
        # Owner, 21/11/2026: the katavasies all together, one player, not one per ode
        # (same policy as the eisp set, test_short_theotokos_digital_katavasies_join_the_scan_in_ode_order).
        score_ids = ["papline-kat-eis-s-all-private-draft"]
        source = (
            "Καταβασίες Καταβασίες τῆς Χριστοῦ Γεννήσεως<br>"
            "Χριστὸς γεννᾶται, δοξάσατε.<br>"
            "Τῷ πρὸ τῶν αἰώνων, ἐκ Πατρὸς γεννηθέντι.<br>"
            "Ῥάβδος ἐκ τῆς ῥίζης Ἰεσσαί.<br>"
            "Θεὸς ὢν εἰρήνης, Πατὴρ οἰκτιρμῶν.<br>"
            "Σπλάγχνων Ἰωνᾶν, ἔμβρυον ἀπήμεσεν.<br>"
            "Οἱ Παῖδες εὐσεβείᾳ συντραφέντες.<br>"
            "Θαύματος ὑπερφυοῦς ἡ δροσοβόλος.<br>"
            "Τὴν Θεοτόκον καὶ Μητέρα τοῦ Φωτός, ἐν ὕμνοις τιμῶντες μεγαλύνωμεν.<br>"
            "Κατόπιν ψάλλεται ἡ θ΄ Ωδή των καταβασιών"
        )
        result = enrich_service_html(
            date(2026, 11, 22),
            "orthros",
            source,
            verified_digital_scores=set(score_ids),
        )

        self.assertEqual(result.attachment_count, 1)
        for score_id in score_ids:
            self.assertEqual(result.html.count(f'data-music-piece="{score_id}"'), 1)
            self.assertLess(
                result.html.index(f'data-music-piece="{score_id}"'),
                result.html.index("Τὴν Θεοτόκον καὶ Μητέρα τοῦ Φωτός"),
            )

    def test_sunday_before_christmas_digital_katavasies_use_the_first_eirmos_in_ode_order(self):
        score_ids = [
            "papline-kat-kyrpx-s-1-private-draft",
            "papline-kat-kyrpx-s-3-private-draft",
            "papline-kat-kyrpx-s-4-private-draft",
            "papline-kat-kyrpx-s-6-private-draft",
            "papline-kat-kyrpx-s-7-private-draft",
            "papline-kat-kyrpx-s-8-private-draft",
            "papline-kat-kyrpx-s-9-private-draft",
        ]
        source = (
            "Καταβασίες<br>"
            "Χριστὸς ἐν πόλει Βηθλεὲμ βρεφουργεῖται.<br>"
            "Ὑψιμέδων ἄναρχε εὐμενὲς Λόγε.<br>"
            "Ἀκηκοὼς ὁ προφήτης, Χριστέ, τὴν ἀκοήν σου.<br>"
            "Εἰς βυθὸν ἀπωλείας ἡ ταλαίπωρος φύσις.<br>"
            "Ὡς οἱ παῖδες πάλαι σοι κράζομεν, Λόγε.<br>"
            "Νεουργὲ τοῦ σύμπαντος κόσμου καὶ σῶστα.<br>"
            "Χαίροις, πάναγνε θεοδέγμον Μαρία.<br>"
            "Τὴν Θεοτόκον καὶ Μητέρα τοῦ Φωτός, ἐν ὕμνοις τιμῶντες μεγαλύνωμεν.<br>"
            "Κατόπιν ψάλλεται ἡ θ΄ Ωδή των καταβασιών"
        )
        result = enrich_service_html(
            date(2026, 12, 20),
            "orthros",
            source,
            verified_digital_scores=set(score_ids),
        )

        self.assertEqual(result.attachment_count, len(score_ids))
        positions = [
            result.html.index(f'data-music-piece="{score_id}"') for score_id in score_ids
        ]
        self.assertEqual(positions, sorted(positions))
        for score_id in score_ids:
            self.assertEqual(result.html.count(f'data-music-piece="{score_id}"'), 1)
        self.assertLess(
            max(positions),
            result.html.index("Τὴν Θεοτόκον καὶ Μητέρα τοῦ Φωτός"),
        )

        without_incipit = source.replace(
            "Χριστὸς ἐν πόλει Βηθλεὲμ βρεφουργεῖται.<br>", ""
        )
        none = enrich_service_html(
            date(2026, 12, 20),
            "orthros",
            without_incipit,
            verified_digital_scores=set(score_ids),
        )
        for score_id in score_ids:
            self.assertNotIn(score_id, none.html)

        unverified = enrich_service_html(date(2026, 12, 20), "orthros", source)
        for score_id in score_ids:
            self.assertNotIn(score_id, unverified.html)

    def test_short_theotokos_digital_katavasies_join_the_scan_in_ode_order(self):
        # Owner, 13/11/2026: the katavasies all together, one player, not one per ode.
        score_ids = ["papline-kat-eisp-s-all-private-draft"]
        refrain = "Τὴν ὄντως Θεοτόκον, σὲ μεγαλύνομεν.<br>"
        source = (
            "Καταβασίες Τῆς Θεοτόκου<br>Ἦχος δ΄.<br>"
            "Ἀνοίξω τὸ στόμα μου, καὶ πληρωθήσεται Πνεύματος.<br>"
            "Τοὺς σοὺς ὑμνολόγους, Θεοτόκε.<br>"
            "Τὴν ἀνεξιχνίαστον θείαν βουλήν.<br>"
            "Ἐξέστη τὰ σύμπαντα.<br>"
            "Τὴν θείαν ταύτην.<br>"
            "Οὐκ ἐλάτρευσαν τῇ κτίσει.<br>"
            "Παῖδας εὐαγεῖς ἐν τῇ καμίνῳ.<br>"
            "Ἅπας γηγενής σκιρτάτω τῷ πνεύματι.<br>"
            "Τὴν Θεοτόκον καὶ Μητέρα τοῦ Φωτός, ἐν ὕμνοις τιμῶντες μεγαλύνωμεν.<br>"
            "Καὶ ψάλλεται ἡ Τιμιωτέρα στον ίδιο ήχο των καταβασιών.<br>"
            "Ἦχος δ΄<br>" + refrain * 6 +
            "Κατόπιν ψάλλεται ἡ θ΄ Ωδή των καταβασιών"
        )
        result = enrich_service_html(
            date(2026, 9, 26),
            "orthros",
            source,
            verified_digital_scores=set(score_ids),
        )

        self.assertIn('data-music-piece="theotokos-katavasies-tone4"', result.html)
        positions = [
            result.html.index(f'data-music-piece="{score_id}"') for score_id in score_ids
        ]
        self.assertEqual(positions, sorted(positions))
        for score_id in score_ids:
            self.assertEqual(result.html.count(f'data-music-piece="{score_id}"'), 1)
        self.assertLess(
            max(positions),
            result.html.index("Τὴν Θεοτόκον καὶ Μητέρα τοῦ Φωτός"),
        )
        self.assertLess(max(positions), result.html.index("θ΄ Ωδή"))

        without = enrich_service_html(date(2026, 9, 26), "orthros", source)
        self.assertEqual(without.attachment_count, 2)
        for score_id in score_ids:
            self.assertNotIn(score_id, without.html)

        christmas = enrich_service_html(
            date(2026, 11, 21),
            "orthros",
            source.replace(
                "Ἀνοίξω τὸ στόμα μου, καὶ πληρωθήσεται Πνεύματος.<br>",
                "Χριστὸς γεννᾶται, δοξάσατε.<br>"
                "Ἀνοίξω τὸ στόμα μου, καὶ πληρωθήσεται Πνεύματος.<br>",
            ),
            verified_digital_scores=set(score_ids),
        )
        for score_id in score_ids:
            self.assertNotIn(score_id, christmas.html)

    def test_generated_theophany_katavasies_use_the_first_eirmos_in_ode_order(self):
        project_root = Path(__file__).resolve().parents[1]
        entries = json.loads(
            (project_root / "src" / "data" / "katavasies.json").read_text(encoding="utf-8")
        )
        theophany = [entry for entry in entries if entry["set"] == "theofp"]
        # «Νέους εὐσεβεῖς» has only two words, so the generator leaves it to
        # the printed scan.
        self.assertNotIn("ζ", [entry["ode"] for entry in theophany])
        score_ids = [entry["id"] for entry in theophany]
        source = (
            "Καταβασίες<br>"
            + "".join(f"{entry['incipit']}.<br>" for entry in theophany)
            + "Τὴν Θεοτόκον καὶ Μητέρα τοῦ Φωτός, ἐν ὕμνοις τιμῶντες μεγαλύνωμεν.<br>"
            "Κατόπιν ψάλλεται ἡ θ΄ Ωδή των καταβασιών"
        )
        result = enrich_service_html(
            date(2026, 1, 6),
            "orthros",
            source,
            verified_digital_scores=set(score_ids),
        )

        self.assertEqual(result.attachment_count, len(score_ids))
        positions = [
            result.html.index(f'data-music-piece="{score_id}"') for score_id in score_ids
        ]
        self.assertEqual(positions, sorted(positions))
        for score_id in score_ids:
            self.assertEqual(result.html.count(f'data-music-piece="{score_id}"'), 1)
        self.assertLess(
            max(positions),
            result.html.index("Τὴν Θεοτόκον καὶ Μητέρα τοῦ Φωτός"),
        )

        without_incipit = enrich_service_html(
            date(2026, 1, 6),
            "orthros",
            source.replace(f"{theophany[0]['first_incipit']}.<br>", ""),
            verified_digital_scores=set(score_ids),
        )
        for score_id in score_ids:
            self.assertNotIn(score_id, without_incipit.html)

        unverified = enrich_service_html(date(2026, 1, 6), "orthros", source)
        for score_id in score_ids:
            self.assertNotIn(score_id, unverified.html)

    def test_real_katavasia_pages_attach_only_the_eisp_set_on_2026_11_08(self):
        project_root = Path(__file__).resolve().parents[1]
        localfix = project_root / "localfix"
        if not localfix.is_dir():
            self.skipTest("localfix cached Melodos pages are not installed")
        catalogue_ids = {
            score["id"]
            for score in json.loads(
                (project_root / "src" / "data" / "digital_scores.json").read_text(
                    encoding="utf-8"
                )
            )["scores"]
        }
        expected_1108 = [
            "papline-kat-eisp-s-1-private-draft",
            "papline-kat-eisp-s-3-private-draft",
            "papline-kat-eisp-s-4-private-draft",
            "papline-kat-eisp-s-5-private-draft",
            "papline-kat-eisp-s-6-private-draft",
            "papline-kat-eisp-s-7-private-draft",
            "papline-kat-eisp-s-8-private-draft",
            "papline-kat-eisp-s-9-private-draft",
        ]
        for day in range(8, 13):
            pages = sorted(localfix.glob(f"2026-11-{day:02d}-orthros-*.html"))
            if not pages:
                self.skipTest(f"no cached Melodos page for 2026-11-{day:02d}")
            result = enrich_service_html(
                date(2026, 11, day),
                "orthros",
                pages[0].read_text(encoding="utf-8"),
                verified_digital_scores=catalogue_ids,
            )
            attached = re.findall(
                r'data-music-piece="(papline-kat-[^"]+)"', result.html
            )
            if day == 8:
                self.assertEqual(attached, expected_1108)
                self.assertEqual(len(attached), len(set(attached)))
            else:
                self.assertEqual(attached, [])

    def test_short_incipits_in_unrelated_text_attach_no_katavasia(self):
        project_root = Path(__file__).resolve().parents[1]
        catalogue_ids = {
            score["id"]
            for score in json.loads(
                (project_root / "src" / "data" / "digital_scores.json").read_text(
                    encoding="utf-8"
                )
            )["scores"]
        }
        source = (
            "Καταβασίες<br>"
            "Ἴδετε ἴδετε ὅτι ἐγώ εἰμι ὁ Θεός.<br>"
            "Θεὸς Κύριος καὶ ἐπέφανεν ἡμῖν.<br>"
            "Στερέωσον τὴν καρδίαν μου ἐν σοί.<br>"
            "Τὴν Θεοτόκον καὶ Μητέρα τοῦ Φωτός, ἐν ὕμνοις τιμῶντες μεγαλύνωμεν.<br>"
            "Κατόπιν ψάλλεται ἡ θ΄ Ωδή των καταβασιών"
        )
        result = enrich_service_html(
            date(2026, 11, 8),
            "orthros",
            source,
            verified_digital_scores=catalogue_ids,
        )
        attached = re.findall(r'data-music-piece="(papline-kat-[^"]+)"', result.html)
        self.assertEqual(attached, [])
        self.assertEqual(result.attachment_count, 0)

    def test_litourgia_gets_pandekti_eisodikon_and_trisagion(self):
        source = (
            "Δεῦτε προσκυνήσωμεν καὶ προσπέσωμεν Χριστῷ.<br>"
            + ("Ἅγιος ὁ Θεός, ἅγιος ἰσχυρός, ἅγιος ἀθάνατος, ἐλέησον ἡμᾶς.<br>" * 3)
            + "Δύναμις.<br>"
            + "Ἅγιος ὁ Θεός, ἅγιος ἰσχυρός, ἅγιος ἀθάνατος, ἐλέησον ἡμᾶς.<br>"
            + "Πρόσχωμεν."
        )
        result = enrich_service_html(date(2026, 9, 8), "litourgia", source)

        self.assertEqual(result.attachment_count, 2)
        self.assertIn('data-music-piece="litourgia-eisodikon-pandekti"', result.html)
        self.assertIn('data-music-piece="litourgia-trisagion-argon-pandekti"', result.html)
        self.assertIn("music/pandekti-litourgia-1851/litourgia-eisodikon-pandekti/1.png", result.html)
        self.assertIn("music/pandekti-litourgia-1851/litourgia-trisagion-argon-pandekti/1.png", result.html)
        self.assertIn("music/pandekti-litourgia-1851/litourgia-trisagion-argon-pandekti/3.png", result.html)
        self.assertLess(result.html.index("litourgia-trisagion-argon-pandekti"), result.html.index("Δύναμις"))

    def test_antiphon_scores_follow_the_completed_first_and_second_antiphons(self):
        tais = "Ταῖς πρεσβείαις τῆς Θεοτόκου, Σῶτερ, σῶσον ἡμᾶς."
        soson = "Σῶσον ἡμᾶς Υἱὲ Θεοῦ, ὁ ἀναστὰς ἐκ νεκρῶν ψάλλοντάς σοι, Ἀλληλούϊα."
        source = (
            "Στίχ. α΄. Εὐλόγει ἡ ψυχή μου, τὸν Κύριον.<br>"
            + tais
            + "<br>Στίχ. β΄. Εὐλόγει, ἡ ψυχή μου, τὸν Κύριον καὶ μὴ ἐπιλανθάνου πάσας τὰς ἀνταποδόσεις αὐτοῦ.<br>"
            + tais
            + "<br>Στίχ. γ΄. Κύριος ἐν τῷ οὐρανῷ ἡτοίμασε τὸν θρόνον αὐτοῦ, καὶ ἡ βασιλεία αὐτοῦ πάντων δεσπόζει.<br>"
            + tais
            + "<br>Δόξα... Καὶ νῦν...<br>"
            + tais
            + "<br>Στίχ. α΄. Αἴνει ἡ ψυχή μου, τὸν Κύριον.<br>"
            + soson
            + "<br>Στίχ. β΄. Μακάριος οὗ ὁ Θεὸς Ἰακὼβ βοηθὸς αὐτοῦ, ἡ ἐλπὶς αὐτοῦ ἐπὶ Κύριον τὸν Θεὸν αὐτοῦ.<br>"
            + soson
            + "<br>Στίχ. γ΄. Βασιλεύσει Κύριος εἰς τὸν αἰῶνα, ὁ Θεός σου, Σιών, εἰς γενεὰν καὶ γενεάν.<br>"
            + soson
            + "<br>Δόξα... Καὶ νῦν...<br>Ἀκολουθεῖ τὸ Ὁ Μονογενής"
        )

        result = enrich_service_html(date(2026, 9, 27), "litourgia", source)

        self.assertEqual(result.attachment_count, 2)
        self.assertEqual(result.html.count('data-music-piece="litourgia-tais-presveiais-pandekti"'), 1)
        self.assertEqual(result.html.count('data-music-piece="litourgia-soson-yie-pandekti"'), 1)
        self.assertLess(
            result.html.rindex(tais),
            result.html.index('data-music-piece="litourgia-tais-presveiais-pandekti"'),
        )
        self.assertLess(
            result.html.index('data-music-piece="litourgia-soson-yie-pandekti"'),
            result.html.index("Ἀκολουθεῖ"),
        )

        weekday_result = enrich_service_html(date(2026, 9, 30), "litourgia", source)
        self.assertEqual(weekday_result.attachment_count, 2)
        self.assertIn('data-music-piece="litourgia-tais-presveiais-pandekti"', weekday_result.html)
        self.assertIn('data-music-piece="litourgia-soson-yie-pandekti"', weekday_result.html)

    def test_weekday_antiphons_get_the_same_two_score_insertions(self):
        source = (
            "Στίχ. α΄. Ἀγαθὸν τὸ ἐξομολογεῖσθαι τῷ Κυρίῳ.<br>"
            "Ταῖς πρεσβείαις τῆς Θεοτόκου, Σῶτερ, σῶσον ἡμᾶς.<br>"
            "Στίχ. β΄. Τοῦ ἀναγγέλλειν τὸ πρωῒ τὸ ἔλεός σου.<br>"
            "Ταῖς πρεσβείαις τῆς Θεοτόκου...<br>"
            "Στίχ. γ΄. Ὅτι εὐθὺς Κύριος ὁ Θεὸς ἡμῶν.<br>"
            "Ταῖς πρεσβείαις τῆς Θεοτόκου...<br>Δόξα... Καὶ νῦν...<br>"
            "Ταῖς πρεσβείαις τῆς Θεοτόκου...<br>"
            "Πρεσβείαις τῶν ἁγίων σου, σῶσον ἡμᾶς, Κύριε.<br>"
            "Πρεσβείαις τῶν ἁγίων σου, σῶσον ἡμᾶς, Κύριε.<br>"
            "Καὶ νῦν...<br>"
            "Ὁ Μονογενὴς Υἱὸς καὶ Λόγος τοῦ Θεοῦ"
        )

        result = enrich_service_html(date(2026, 9, 30), "litourgia", source)

        self.assertEqual(result.attachment_count, 3)
        self.assertEqual(result.html.count('data-music-piece="litourgia-tais-presveiais-pandekti"'), 1)
        self.assertEqual(result.html.count('data-music-piece="litourgia-soson-yie-pandekti"'), 1)
        self.assertLess(
            result.html.index('data-music-piece="litourgia-soson-yie-pandekti"'),
            result.html.index("Ὁ Μονογενὴς"),
        )

    def test_theotokos_feast_adds_fourth_tone_liturgy_music(self):
        note = (
            "Σύμφωνα με το άγραφο Τυπικό της Μεγάλης του Χριστου Εκκλησίας, "
            "το Χερουβικό, τα Λειτουργικά και το Κοινωνικό σήμερα, "
            "Θεομητορική εορτή, ψάλλονται σε ήχο δ΄ άγια.<br>"
        )
        source = (
            note
            + "Οἱ τὰ Χερουβεὶμ μυστικῶς εἰκονίζοντες, καὶ τῇ ζωοποιῷ "
            "Τριάδι τὸν τρισάγιον ὕμνον προσᾴδοντες.<br>"
            + "Ἅγιος, ἅγιος, ἅγιος Κύριος Σαβαώθ· πλήρης ὁ οὐρανὸς καὶ ἡ γῆ "
            + "τῆς δόξης σου, ὡσαννὰ ἐν τοῖς ὑψίστοις. Εὐλογημένος ὁ ἐρχόμενος "
            + "ἐν ὀνόματι Κυρίου. Ὡσαννὰ ὁ ἐν τοῖς ὑψίστοις.<br>"
            + "Ποτήριον σωτηρίου λήψομαι, καὶ τὸ ὄνομα Κυρίου ἐπικαλέσομαι.<br>"
        )
        result = enrich_service_html(date(2026, 9, 8), "litourgia", source)

        self.assertEqual(result.attachment_count, 3)
        self.assertIn('data-music-piece="litourgia-cherouvikon-pandekti"', result.html)
        self.assertIn('data-music-piece="litourgia-koinonikon-pandekti"', result.html)
        self.assertIn('data-music-piece="litourgia-axion-tone4-pandekti"', result.html)
        self.assertIn("music/pandekti-litourgia-1851/litourgia-cherouvikon-pandekti/1.png", result.html)
        self.assertIn("music/pandekti-litourgia-1851/litourgia-koinonikon-pandekti/1.png", result.html)

    def test_september_ninth_orthros_uses_fixed_feast_excerpts(self):
        source = (
            "Ἀπολυτίκιον των Γενεθλίων<br>"
            "Ἡ γέννησίς σου Θεοτόκε, χαρὰν ἐμήνυσε πάσῃ τῇ οἰκουμένῃ· "
            "καὶ καταργήσας τὸν θάνατον, ἐδωρήσατο ἡμῖν ζωὴν τὴν αἰώνιον.<br>"
            "Σήμερον ἡ πανάμωμος Ἁγνὴ προῆλθεν ἐκ τῆς στείρας· "
            "Ἡμεῖς δὲ δοξολογοῦντες βοῶμεν· Δόξα ἐν ὑψίστοις Θεῷ, "
            "καὶ ἐπὶ γῆς εἰρήνη, ἐν ἀνθρώποις εὐδοκία.<br>"
        )
        result = enrich_service_html(date(2026, 9, 9), "orthros", source)

        self.assertEqual(result.attachment_count, 2)
        self.assertIn('data-music-piece="kypseli-08-apolytikion"', result.html)
        self.assertIn('data-music-piece="kypseli-09-doxastikon"', result.html)
        self.assertNotIn('data-music-piece="kypseli-08-doxastikon"', result.html)
        self.assertLess(
            result.html.index("kypseli-08-apolytikion"),
            result.html.index("kypseli-09-doxastikon"),
        )

    def test_september_ninth_liturgy_uses_the_day_tone_and_previous_feast_text(self):
        note = (
            "Σύμφωνα με το άγραφο Τυπικό της Μεγάλης του Χριστου Εκκλησίας, "
            "το Χερουβικό, τα Λειτουργικά και το Κοινωνικό σήμερα, απλή Τετάρτη, "
            "ψάλλονται σε ήχο δ΄ άγια.<br>"
        )
        source = (
            note
            + "Ἡ γέννησίς σου Θεοτόκε, χαρὰν ἐμήνυσε πάσῃ τῇ οἰκουμένῃ· "
            + "καὶ καταργήσας τὸν θάνατον, ἐδωρήσατο ἡμῖν ζωὴν τὴν αἰώνιον.<br>"
            + "Ἰωακεὶμ καὶ Ἄννα ὀνειδισμοῦ ἀτεκνίας, καὶ Ἀδὰμ καὶ Εὔα, "
            + "Ἡ στεῖρα τίκτει τὴν Θεοτόκον, καὶ τροφὸν τῆς ζωῆς ἡμῶν.<br>"
            + "Οἱ τὰ Χερουβεὶμ μυστικῶς εἰκονίζοντες.<br>"
        )
        result = enrich_service_html(date(2026, 9, 9), "litourgia", source)

        self.assertIn('data-music-piece="kypseli-08-apolytikion"', result.html)
        self.assertIn('data-music-piece="kypseli-08-kontakion"', result.html)
        self.assertIn('data-music-piece="litourgia-cherouvikon-pandekti"', result.html)

    def test_litourgia_axion_is_one_excerpt_after_the_full_sanctus(self):
        note = (
            "Σύμφωνα με το άγραφο Τυπικό της Μεγάλης του Χριστου Εκκλησίας, "
            "το Χερουβικό, τα Λειτουργικά και το Κοινωνικό σήμερα, "
            "Θεομητορική εορτή, ψάλλονται σε ήχο δ΄ άγια.<br>"
        )
        sanctus = (
            "Ἅγιος, ἅγιος, ἅγιος Κύριος Σαβαώθ· πλήρης ὁ οὐρανὸς καὶ ἡ γῆ "
            "τῆς δόξης σου, ὡσαννὰ ἐν τοῖς ὑψίστοις. Εὐλογημένος ὁ ἐρχόμενος "
            "ἐν ὀνόματι Κυρίου. Ὡσαννὰ ὁ ἐν τοῖς ὑψίστοις."
        )
        result = enrich_service_html(
            date(2026, 9, 8),
            "litourgia",
            note + "Ἔλεον εἰρήνης, θυσίαν αἰνέσεως.<br>" + sanctus + "<br>Σὲ ὑμνοῦμεν.",
        )

        self.assertEqual(result.attachment_count, 1)
        self.assertEqual(len(result.bookmarks), 1)
        self.assertIn('data-music-piece="litourgia-axion-tone4-pandekti"', result.html)
        self.assertIn("σελ. 7", result.html)
        self.assertLess(result.html.index(sanctus), result.html.index("litourgia-axion-tone4-pandekti"))
        self.assertLess(result.html.index("litourgia-axion-tone4-pandekti"), result.html.index("Σὲ ὑμνοῦμεν"))

    def test_litourgia_two_amens_and_se_ymnoumen_follow_the_full_response(self):
        note = (
            "Σύμφωνα με το άγραφο Τυπικό της Μεγάλης του Χριστου Εκκλησίας, "
            "το Χερουβικό, τα Λειτουργικά και το Κοινωνικό σήμερα, "
            "Θεομητορική εορτή, ψάλλονται σε ήχο δ΄ άγια.<br>"
        )
        response = (
            "Σὲ ὑμνοῦμεν, σὲ εὐλογοῦμεν, σοὶ εὐχαριστοῦμεν, Κύριε, "
            "καὶ δεόμεθά σου, ὁ Θεὸς ἡμῶν."
        )
        result = enrich_service_html(
            date(2026, 9, 8),
            "litourgia",
            note + response + "<br>Μετὰ τούτων καὶ ἡμεῖς.",
        )

        self.assertEqual(result.attachment_count, 1)
        self.assertEqual(len(result.bookmarks), 1)
        self.assertIn('data-music-piece="litourgia-amin-se-ymnoumen-pandekti"', result.html)
        self.assertIn("σελ. 256, 257", result.html)
        self.assertLess(result.html.index(response), result.html.index("litourgia-amin-se-ymnoumen-pandekti"))
        self.assertLess(
            result.html.index("litourgia-amin-se-ymnoumen-pandekti"),
            result.html.index("Μετὰ τούτων"),
        )

    def test_litourgia_beginning_gets_kyrie_and_antiphon_music(self):
        source = (
            "Οἱ τὰ Χερουβεὶμ μυστικῶς εἰκονίζοντες.<br>"
            "Κύριε, ἐλέησον.<br>"
            "Ταῖς πρεσβείαις τῆς Θεοτόκου, Σῶτερ, σῶσον ἡμᾶς.<br>"
            "Σῶσον ἡμᾶς Υἱὲ Θεοῦ, ὁ ἐν Ἁγίοις θαυμαστός ψάλλοντάς σοι, "
            "Ἀλληλούϊα.<br>"
            "Ὁ Μονογενὴς Υἱὸς καὶ Λόγος τοῦ Θεοῦ, ... σῶσον ἡμᾶς.<br>"
        )
        result = enrich_service_html(date(2026, 9, 8), "litourgia", source)

        self.assertEqual(result.attachment_count, 4)
        for piece_id in (
            "litourgia-kyrie-eleison-pandekti",
            "litourgia-tais-presveiais-pandekti",
            "litourgia-soson-yie-pandekti",
            "litourgia-monogenis-pandekti",
        ):
            self.assertIn(f'data-music-piece="{piece_id}"', result.html)
        self.assertNotIn("litourgia-leitourgika-pandekti", result.html)

    def test_sunday_liturgy_accepts_melodos_day_tone_wording_and_resurrection_soson(self):
        source = (
            "Σῶσον ἡμᾶς Υἱὲ Θεοῦ, ὁ ἀναστὰς ἐκ νεκρῶν ψάλλοντάς σοι, Ἀλληλούϊα.<br>"
            "το Χερουβικό, τα Λειτουργικά και το Κοινωνικό σήμερα, ψάλλονται στον "
            "κύριο ήχο της ημέρας, ήχο πλ δ΄.<br>"
            "Οἱ τὰ Χερουβεὶμ μυστικῶς εἰκονίζοντες.<br>"
            "Χριστιανὰ τὰ τέλη τῆς ζωῆς ἡμῶν.<br>Παράσχου Κύριε.<br>"
            "Σὲ ὑμνοῦμεν, σὲ εὐλογοῦμεν, σοὶ εὐχαριστοῦμεν, Κύριε, καὶ δεόμεθά σου, "
            "ὁ Θεὸς ἡμῶν.<br>"
            "Ἅγιος, ἅγιος, ἅγιος Κύριος Σαβαώθ· πλήρης ὁ οὐρανὸς καὶ ἡ γῆ τῆς "
            "δόξης σου, ὡσαννὰ ἐν τοῖς ὑψίστοις. Εὐλογημένος ὁ ἐρχόμενος ἐν "
            "ὀνόματι Κυρίου. Ὡσαννὰ ὁ ἐν τοῖς ὑψίστοις.<br>"
            "Τῇ Κυριακῇ ψάλλεται το Κοινωνικόν.<br>Αἰνεῖτε τὸν Κύριον ἐκ τῶν οὐρανῶν"
        )
        result = enrich_service_html(date(2026, 9, 27), "litourgia", source)

        for piece_id in (
            "litourgia-soson-yie-pandekti",
            "litourgia-tone-8-cherouvikon",
            "litourgia-tone-8-kyrie-paraschou",
            "litourgia-tone-8-amin-se-ymnoumen",
            "litourgia-tone-8-axion-kai-dikaion",
            "litourgia-tone-8-koinonikon",
        ):
            self.assertIn(f'data-music-piece="{piece_id}"', result.html)

    def test_sunday_liturgy_first_tone_accepts_the_same_melodos_day_tone_wording(self):
        source = (
            "το Χερουβικό, τα Λειτουργικά και το Κοινωνικό σήμερα, ψάλλονται στον "
            "κύριο ήχο της ημέρας, ήχο α΄.<br>"
            "Οἱ τὰ Χερουβεὶμ μυστικῶς εἰκονίζοντες.<br>"
            "Χριστιανὰ τὰ τέλη τῆς ζωῆς ἡμῶν.<br>Παράσχου Κύριε.<br>"
            "Σὲ ὑμνοῦμεν, σὲ εὐλογοῦμεν, σοὶ εὐχαριστοῦμεν, Κύριε, καὶ δεόμεθά σου, "
            "ὁ Θεὸς ἡμῶν.<br>"
            "Ἅγιος, ἅγιος, ἅγιος Κύριος Σαβαώθ· πλήρης ὁ οὐρανὸς καὶ ἡ γῆ τῆς "
            "δόξης σου, ὡσαννὰ ἐν τοῖς ὑψίστοις. Εὐλογημένος ὁ ἐρχόμενος ἐν "
            "ὀνόματι Κυρίου. Ὡσαννὰ ὁ ἐν τοῖς ὑψίστοις.<br>"
            "Τῇ Κυριακῇ ψάλλεται το Κοινωνικόν.<br>Αἰνεῖτε τὸν Κύριον ἐκ τῶν οὐρανῶν"
        )
        result = enrich_service_html(date(2026, 10, 4), "litourgia", source)

        for piece_id in (
            "litourgia-tone-1-cherouvikon",
            "litourgia-tone-1-kyrie-paraschou",
            "litourgia-tone-1-amin-se-ymnoumen",
            "litourgia-tone-1-axion-kai-dikaion",
            "litourgia-tone-1-koinonikon",
        ):
            self.assertIn(f'data-music-piece="{piece_id}"', result.html)
        self.assertIn(
            "music/melodos-liturgy-tone-1/litourgia-tone-1-koinonikon/3.png",
            result.html,
        )

    def test_sunday_liturgy_second_tone_prefers_the_digital_cheroubikon_and_koinonikon(self):
        # 6/12/2026: Melodos appoints tone β΄.  The digital settings of
        # Dositheos replace the scanned tone-2 Cheroubikon and Koinonikon at
        # the same anchors (the Koinonikon only on Sunday).
        source = (
            "το Χερουβικό, τα Λειτουργικά και το Κοινωνικό σήμερα, ψάλλονται στον "
            "κύριο ήχο της ημέρας, ήχο β΄.<br>"
            "Οἱ τὰ Χερουβεὶμ μυστικῶς εἰκονίζοντες.<br>"
            "Τῇ Κυριακῇ ψάλλεται το Κοινωνικόν.<br>Αἰνεῖτε τὸν Κύριον ἐκ τῶν οὐρανῶν"
        )
        cher = "papline-cher-t2-dositheos-private-draft"
        koin = "papline-koin-t2-dositheos-private-draft"
        result = enrich_service_html(
            date(2026, 12, 6),
            "litourgia",
            source,
            unreviewed_digital_scores={cher, koin},
            verified_digital_scores={cher, koin},
        )

        self.assertIn(f'data-music-piece="{cher}"', result.html)
        self.assertIn(f'data-music-piece="{koin}"', result.html)
        self.assertNotIn('data-music-piece="litourgia-tone-2-cherouvikon"', result.html)
        self.assertNotIn('data-music-piece="litourgia-tone-2-koinonikon"', result.html)
        self.assertEqual(result.html.count(f'data-music-piece="{cher}"'), 1)
        self.assertEqual(result.html.count(f'data-music-piece="{koin}"'), 1)

    def test_sunday_liturgy_fourth_tone_prefers_the_digital_koinonikon(self):
        # 20/12/2026: Melodos appoints tone δ΄.  The digital Dositheos
        # Koinonikon replaces the scanned tone-4 Sunday Communion hymn.
        source = (
            "το Χερουβικό, τα Λειτουργικά και το Κοινωνικό σήμερα, ψάλλονται στον "
            "κύριο ήχο της ημέρας, ήχο δ΄.<br>"
            "Οἱ τὰ Χερουβεὶμ μυστικῶς εἰκονίζοντες.<br>"
            "Τῇ Κυριακῇ ψάλλεται το Κοινωνικόν.<br>Αἰνεῖτε τὸν Κύριον ἐκ τῶν οὐρανῶν"
        )
        koin = "papline-koin-t4-dositheos-private-draft"
        result = enrich_service_html(
            date(2026, 12, 20),
            "litourgia",
            source,
            unreviewed_digital_scores={koin},
            verified_digital_scores={koin},
        )

        self.assertIn(f'data-music-piece="{koin}"', result.html)
        self.assertNotIn('data-music-piece="litourgia-tone-4-koinonikon"', result.html)
        self.assertEqual(result.html.count(f'data-music-piece="{koin}"'), 1)
        weekday = enrich_service_html(
            date(2026, 12, 21),
            "litourgia",
            source,
            unreviewed_digital_scores={koin},
            verified_digital_scores={koin},
        )
        self.assertNotIn(f'data-music-piece="{koin}"', weekday.html)

    def test_litourgia_opening_kyrie_is_first_bookmark_and_is_tone_independent(self):
        opening = (
            "Εὐλογημένη ἡ βασιλεία τοῦ Πατρὸς καὶ τοῦ Υἱοῦ καὶ τοῦ Ἁγίου Πνεύματος.<br>"
            "Ἀμήν.<br>"
            + ("Κύριε, ἐλέησον.<br>" * 12)
            + "Σύμφωνα με το άγραφο Τυπικό της Μεγάλης του Χριστου Εκκλησίας, "
            + "το Χερουβικό, τα Λειτουργικά και το Κοινωνικό σήμερα, "
            + "Θεομητορική εορτή, ψάλλονται σε ήχο δ΄ άγια.<br>"
            + "Οἱ τὰ Χερουβεὶμ μυστικῶς εἰκονίζοντες.<br>"
            + "Κύριε, ἐλέησον.<br>"
        )
        result = enrich_service_html(date(2026, 9, 8), "litourgia", opening)

        self.assertEqual(result.attachment_count, 2)
        self.assertEqual(result.bookmarks[0].anchor_id, "music-litourgia-kyrie-eleison-pandekti-1")
        self.assertEqual(result.bookmarks[1].anchor_id, "music-litourgia-cherouvikon-pandekti-2")
        self.assertEqual(result.html.count('data-music-piece="litourgia-kyrie-eleison-pandekti"'), 1)
        self.assertLess(
            result.html.index("music-litourgia-kyrie-eleison-pandekti-1"),
            result.html.index("music-litourgia-cherouvikon-pandekti-2"),
        )

    def test_post_cherouvikon_kyrie_and_paraschou_are_attached_in_order(self):
        note = (
            "Σύμφωνα με το άγραφο Τυπικό της Μεγάλης του Χριστου Εκκλησίας, "
            "το Χερουβικό, τα Λειτουργικά και το Κοινωνικό σήμερα, "
            "Θεομητορική εορτή, ψάλλονται σε ήχο δ΄ άγια.<br>"
        )
        source = (
            "Κύριε, ἐλέησον.<br>"
            + note
            + "Οἱ τὰ Χερουβεὶμ μυστικῶς εἰκονίζοντες.<br>"
            + "Κύριε, ἐλέησον.<br>"
            + "Χριστιανὰ τὰ τέλη τῆς ζωῆς ἡμῶν.<br>"
            + "Παράσχου Κύριε.<br>"
        )
        result = enrich_service_html(date(2026, 9, 8), "litourgia", source)

        self.assertEqual(
            [bookmark.anchor_id for bookmark in result.bookmarks],
            [
                "music-litourgia-kyrie-eleison-pandekti-1",
                "music-litourgia-cherouvikon-pandekti-2",
                "music-litourgia-tone-4-kyrie-paraschou-3",
            ],
        )

    def test_litourgia_gets_paraschou_and_agapiso_responses(self):
        source = (
            "Σύμφωνα με το άγραφο Τυπικό της Μεγάλης του Χριστου Εκκλησίας, "
            "ψάλλονται σε ήχο δ΄ άγια.<br>"
            "Χριστιανὰ τὰ τέλη τῆς ζωῆς ἡμῶν.<br>"
            "Παράσχου Κύριε.<br>"
            "Πατέρα, Υἱὸν καὶ Ἅγιον Πνεῦμα, Τριάδα ὁμοούσιον καὶ ἀχώριστον.<br>"
            "Ἀγαπήσω σε, Κύριε, ἡ ἰσχύς μου, Κύριος στερέωμά μου.<br>"
        )
        result = enrich_service_html(date(2026, 9, 8), "litourgia", source)

        self.assertEqual(result.attachment_count, 3)
        self.assertIn('data-music-piece="litourgia-tone-4-kyrie-paraschou"', result.html)
        self.assertIn('data-music-piece="litourgia-patera-pandekti"', result.html)
        self.assertIn('data-music-piece="litourgia-agapiso-pandekti"', result.html)

    def test_every_weekly_tone_gets_tone_specific_core_members(self):
        sanctus = (
            "Ἅγιος, ἅγιος, ἅγιος Κύριος Σαβαώθ· πλήρης ὁ οὐρανὸς καὶ ἡ γῆ "
            "τῆς δόξης σου, ὡσαννὰ ἐν τοῖς ὑψίστοις. Εὐλογημένος ὁ ἐρχόμενος "
            "ἐν ὀνόματι Κυρίου. Ὡσαννὰ ὁ ἐν τοῖς ὑψίστοις."
        )
        notes = {
            1: "ψάλλονται σε ήχο α΄",
            2: "ψάλλονται σε ήχο β΄",
            3: "ψάλλονται σε ήχο γ΄",
            4: "ψάλλονται σε ήχο δ΄",
            5: "ψάλλονται σε ήχο πλ α΄",
            6: "ψάλλονται σε ήχο πλ β΄",
            7: "ψάλλονται σε ήχο βαρύ",
            8: "ψάλλονται σε ήχο πλ δ΄",
        }
        for tone, note in notes.items():
            source = (
                f"{note}<br>Οἱ τὰ Χερουβεὶμ μυστικῶς εἰκονίζοντες.<br>"
                "Χριστιανὰ τὰ τέλη τῆς ζωῆς ἡμῶν.<br>Παράσχου Κύριε.<br>"
                f"{sanctus}<br>Σὲ ὑμνοῦμεν, σὲ εὐλογοῦμεν, σοὶ εὐχαριστοῦμεν, "
                "Κύριε, καὶ δεόμεθά σου, ὁ Θεὸς ἡμῶν.<br>"
                "Ἄξιόν ἐστιν ὡς ἀληθῶς μακαρίζειν σε τὴν Θεοτόκον, τὴν "
                "ἀειμακάριστον καὶ παναμώμητον καὶ μητέρα τοῦ Θεοῦ ἡμῶν. Τὴν "
                "τιμιωτέραν τῶν Χερουβεὶμ καὶ ἐνδοξοτέραν ἀσυγκρίτως τῶν Σεραφείμ· "
                "τὴν ἀδιαφθόρως Θεὸν Λόγον τεκοῦσαν, τὴν ὄντως Θεοτόκον, σὲ μεγαλύνομεν."
            )
            result = enrich_service_html(date(2026, 9, 10), "litourgia", source)
            self.assertEqual(result.attachment_count, 5, tone)
            for member in (
                "cherouvikon",
                "kyrie-paraschou",
                "axion-kai-dikaion",
                "amin-se-ymnoumen",
                "axion-estin",
            ):
                self.assertIn(f'data-music-piece="litourgia-tone-{tone}-{member}"', result.html)

    def test_tenth_september_adds_plagal_fourth_thursday_social(self):
        source = (
            "ψάλλονται σε ήχο πλ δ΄.<br>"
            "Οἱ τὰ Χερουβεὶμ μυστικῶς εἰκονίζοντες.<br>"
            "Ἅγιος, ἅγιος, ἅγιος Κύριος Σαβαώθ· πλήρης ὁ οὐρανὸς καὶ ἡ γῆ "
            "τῆς δόξης σου, ὡσαννὰ ἐν τοῖς ὑψίστοις. Εὐλογημένος ὁ ἐρχόμενος "
            "ἐν ὀνόματι Κυρίου. Ὡσαννὰ ὁ ἐν τοῖς ὑψίστοις.<br>"
            "Το κοινωνικὸν συνήθως ψάλλεται εἰς τὸν ἦχον τοῦ Χερουβικοῦ.<br>"
            "Εἰς πᾶσαν τὴν γῆν ἐξῆλθεν ὁ φθόγγος αὐτῶν."
        )
        result = enrich_service_html(date(2026, 9, 10), "litourgia", source)
        self.assertEqual(result.attachment_count, 3)
        self.assertIn('data-music-piece="litourgia-tone-8-cherouvikon"', result.html)
        self.assertIn('data-music-piece="litourgia-tone-8-axion-kai-dikaion"', result.html)
        self.assertIn('data-music-piece="litourgia-koinonikon-thursday-pandekti"', result.html)

    def test_sunday_koinonikon_does_not_leak_from_alleluia_instructions(self):
        source = (
            "ψάλλονται σε ήχο πλ α΄.<br>"
            "ΑΛΛΗΛΟΥΑΡΙΟΝ 1ου ΕΥΑΓΓΕΛΙΟΥ.<br>"
            "Αἰνεῖτε τὸν Κύριον ἐκ τῶν οὐρανῶν.<br>"
            "Στίχ. 2 Αἰνεῖτε αὐτὸν, πάντες οἱ ἄγγελοι αὐτοῦ.<br>"
        )
        result = enrich_service_html(date(2026, 9, 10), "litourgia", source)
        self.assertEqual(result.attachment_count, 0)
        self.assertNotIn("litourgia-tone-5-koinonikon", result.html)

    def test_tuesday_koinonikon_uses_melodos_recommended_tone(self):
        source = (
            "Το Χερουβικό, τα Λειτουργικά και το Κοινωνικό σήμερα "
            "ψάλλονται στον κύριο ήχο της ημέρας, ήχο πλ β΄.<br>"
            "Το κοινωνικὸν συνήθως ψάλλεται εἰς τὸν ἦχον εἰς ὃν "
            "ἐψάλη καὶ τὸ Χερουβικόν.<br>"
            "Εἰς μνημόσυνον αἰώνιον ἔσται Δίκαιος. Ἀλληλούια."
        )
        result = enrich_service_html(date(2026, 9, 16), "litourgia", source)

        self.assertEqual(result.attachment_count, 1)
        self.assertIn('data-music-piece="litourgia-tone-6-eis-mnimosynon"', result.html)
        self.assertNotIn("litourgia-tone-7-eis-mnimosynon", result.html)

    def test_post_communion_and_dismissal_hymns_get_music(self):
        source = (
            "Εἰς ἄφεσιν ἁμαρτιῶν καὶ εἰς ζωὴν αἰώνιον.<br>"
            "Πληρωθήτω τὸ στόμα ἡμῶν αἰνέσεως Κύριε, ὅπως ἀνυμνήσωμεν.<br>"
            "Εἴη τὸ ὄνομα Κυρίου εὐλογημένον ἀπὸ τοῦ νῦν καὶ ἕως τοῦ αἰῶνος."
        )
        result = enrich_service_html(date(2026, 9, 16), "litourgia", source)

        self.assertEqual(result.attachment_count, 2)
        self.assertIn('data-music-piece="litourgia-plirothito-melodos"', result.html)
        self.assertIn('data-music-piece="litourgia-eie-to-onoma-pandekti"', result.html)

    def test_fourth_tone_agia_uses_the_feast_setting_without_regular_tone_duplicates(self):
        note = "ψάλλονται σε ήχο δ΄ άγια.<br>"
        source = (
            note
            + "Οἱ τὰ Χερουβεὶμ μυστικῶς εἰκονίζοντες.<br>"
            + "Ἅγιος, ἅγιος, ἅγιος Κύριος Σαβαώθ· πλήρης ὁ οὐρανὸς καὶ ἡ γῆ "
            + "τῆς δόξης σου, ὡσαννὰ ἐν τοῖς ὑψίστοις. Εὐλογημένος ὁ ἐρχόμενος "
            + "ἐν ὀνόματι Κυρίου. Ὡσαννὰ ὁ ἐν τοῖς ὑψίστοις.<br>"
            + "Ἄξιον καὶ δίκαιον.<br>"
        )
        result = enrich_service_html(date(2026, 9, 8), "litourgia", source)
        self.assertIn('data-music-piece="litourgia-cherouvikon-pandekti"', result.html)
        self.assertIn('data-music-piece="litourgia-axion-tone4-pandekti"', result.html)
        self.assertNotIn('data-music-piece="litourgia-tone-4-cherouvikon"', result.html)
        self.assertNotIn('data-music-piece="litourgia-tone-4-leitourgika"', result.html)

    def test_menaia_pages_never_leak_from_a_neighbouring_date(self):
        # 10 September is not represented in the verified Kypseli catalogue.
        # Even if the Melodos text repeats a nearby feast's wording, its pages
        # must stay unattached until the exact date is catalogued.
        source = (
            "Ἡ γέννησίς σου Θεοτόκε, χαρὰν ἐμήνυσε πάσῃ τῇ οἰκουμένῃ· "
            "καὶ καταργήσας τὸν θάνατον, ἐδωρήσατο ἡμῖν ζωὴν τὴν αἰώνιον.<br>"
            "Σήμερον ἡ πανάμωμος Ἁγνὴ προῆλθεν ἐκ τῆς στείρας· "
            "Ἡμεῖς δὲ δοξολογοῦντες βοῶμεν· Δόξα ἐν ὑψίστοις Θεῷ.<br>"
        )
        result = enrich_service_html(date(2026, 9, 10), "orthros", source)

        self.assertNotIn("data-music-piece=\"kypseli-", result.html)

    def test_explicit_doxology_tone_replaces_scan_and_blocks_plagal_second(self):
        # 14/11/2026: Melodos names tone 2 for the Doxology; the generic
        # «στον ήχο του δοξαστικού» sentence must not add the pl. 2 scan too.
        source = (
            "Ἦχος πλ β΄ <br>"
            "Σύμφωνα με το άγραφο τυπικό, η δοξολογία σήμερα ψάλλεται στον ήχο του δοξαστικού.<br>"
            "Μουσικό απόσπασμα Μεγάλης Δοξολογίας · Ἦχος β΄<br>"
            "ΜΕΓΑΛΗ ΔΟΞΟΛΟΓΙΑ<br>"
            "ἐν τῷ φωτί σου ὀψόμεθα φῶς.<br>"
            "Παράτεινον τὸ ἔλεός σου τοὶς γινώσκουσί σε.<br>"
            "Ἅγιος ὁ Θεός, Ἅγιος Ἰσχυρός, Ἅγιος Ἀθάνατος, ἐλέησον ἡμᾶς.<br>"
        )
        result = enrich_service_html(
            date(2026, 11, 14),
            "orthros",
            source,
            unreviewed_digital_scores={"papline-dox-2-lambadarios-private-draft"},
            verified_digital_scores={"papline-dox-2-lambadarios-private-draft"},
        )

        self.assertIn('data-music-piece="papline-dox-2-lambadarios-private-draft"', result.html)
        # The digital title is shown once, as a compact bookmark line.
        self.assertIn('class="music-attachment digital-attachment"', result.html)
        self.assertNotIn("<h3>Μεγάλη Δοξολογία", result.html)
        self.assertNotIn('data-music-piece="tone6-great-doxology"', result.html)
        self.assertNotIn('data-music-piece="tone2-great-doxology"', result.html)

    def test_plagal_second_digital_doxology_replaces_the_scan(self):
        # 5/12/2026: Melodos names the pl. 2 setting.  The scan is anchored at
        # «Σήμερον σωτηρία» and the digital score at «Παράτεινον», so the
        # explicit replacement field keeps only one setting on the page.
        source = (
            "Ἦχος πλ β΄ <br>"
            "Σύμφωνα με το άγραφο τυπικό, η δοξολογία σήμερα ψάλλεται στον ήχο του δοξαστικού.<br>"
            "Μουσικό απόσπασμα Μεγάλης Δοξολογίας · Ἦχος πλ. β΄<br>"
            "ΜΕΓΑΛΗ ΔΟΞΟΛΟΓΙΑ<br>"
            "ἐν τῷ φωτί σου ὀψόμεθα φῶς.<br>"
            "Παράτεινον τὸ ἔλεός σου τοὶς γινώσκουσί σε.<br>"
            "Ἅγιος ὁ Θεός, Ἅγιος Ἰσχυρός, Ἅγιος Ἀθάνατος, ἐλέησον ἡμᾶς.<br>"
            "Σήμερον σωτηρία τῷ κόσμῳ γέγονεν.<br>"
        )
        score_id = "papline-dox-6-lambadarios-private-draft"
        without_digital = enrich_service_html(date(2026, 12, 5), "orthros", source)
        self.assertIn('data-music-piece="tone6-great-doxology"', without_digital.html)
        self.assertNotIn(score_id, without_digital.html)

        result = enrich_service_html(
            date(2026, 12, 5),
            "orthros",
            source,
            unreviewed_digital_scores={score_id},
            verified_digital_scores={score_id},
        )
        self.assertIn(f'data-music-piece="{score_id}"', result.html)
        self.assertNotIn('data-music-piece="tone6-great-doxology"', result.html)
        self.assertEqual(result.attachment_count, 1)

    def test_apostles_koinonikon_pl2_skips_the_identical_antiphon_verse(self):
        # 14/11/2026: the same verse is the Γ΄ Antiphon stichos; the Communion
        # hymn follows the Melodos instruction about the Koinonikon.
        score_id = "papline-koin-wk-eis-pasan-pl2-private-draft"
        source = (
            "Τα Λειτουργικά ψάλλονται στον κύριο ήχο της ημέρας, ήχο πλ β΄.<br>"
            "Στίχ. Εἰς πᾶσαν τὴν γῆν ἐξῆλθεν ὁ φθόγγος αὐτοῦ καὶ εἰς τὰ πέρατα.<br>"
            "Το κοινωνικὸν συνήθως ψάλλεται εἰς τὸν ἦχον εἰς ὃν ἐψάλη καὶ τὸ Χερουβικόν.<br>"
            "Τὸ Κοινωνικὸν. Εἰς πᾶσαν τὴν γῆν ἐξῆλθεν ὁ φθόγγος αὐτοῦ, Ἀλληλούϊα.<br>"
        )
        result = enrich_service_html(
            date(2026, 11, 14),
            "litourgia",
            source,
            unreviewed_digital_scores={score_id},
            verified_digital_scores={score_id},
        )

        self.assertEqual(result.html.count(f'data-music-piece="{score_id}"'), 1)
        self.assertLess(result.html.index("Τὸ Κοινωνικὸν"), result.html.index(score_id))
