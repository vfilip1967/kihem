import json
import os
from base64 import b64encode
import unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from src.app import create_app
from src.composer import ComposedService
from src.melodos import ServiceDocument


class FakeComposer:
    def compose(self, selected_date, services, refresh=False):
        documents = tuple(
            ServiceDocument(
                service=service,
                label="Όρθρος" if service == "orthros" else "Θεία Λειτουργία Ιωάννου Χρυσοστόμου",
                service_html=(
                    'Ήχος εβδομάδος πλ β΄.<br><span class="ep">Δοκιμαστικό κείμενο</span><br>'
                    "Ἀγγελικαὶ Δυνάμεις, ὁ ἀναστὰς ἐκ των νεκρῶν, Κύριε δόξα σοί.<br>"
                    '<span class="ep">ΑΠΟΣΤΟΛΟΣ</span><br>Πρὸς Ῥωμαίους 1:1-7<br>'
                    "Ἀδελφοί, τὸ εὐαγγέλιον τοῦ Χριστοῦ εἶναι δύναμις Θεοῦ καὶ κλήση σε πίστη, αγάπη και ελπίδα για κάθε άνθρωπο.<br>"
                    '<span class="ar">Ἀλληλούϊα</span><br><span class="ep">ΕΥΑΓΓΕΛΙΟΝ</span><br>Ἐκ τοῦ κατὰ Λουκᾶν 5:1-11<br>'
                    "Τῷ καιρῷ ἐκείνῳ, ἐδίδασκεν ὁ Ἰησοῦς τοὺς μαθητὰς καὶ ἐκάλεσεν αὐτοὺς νὰ τὸν ἀκολουθήσουν με πίστη και ταπείνωση.<br>"
                    '<span class="ep">Επόμενο μέρος</span>'
                ),
                plain_text="Δοκιμαστικό κείμενο — Ἀγγελικαὶ Δυνάμεις",
                tone=6,
                tone_label="Ἦχος πλ. β΄",
                fetched_at=datetime.now(timezone.utc),
                source_day_label=(
                    "Δευτέρα 14 Σεπτεμβρίου 2026"
                    if selected_date.day == 14
                    else "Κυριακή 13 Σεπτεμβρίου 2026"
                ),
                source_tone_label="Ήχος εβδομάδος πλ β΄.",
                day_title=("Δοκιμαστικός τίτλος Μελωδού" if selected_date.day == 13 else None),
            )
            for service in services
        )
        return ComposedService(selected_date=selected_date, documents=documents, tone=6)


