from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from . import services
from .models import Bookmark, Peribahasa, Progress, StudyDay, Suggestion, Theme

User = get_user_model()


class BaseCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_peribahasa", verbosity=0)
        cls.user = User.objects.create_user("ali", password="Rahsia12345")

    def login(self):
        self.client.login(username="ali", password="Rahsia12345")


class DataTests(BaseCase):
    def test_seed_is_idempotent_and_complete(self):
        n = Peribahasa.objects.count()
        self.assertGreaterEqual(n, 100)
        call_command("seed_peribahasa", verbosity=0)
        self.assertEqual(Peribahasa.objects.count(), n)
        self.assertEqual(Theme.objects.count(), 10)
        for p in Peribahasa.objects.all():
            self.assertTrue(p.meaning, p.text)
            self.assertTrue(p.themes.exists(), p.text)

    def test_if_empty_skips(self):
        Peribahasa.objects.filter(text="Hemat pangkal kaya").update(meaning="diubah admin")
        call_command("seed_peribahasa", "--if-empty", verbosity=0)
        self.assertEqual(Peribahasa.objects.get(text="Hemat pangkal kaya").meaning, "diubah admin")


class ServiceTests(BaseCase):
    def test_daily_is_stable_for_same_day(self):
        d = date(2026, 12, 12)
        self.assertEqual(services.daily_pick(d).id, services.daily_pick(d).id)
        self.assertNotEqual(services.daily_pick(d).id, services.daily_pick(d + timedelta(days=1)).id)

    def test_situation_search_finds_relevant(self):
        top = [p.text for p, _, _ in services.search_situation("kawan saya malas study", limit=6)]
        self.assertTrue(any(t in top for t in ["Rajin pangkal pandai", "Berat tulang"]), top)
        top = [p.text for p, _, _ in services.search_situation("nak jimat duit", limit=6)]
        self.assertIn("Hemat pangkal kaya", top)

    def test_leitner_up_and_reset(self):
        p = Peribahasa.objects.first()
        pr = services.record_answer(self.user, p, True)
        self.assertEqual(pr.box, 2)
        self.assertEqual(pr.next_due, timezone.localdate() + timedelta(days=1))
        for _ in range(6):
            pr = services.record_answer(self.user, p, True)
        self.assertEqual(pr.box, 5)
        pr = services.record_answer(self.user, p, False)
        self.assertEqual(pr.box, 1)
        self.assertEqual(pr.correct_count, 7)
        self.assertEqual(pr.wrong_count, 1)

    def test_guest_answer_not_saved(self):
        from django.contrib.auth.models import AnonymousUser
        self.assertIsNone(services.record_answer(AnonymousUser(), Peribahasa.objects.first(), True))

    def test_streak(self):
        today = timezone.localdate()
        for i in (0, 1, 2, 4):
            StudyDay.objects.create(user=self.user, date=today - timedelta(days=i))
        self.assertEqual(services.current_streak(self.user), 3)

    def test_practice_builders(self):
        m = services.build_match(5)
        self.assertEqual(len(m["pairs"]), 5)
        self.assertEqual({p["id"] for p in m["pairs"]}, {x["id"] for x in m["meanings"]})
        f = services.build_fill(6)
        self.assertGreaterEqual(len(f["questions"]), 4)
        for q in f["questions"]:
            self.assertIn(q["answer"], q["options"])
            self.assertEqual(len(set(q["options"])), 4)
            self.assertIn("_____", q["masked"])
        c = services.build_context(6)
        self.assertEqual(len(c["questions"]), 6)
        for q in c["questions"]:
            self.assertIn("_____", q["sentence"])
            self.assertIn(q["answer"], [o["id"] for o in q["options"]])
            self.assertEqual(len({o["id"] for o in q["options"]}), 4)