class AppTests(unittest.TestCase):
    def setUp(self):
        self.temporary = TemporaryDirectory()
        byz = Path(self.temporary.name) / "byz"
        (byz / "isokratis").mkdir(parents=True)
        (byz / "prosomia").mkdir()
        (byz / "isokratis" / "60.mp3").write_bytes(b"test-ison")
        (byz / "prosomia" / "1-ouraniwn.mp3").write_bytes(b"test-prosomia")
        (byz / "prosomia" / "ηχος_πλ.β_θεος_κυριος.m4a").write_bytes(b"test-prosomia-m4a")
        (byz / "prosomia" / "not-for-web.pdf").write_bytes(b"test-pdf")
        self.app = create_app(
            {
                "TESTING": True,
                "CACHE_DIR": self.temporary.name,
                "BYZ_DIR": str(byz),
                "COMPOSER": FakeComposer(),
                "DEFAULT_DATE": "2026-09-09",
            }
        )
        self.client = self.app.test_client()

    def tearDown(self):
        self.temporary.cleanup()

    def test_index_renders_one_orthros_page_and_music_links(self):
        response = self.client.get("/?date=2026-09-13&services=orthros")
        self.assertEqual(response.status_code, 200)
        text = response.get_data(as_text=True)
        self.assertIn('href="static/app.css?v=20261128-prosomia-replay"', text)
        # A score frame has a fixed height, and a transport bar follows a playing score.
        self.assertIn("scoreFrameHeight", text)
        self.assertIn('id="score-float"', text)
        self.assertIn('id="score-float-stop"', text)
        # The reading scroll never starts by itself; the reader presses ▶.
        self.assertIn("let paused = true;", text)
        self.assertIn('<span class="label-short" aria-hidden="true">Λειτουρ.</span>', text)
        self.assertIn("Όρθρος", text)
        self.assertIn("Θεία Λειτουργία", text)  # separate-page navigation
        self.assertIn('class="service-switch-link active" href="?date=2026-09-13&amp;services=orthros"', text)
        self.assertIn('class="service-switch-link " href="?date=2026-09-13&amp;services=litourgia"', text)
        self.assertIn("Δοκιμαστικός τίτλος Μελωδού", text)
        self.assertIn("Ήχος εβδομάδος πλ β΄.", text)
        self.assertNotIn("τοποθετήθηκαν κάτω από τα αντίστοιχα μέλη", text)
        self.assertIn("music/ioannis-protopsaltis-1905/tone6-apolytikion/1.png", text)
        self.assertIn('class="music-bookmarks-menu"', text)
        self.assertIn('class="reading-bookmarks-menu"', text)
        self.assertIn('class="reader-nav-row"', text)
        self.assertLess(text.index('class="music-bookmarks-menu"'), text.index('class="reading-bookmarks-menu"'))
        self.assertIn('<summary title="Αναγνώσεις"><b class="label-long">Αναγνώσεις</b><b class="label-short" aria-hidden="true">Αναγν.</b> <span>2</span></summary>', text)
        self.assertIn('href="#reading-orthros-first-apostolos"', text)
        self.assertIn('href="#reading-orthros-first-evangelion"', text)
        self.assertIn('<summary title="Μουσικά"><b class="label-long">Μουσικά</b><b class="label-short" aria-hidden="true">Μουσ.</b> <span>1</span></summary>', text)
        self.assertNotIn('Μουσικά κείμενα', text)
        self.assertIn(
            '<a href="#music-tone6-apolytikion-1" title="Ἀναστάσιμον Ἀπολυτίκιον, πλ. β΄">Απολ. πλ.β΄</a>',
            text,
        )
        self.assertNotIn('href="#music-tone6-apolytikion-2"', text)
        self.assertIn("link.closest('details').open = false", text)
        self.assertIn('data-scroll-controls', text)
        self.assertIn('data-scroll-toggle', text)
        self.assertIn('readerToolbar.append(isokratisPanel)', text)
        self.assertNotIn('data-scroll-slower', text)
        self.assertNotIn('data-scroll-faster', text)
        self.assertNotIn("kihem-scroll-level", text)
        self.assertNotIn("Μουσικό παράρτημα", text)
        self.assertIn('data-isokratis', text)
        self.assertIn("Ἴσον και προσόμοια", text)
        self.assertNotIn('data-ison-play', text)
        self.assertNotIn('data-ison-reset', text)
        self.assertNotIn('data-prosomia-play', text)
        self.assertNotIn('data-prosomia-pause', text)
        self.assertIn('data-prosomia-stop', text)
        self.assertIn('data-prosomia-replay', text)
        self.assertIn('title="Επανάληψη ηχογράφησης από την αρχή">↺</button>', text)
        self.assertIn("const restartProsomia = () => {", text)
        self.assertIn("prosomiaAudio.pause(); prosomiaAudio.currentTime = 0; playProsomia();", text)
        self.assertIn("panel.querySelector('[data-prosomia-replay]').addEventListener('click', restartProsomia);", text)
        self.assertIn('title="Διακοπή ισοκρατήματος">Ⅱ</button>', text)
        self.assertIn('title="Διακοπή ηχογράφησης">Ⅱ</button>', text)
        self.assertNotIn('>■ Διακοπή</button>', text)
        self.assertIn('data-register-down aria-label="Μείωση διαστήματος">−1', text)
        self.assertIn('data-register-up aria-label="Αύξηση διαστήματος">+1', text)
        self.assertIn('data-semitone-down aria-label="Μείωση ημιτονίου">−6', text)
        self.assertIn('data-semitone-up aria-label="Αύξηση ημιτονίου">+6', text)
        self.assertIn("Οὐρανίων ταγμάτων", text)
        self.assertIn('data-ison-url-template="isokratis/ison/__number__.mp3"', text)
        self.assertIn('value="isokratis/prosomia/1-ouraniwn.mp3?v=', text)
        self.assertIn("prosomiaGroup.addEventListener('change', () => setTracks(true))", text)
        self.assertNotIn("not-for-web.pdf", text)
        self.assertIn("melodos-audio?url=", text)

    def test_index_renders_litourgia_on_its_own_page(self):
        response = self.client.get("/?date=2026-09-13&services=litourgia")
        self.assertEqual(response.status_code, 200)
        text = response.get_data(as_text=True)
        self.assertIn("Θεία Λειτουργία", text)
        self.assertNotIn('id="orthros"', text)

    def test_legacy_both_query_opens_single_orthros_page(self):
        response = self.client.get("/?date=2026-09-13&services=both")
        text = response.get_data(as_text=True)
        self.assertIn('id="orthros"', text)
        self.assertNotIn('id="litourgia"', text)

    def test_configured_default_date_is_used_for_deterministic_testing(self):
        response = self.client.get("/")
        self.assertIn('value="2026-09-09"', response.get_data(as_text=True))

    def test_unconfigured_default_date_is_tomorrow_and_orthros(self):
        self.app.config["DEFAULT_DATE"] = None
        fixed_now = datetime(2026, 9, 8, 23, 30)
        with patch("src.app.datetime") as mocked_datetime:
            mocked_datetime.now.return_value = fixed_now
            response = self.client.get("/")
        text = response.get_data(as_text=True)
        tomorrow = fixed_now.date() + timedelta(days=1)
        self.assertIn(f'value="{tomorrow.isoformat()}"', text)
        self.assertIn('id="orthros"', text)
        self.assertNotIn('id="litourgia"', text)

    def test_index_composes_non_sunday_instead_of_rejecting_it(self):
        response = self.client.get("/?date=2026-09-14")
        self.assertEqual(response.status_code, 200)
        text = response.get_data(as_text=True)
        self.assertIn("Δευτέρα 14 Σεπτεμβρίου 2026", text)
        self.assertNotIn("τοποθετήθηκαν κάτω από τα αντίστοιχα μέλη", text)
        self.assertNotIn("Η επόμενη Κυριακή", text)

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.json["calendar"], "gregorian")

    def test_digital_score_endpoints_hide_unreviewed_transcriptions(self):
        digital_assets = Path(self.temporary.name) / "digital-scores"
        digital_assets.mkdir()
        catalog_path = Path(self.temporary.name) / "digital-scores.json"
        catalog_path.write_text(
            json.dumps(
                {
                    "schema": 1,
                    "scores": [
                        {
                            "id": "draft-score",
                            "title": "Πρόχειρο μέλος",
                            "incipit": "Δοκιμή",
                            "tone_label": "Ἦχος α΄",
                            "source_description": "Πρωτότυπη σάρωση",
                            "source_reference": "Δοκιμαστική έντυπη πηγή · σ. 1",
                            "transcription_by": "Δοκιμή",
                            "review_state": "draft",
                            "byzx_filename": "draft-score.byzx",
                            "ocr_filename": "draft-score.byzocr",
                            "musicxml_filename": "draft-score.musicxml",
                            "preview_filename": "draft-score-preview.png",
                            "source_scan_filenames": ["draft-source-1.png"],
                        },
                        {
                            "id": "verified-score",
                            "title": "Ελεγμένο μέλος",
                            "incipit": "Δοκιμή ελεγμένη",
                            "tone_label": "Ἦχος α΄",
                            "source_description": "Πρωτότυπη σάρωση",
                            "transcription_by": "Δοκιμή",
                            "review_state": "verified",
                            "reviewed_by": "Πρωτοψάλτης δοκιμής",
                            "byzx_filename": "verified-score.byzx",
                        },
                    ],
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        (digital_assets / "draft-score.byzx").write_text("{}", encoding="utf-8")
        (digital_assets / "draft-score.byzocr").write_text("pages: []\n", encoding="utf-8")
        (digital_assets / "draft-score.musicxml").write_text("<score-partwise/>", encoding="utf-8")
        (digital_assets / "draft-score-preview.png").write_bytes(b"preview")
        (digital_assets / "draft-source-1.png").write_bytes(b"source")
        (digital_assets / "verified-score.byzx").write_text("{}", encoding="utf-8")
        neanes_web = Path(self.temporary.name) / "neanes-web"
        neanes_web.mkdir()
        (neanes_web / "index.html").write_text("<!doctype html><title>Neanes</title>", encoding="utf-8")
        (neanes_web / "app.js").write_text("window.neanes = true;", encoding="utf-8")
        app = create_app(
            {
                "TESTING": True,
                "CACHE_DIR": self.temporary.name,
                "BYZ_DIR": str(Path(self.temporary.name) / "byz"),
                "COMPOSER": FakeComposer(),
                "DIGITAL_SCORES_CATALOG": str(catalog_path),
                "DIGITAL_SCORES_DIR": str(digital_assets),
                "DIGITAL_SCORES_REVIEW_DIR": str(Path(self.temporary.name) / "review-notes"),
                "NEANES_WEB_DIR": str(neanes_web),
                "REVIEW_USERNAME": "reviewer",
                "REVIEW_PASSWORD": "test-secret",
            }
        )
        client = app.test_client()
        response = client.get("/digital-scores")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([score["id"] for score in response.json], ["verified-score"])
        self.assertEqual(response.json[0]["assets"]["byzx"], "/digital-scores/verified-score/byzx")
        public_list = client.get("/digital-scores", headers={"Accept": "text/html"})
        self.assertEqual(public_list.status_code, 200)
        self.assertIn("Επαληθευμένες ψηφιακές παρτιτούρες", public_list.get_data(as_text=True))
        public_score = client.get("/digital-scores/verified-score/")
        self.assertEqual(public_score.status_code, 200)
        self.assertEqual(public_score.headers["Cache-Control"], "no-store, max-age=0")
        self.assertIn("Ελεγμένο μέλος", public_score.get_data(as_text=True))
        self.assertIn("digital-scores/neanes/app", public_score.get_data(as_text=True))
        public_html = public_score.get_data(as_text=True)
        asset_version = (digital_assets / "verified-score.byzx").stat().st_mtime_ns
        self.assertIn(
            f'const scoreUrl = "/digital-scores/verified-score/byzx?v={asset_version}";',
            public_html,
        )
        self.assertIn(
            f'const filename = "verified-score-{asset_version}.byzx";',
            public_html,
        )
        # A replaced public asset must get a new Neanes document name, not just
        # a cache-busted URL, because Neanes persists tabs by filename.
        os.utime(
            digital_assets / "verified-score.byzx",
            ns=(asset_version + 1_000_000_000, asset_version + 1_000_000_000),
        )
        revised = client.get("/digital-scores/verified-score/").get_data(as_text=True)
        revised_version = (digital_assets / "verified-score.byzx").stat().st_mtime_ns
        self.assertNotEqual(revised_version, asset_version)
        self.assertIn(f'const filename = "verified-score-{revised_version}.byzx";', revised)
        self.assertIn(f'const scoreUrl = "/digital-scores/verified-score/byzx?v={revised_version}";', revised)
        self.assertIn("reclaimReaderWidth", public_html)
        self.assertIn("useNeanesPageWidth", public_score.get_data(as_text=True))
        self.assertIn("startReaderSelfHealing", public_score.get_data(as_text=True))
        self.assertIn("ResizeObserver(onGeometryChange)", public_score.get_data(as_text=True))
        self.assertIn("orientationchange", public_score.get_data(as_text=True))
        self.assertIn("Kihem public reader", public_score.get_data(as_text=True))
        self.assertIn(".dv-groupview:has", public_score.get_data(as_text=True))
        self.assertIn('id="speed-select"', public_score.get_data(as_text=True))
        self.assertIn('"kihem-speed-verified-score"', public_score.get_data(as_text=True))
        self.assertIn("const fallback = 1.0;", public_score.get_data(as_text=True))
        self.assertIn("window.kihemPlaybackSpeed", public_score.get_data(as_text=True))
        # Each player states its own tempo in the URL; otherwise a service page
        # with several players lets the last frame's speed leak into the others.
        self.assertIn("neanes/app/?speed=1.0", public_score.get_data(as_text=True))
        self.assertIn("url.searchParams.set('speed'", public_score.get_data(as_text=True))
        self.assertIn('id="practice-play"', public_score.get_data(as_text=True))
        self.assertIn('id="pitch-colors-toggle"', public_score.get_data(as_text=True))
        self.assertIn("key.startsWith('workspace-')", public_score.get_data(as_text=True))
        # Neanes renders only visible pages: the tag must use element ids.
        self.assertIn("const index = n - elementIdBase;", public_score.get_data(as_text=True))
        self.assertNotIn("querySelectorAll('.element-box')).indexOf(box)", public_score.get_data(as_text=True))
        self.assertIn(".contextual-toolbar-panel", public_score.get_data(as_text=True))
        public_neanes = client.get("/digital-scores/neanes/app/")
        self.assertEqual(public_neanes.status_code, 200)
        self.assertIn("Neanes", public_neanes.get_data(as_text=True))
        self.assertEqual(client.get("/digital-scores/draft-score/").status_code, 404)
        self.assertEqual(client.get("/digital-scores/draft-score/byzx").status_code, 404)
        download = client.get("/digital-scores/verified-score/byzx")
        self.assertEqual(download.status_code, 200)
        self.assertEqual(download.mimetype, "application/json")
        download.close()

        review_path = "/review/digital-scores/draft-score"
        self.assertEqual(client.get(review_path).status_code, 401)
        authorization = {"Authorization": "Basic " + b64encode(b"reviewer:test-secret").decode()}
        review = client.get(
            review_path,
            headers={**authorization, "X-Forwarded-Prefix": "/kihem"},
        )
        self.assertEqual(review.status_code, 200)
        self.assertIn("Ιδιωτικός χώρος ελέγχου", review.get_data(as_text=True))
        review_html = review.get_data(as_text=True)
        self.assertIn(
            '/kihem/review/digital-scores/draft-score/asset/source?position=0',
            review_html,
        )
        self.assertIn("Πλήρης αρχική εικόνα Neanes", review_html)
        self.assertIn("Τεχνική ακρόαση", review_html)
        self.assertIn("Ενσωματωμένη ακρόαση Neanes", review_html)
        self.assertIn("Αποτέλεσμα OCR .byzocr", review_html)
        self.assertIn("Δοκιμαστική έντυπη πηγή · σ. 1", review_html)
        unpreviewed_review = client.get(
            "/review/digital-scores/verified-score",
            headers={**authorization, "X-Forwarded-Prefix": "/kihem"},
        )
        self.assertEqual(unpreviewed_review.status_code, 200)
        unpreviewed_html = unpreviewed_review.get_data(as_text=True)
        self.assertIn("Neanes · ενσωματωμένη προβολή εργασίας", unpreviewed_html)
        self.assertIn('class="review-inline-player"', unpreviewed_html)
        self.assertNotIn("MusicXML</a>", unpreviewed_html)
        playback = client.get(
            f"{review_path}/playback",
            headers={**authorization, "X-Forwarded-Prefix": "/kihem"},
        )
        self.assertEqual(playback.status_code, 200)
        playback_html = playback.get_data(as_text=True)
        self.assertIn('/kihem/review/neanes/app/', playback_html)
        self.assertIn('/kihem/review/digital-scores/draft-score/asset/byzx', playback_html)
        self.assertIn("/kihem/review/neanes/app/?speed=1.0", playback_html)
        self.assertIn("window.kihemPlaybackSpeed", playback_html)
        self.assertIn("reclaimReaderWidth", playback_html)
        self.assertIn("useNeanesPageWidth", playback_html)
        self.assertIn("kihem-neanes-reader-mode", playback_html)
        self.assertEqual(client.get("/review/neanes/app/").status_code, 401)
        neanes_index = client.get("/review/neanes/app/", headers=authorization)
        self.assertEqual(neanes_index.status_code, 200)
        self.assertIn("Neanes", neanes_index.get_data(as_text=True))
        neanes_index.close()
        source = client.get(f"{review_path}/asset/source?position=0", headers=authorization)
        self.assertEqual(source.status_code, 200)
        self.assertEqual(source.data, b"source")
        source.close()
        ocr = client.get(f"{review_path}/asset/ocr", headers=authorization)
        self.assertEqual(ocr.status_code, 200)
        self.assertEqual(ocr.mimetype, "application/yaml")
        ocr.close()
        saved = client.post(
            review_path,
            headers=authorization,
            data={"reviewer": "Δοκιμαστικός ψάλτης", "lyrics": "1", "notes": "Πρώτη σημείωση."},
        )
        self.assertEqual(saved.status_code, 200)
        self.assertIn("αποθηκεύτηκε", saved.get_data(as_text=True))
        note = json.loads((Path(self.temporary.name) / "review-notes" / "draft-score.json").read_text(encoding="utf-8"))
        self.assertTrue(note["checks"]["lyrics"])
        self.assertFalse(note["checks"]["neumes"])

    def test_public_score_shows_ison_mp3_controls_only_when_marks_exist(self):
        digital_assets = Path(self.temporary.name) / "digital-scores"
        digital_assets.mkdir()
        catalog_path = Path(self.temporary.name) / "digital-scores.json"

        def score(score_id):
            return {
                "id": score_id,
                "title": "Δοκιμή ισοκράτη",
                "incipit": "Δοκιμή",
                "tone_label": "Ἦχος α΄",
                "source_description": "Πρωτότυπη σάρωση",
                "transcription_by": "Δοκιμή",
                "review_state": "verified",
                "reviewed_by": "Πρωτοψάλτης δοκιμής",
                "byzx_filename": f"{score_id}.byzx",
            }

        catalog_path.write_text(
            json.dumps(
                {"schema": 1, "scores": [score("with-ison"), score("without-ison")]},
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        (digital_assets / "with-ison.byzx").write_text(
            json.dumps(
                {
                    "staff": {
                        "elements": [
                            {"elementType": "Martyria", "note": "Pa"},
                            {"elementType": "Note", "ison": "Ison.Pa"},
                            {"elementType": "Note"},
                            {"elementType": "Note", "ison": "Ison.Thi"},
                        ]
                    }
                }
            ),
            encoding="utf-8",
        )
        (digital_assets / "without-ison.byzx").write_text(
            json.dumps({"staff": {"elements": [{"elementType": "Martyria", "note": "Pa"}]}}),
            encoding="utf-8",
        )
        neanes_web = Path(self.temporary.name) / "neanes-web"
        neanes_web.mkdir()
        (neanes_web / "index.html").write_text("<!doctype html><title>Neanes</title>", encoding="utf-8")
        app = create_app(
            {
                "TESTING": True,
                "CACHE_DIR": self.temporary.name,
                "BYZ_DIR": str(Path(self.temporary.name) / "byz"),
                "COMPOSER": FakeComposer(),
                "DIGITAL_SCORES_CATALOG": str(catalog_path),
                "DIGITAL_SCORES_DIR": str(digital_assets),
                "NEANES_WEB_DIR": str(neanes_web),
            }
        )
        client = app.test_client()

        with_marks = client.get("/digital-scores/with-ison/")
        self.assertEqual(with_marks.status_code, 200)
        text = with_marks.get_data(as_text=True)
        self.assertIn('id="ison-mp3-toggle"', text)
        self.assertIn("Ίσον mp3: ON", text)
        self.assertIn('id="ison-mp3-toggle" class="quiet-button ison-toggle" type="button" aria-pressed="true"', text)
        self.assertIn("localStorage.getItem(mp3Key) !== 'off'", text)
        self.assertIn("localStorage.getItem('kihem-ison-mp3') !== 'off'", text)
        self.assertIn('id="melody-toggle"', text)
        self.assertIn("'kihem-melody'", text)
        self.assertIn("'kihem-ison-mp3'", text)
        self.assertIn('id="ison-mp3-volume"', text)
        self.assertIn('"Ison.Pa"', text)
        self.assertIn("const isonMarkNumbers =", text)
        self.assertIn("const isonLabels =", text)
        self.assertIn("isonLabels[number]", text)
        self.assertIn("const isonUnisonMark = 'Ison.Unison'", text)
        self.assertIn("createMediaElementSource", text)
        self.assertIn("kihemIsonGesture", text)

        without_marks = client.get("/digital-scores/without-ison/")
        self.assertEqual(without_marks.status_code, 200)
        without_text = without_marks.get_data(as_text=True)
        # The three switches are always shown; without ison marks the mp3 one is disabled.
        self.assertIn('id="ison-mp3-toggle"', without_text)
        self.assertIn('id="ison-mp3-toggle" class="quiet-button ison-toggle" type="button" aria-pressed="false" disabled', without_text)
        self.assertNotIn("const isonUnisonMark", without_text)
        self.assertNotIn("createMediaElementSource", without_text)

    def test_public_score_without_marks_renders_the_automatic_ison_label(self):
        digital_assets = Path(self.temporary.name) / "digital-scores"
        digital_assets.mkdir()
        catalog_path = Path(self.temporary.name) / "digital-scores.json"
        catalog_path.write_text(
            json.dumps(
                {
                    "schema": 1,
                    "scores": [
                        {
                            "id": "auto-ison",
                            "title": "Δοκιμή αυτόματου ισοκράτη",
                            "incipit": "Δοκιμή",
                            "tone_label": "Ἦχος α΄",
                            "source_description": "Πρωτότυπη σάρωση",
                            "transcription_by": "Δοκιμή",
                            "review_state": "verified",
                            "reviewed_by": "Πρωτοψάλτης δοκιμής",
                            "byzx_filename": "auto-ison.byzx",
                        }
                    ],
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        (digital_assets / "auto-ison.byzx").write_text(
            json.dumps(
                {
                    "staff": {
                        "elements": [
                            {"elementType": "Martyria", "note": "Pa"},
                            {"elementType": "Note"},
                            {"elementType": "Note"},
                        ]
                    }
                }
            ),
            encoding="utf-8",
        )
        (digital_assets / "auto-ison.notes.json").write_text(
            json.dumps({"schema": 1, "physical": {"1": ["Pa"], "2": ["Vou"]}}),
            encoding="utf-8",
        )
        neanes_web = Path(self.temporary.name) / "neanes-web"
        neanes_web.mkdir()
        (neanes_web / "index.html").write_text("<!doctype html><title>Neanes</title>", encoding="utf-8")
        app = create_app(
            {
                "TESTING": True,
                "CACHE_DIR": self.temporary.name,
                "BYZ_DIR": str(Path(self.temporary.name) / "byz"),
                "COMPOSER": FakeComposer(),
                "DIGITAL_SCORES_CATALOG": str(catalog_path),
                "DIGITAL_SCORES_DIR": str(digital_assets),
                "NEANES_WEB_DIR": str(neanes_web),
            }
        )
        response = app.test_client().get("/digital-scores/auto-ison/")
        self.assertEqual(response.status_code, 200)
        text = response.get_data(as_text=True)
        self.assertIn('id="ison-mp3-toggle"', text)
        self.assertIn("Ίσον mp3: ON", text)
        self.assertIn('"Ison.Pa"', text)
        self.assertIn("αυτόματη προεπιλογή, όχι από το PDF", text)
        self.assertIn("const isonAuto = true", text)

    def test_isokratis_audio_routes_only_serve_catalogued_mp3_files(self):
        ison = self.client.get("/isokratis/ison/60.mp3")
        self.assertEqual(ison.status_code, 200)
        self.assertEqual(ison.mimetype, "audio/mpeg")
        self.assertEqual(ison.data, b"test-ison")
        ison.close()

        prosomia = self.client.get("/isokratis/prosomia/1-ouraniwn.mp3")
        self.assertEqual(prosomia.status_code, 200)
        self.assertEqual(prosomia.mimetype, "audio/mpeg")
        self.assertEqual(prosomia.data, b"test-prosomia")
        prosomia.close()
        prosomia_m4a = self.client.get("/isokratis/prosomia/ηχος_πλ.β_θεος_κυριος.m4a")
        self.assertEqual(prosomia_m4a.status_code, 200)
        self.assertEqual(prosomia_m4a.mimetype, "audio/mp4")
        self.assertEqual(prosomia_m4a.data, b"test-prosomia-m4a")
        prosomia_m4a.close()

        self.assertEqual(self.client.get("/isokratis/prosomia/not-for-web.pdf").status_code, 404)
        self.assertEqual(self.client.get("/isokratis/prosomia/../isokratis/60.mp3").status_code, 404)

    def test_melodos_audio_route_serves_cache_and_rejects_other_origins(self):
        source = "https://melodos.com/akolouthies/mousika/litourgia/example.mp3"
        cache = self.app.extensions["kihem_melodos_audio_cache"]
        cache._cache_path(source).write_bytes(b"cached-melodos-audio")

        response = self.client.get("/melodos-audio", query_string={"url": source})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "audio/mpeg")
        self.assertEqual(response.data, b"cached-melodos-audio")
        response.close()

        rejected = self.client.get(
            "/melodos-audio",
            query_string={"url": "https://example.invalid/akolouthies/mousika/a.mp3"},
        )
        self.assertEqual(rejected.status_code, 400)