class ApiTests(BaseCase):
    def test_list_filter_and_pagination(self):
        r = self.client.get("/api/peribahasa/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["count"], Peribahasa.objects.count())
        self.assertEqual(len(r.json()["results"]), 12)
        r = self.client.get("/api/peribahasa/", {"theme": "kerjasama"})
        self.assertTrue(all(any(t["slug"] == "kerjasama" for t in p["themes"]) for p in r.json()["results"]))
        r = self.client.get("/api/peribahasa/", {"q": "hemat"})
        self.assertEqual(r.json()["results"][0]["text"], "Hemat pangkal kaya")
        r = self.client.get("/api/peribahasa/", {"type": "simpulan"})
        self.assertTrue(all(p["type"] == "simpulan" for p in r.json()["results"]))

    def test_unpublished_hidden(self):
        Peribahasa.objects.filter(text="Hemat pangkal kaya").update(is_published=False)
        r = self.client.get("/api/peribahasa/", {"q": "hemat pangkal"})
        self.assertEqual(r.json()["count"], 0)

    def test_daily_themes_situasi(self):
        self.assertEqual(self.client.get("/api/daily/").status_code, 200)
        t = self.client.get("/api/themes/").json()
        self.assertEqual(len(t), 10)
        self.assertTrue(all("count" in x for x in t))
        r = self.client.get("/api/situasi/", {"q": "orang sombong"})
        self.assertEqual(r.status_code, 200)
        self.assertGreater(r.json()["count"], 0)
        self.assertIn("matched", r.json()["results"][0])
        self.assertEqual(self.client.get("/api/situasi/", {"q": "ab"}).status_code, 400)

    def test_practice_endpoints(self):
        for mode in ("padan", "lengkap", "ayat"):
            self.assertEqual(self.client.get(f"/api/practice/{mode}/").status_code, 200)
        self.assertEqual(self.client.get("/api/practice/salah/").status_code, 404)

    def test_answer_guest_vs_user(self):
        p = Peribahasa.objects.first()
        r = self.client.post("/api/practice/answer/", {"id": p.id, "correct": True}, content_type="application/json")
        self.assertEqual(r.json(), {"saved": False})
        self.login()
        r = self.client.post("/api/practice/answer/", {"id": p.id, "correct": True}, content_type="application/json")
        self.assertTrue(r.json()["saved"])
        self.assertEqual(r.json()["box"], 2)
        self.assertEqual(r.json()["streak"], 1)

    def test_bookmarks_require_login_and_toggle(self):
        p = Peribahasa.objects.first()
        r = self.client.post("/api/bookmarks/toggle/", {"id": p.id}, content_type="application/json")
        self.assertIn(r.status_code, (401, 403))
        self.login()
        r = self.client.post("/api/bookmarks/toggle/", {"id": p.id}, content_type="application/json")
        self.assertTrue(r.json()["bookmarked"])
        lst = self.client.get("/api/peribahasa/", {"bookmarked": 1}).json()
        self.assertEqual(lst["count"], 1)
        self.assertTrue(lst["results"][0]["is_bookmarked"])
        self.assertEqual(self.client.get("/api/bookmarks/").json()["count"], 1)
        r = self.client.post("/api/bookmarks/toggle/", {"id": p.id}, content_type="application/json")
        self.assertFalse(r.json()["bookmarked"])
        self.assertEqual(Bookmark.objects.count(), 0)

    def test_flashcards_flow(self):
        r = self.client.get("/api/flashcards/").json()
        self.assertTrue(r["guest"])
        self.assertEqual(len(r["cards"]), 10)
        self.login()
        r = self.client.get("/api/flashcards/").json()
        self.assertEqual(len(r["cards"]), 10)
        self.assertTrue(all(c["box"] == 0 for c in r["cards"]))
        cid = r["cards"][0]["id"]
        self.client.post("/api/flashcards/review/", {"id": cid, "known": True}, content_type="application/json")
        r2 = self.client.get("/api/flashcards/").json()
        self.assertNotIn(cid, [c["id"] for c in r2["cards"]])  # box 2 -> due esok

    def test_progress_requires_login(self):
        self.assertIn(self.client.get("/api/progress/").status_code, (401, 403))
        self.login()
        self.client.post("/api/practice/answer/", {"id": Peribahasa.objects.first().id, "correct": True},
                         content_type="application/json")
        d = self.client.get("/api/progress/").json()
        self.assertEqual(d["seen"], 1)
        self.assertEqual(d["streak"], 1)
        self.assertEqual(d["accuracy"], 100)
        self.assertEqual(len(d["days"]), 14)

    def test_suggestions(self):
        r = self.client.post("/api/suggestions/", {"text": "Contoh baharu sahaja", "meaning": "Maksud yang cukup panjang"},
                             content_type="application/json")
        self.assertIn(r.status_code, (401, 403))
        self.login()
        r = self.client.post("/api/suggestions/", {"text": "Hemat pangkal kaya", "meaning": "Maksud yang cukup panjang"},
                             content_type="application/json")
        self.assertEqual(r.status_code, 400)  # sudah wujud
        r = self.client.post("/api/suggestions/", {"text": "Contoh baharu sahaja", "meaning": "pendek"},
                             content_type="application/json")
        self.assertEqual(r.status_code, 400)
        r = self.client.post("/api/suggestions/", {"text": "Contoh baharu sahaja", "meaning": "Maksud yang cukup panjang"},
                             content_type="application/json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Suggestion.objects.get().status, "pending")
        self.assertEqual(len(self.client.get("/api/suggestions/").json()), 1)

    def test_api_index(self):
        r = self.client.get("/api/")
        self.assertIn("endpoints", r.json())


class PageTests(BaseCase):
    def test_public_pages_render(self):
        for name in ("home", "explore", "situasi", "learn", "about", "login", "register", "offline"):
            r = self.client.get(reverse(name))
            self.assertEqual(r.status_code, 200, name)
        pk = Peribahasa.objects.first().pk
        r = self.client.get(reverse("detail", args=[pk]))
        self.assertContains(r, Peribahasa.objects.get(pk=pk).text)

    def test_protected_pages_redirect(self):
        for name in ("progress", "bookmarks", "suggest"):
            r = self.client.get(reverse(name))
            self.assertEqual(r.status_code, 302, name)
            self.assertIn("/accounts/login/", r["Location"])

    def test_protected_pages_for_user(self):
        self.login()
        for name in ("progress", "bookmarks", "suggest", "home"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)

    def test_pwa_files(self):
        r = self.client.get("/sw.js")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r["Service-Worker-Allowed"], "/")
        r = self.client.get("/manifest.webmanifest")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["display"], "standalone")

    def test_register_logs_in(self):
        r = self.client.post(reverse("register"), {
            "username": "baharu", "password1": "KataLaluan9876!", "password2": "KataLaluan9876!"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(int(self.client.session["_auth_user_id"]), User.objects.get(username="baharu").pk)

    def test_logout_post(self):
        self.login()
        r = self.client.post(reverse("logout"))
        self.assertEqual(r.status_code, 302)
        self.assertNotIn("_auth_user_id", self.client.session)
