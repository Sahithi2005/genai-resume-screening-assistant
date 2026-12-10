import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from resume_screener import dataset, matcher, skills  # noqa: E402
from resume_screener.storage import Store  # noqa: E402

JD = "We need a data analyst with Python, SQL, Power BI and strong communication. Docker is a plus."
GOOD = "Data analyst with 4 years using Python, pandas and SQL. Built Power BI dashboards. Excellent communication skills. Docker."
PARTIAL = "Analyst who uses Excel and some SQL for reporting."
OFFTOPIC = "Registered nurse providing patient care on a cardiac ward."


class SkillTest(unittest.TestCase):
    def test_extraction_word_boundaries(self):
        sk = skills.extract_skills("Java developer; also JavaScript. Experience with C++ and React.js")
        self.assertIn("java", sk); self.assertIn("javascript", sk); self.assertIn("c++", sk); self.assertIn("react", sk)
        self.assertNotIn("r", skills.extract_skills("Learned research methods"))     # 'r' must not match inside words
        self.assertNotIn("java", skills.extract_skills("Only JavaScript here"))      # java != javascript

    def test_llm_hallucinated_skills_dropped(self):
        kept = skills.validate_llm_skills(["python", "kubernetes", "sql"], "I write Python and SQL daily.")
        self.assertEqual(kept, {"python", "sql"})

    def test_llm_extractor_uses_validation(self):
        fake = lambda body, headers: {"content": [{"type": "text", "text": '["python", "tensorflow"]'}]}  # noqa: E731
        out = skills.llm_extract_skills("Python developer", api_key="k", transport=fake)
        self.assertEqual(out, {"python"})

    def test_llm_unavailable_returns_none(self):
        import os; os.environ.pop("ANTHROPIC_API_KEY", None)
        self.assertIsNone(skills.llm_extract_skills("x"))


class MatcherTest(unittest.TestCase):
    def test_ordering_and_gaps(self):
        g, p, o = (matcher.screen(t, JD) for t in (GOOD, PARTIAL, OFFTOPIC))
        self.assertGreater(g.score, p.score); self.assertGreater(p.score, o.score)
        self.assertEqual(g.verdict, "Strong match")
        self.assertIn("power bi", p.missing)
        self.assertEqual(o.matched, [])

    def test_jd_without_known_skills_uses_text_similarity(self):
        s = matcher.screen("gardening and landscaping expert", "looking for a landscaping gardener")
        self.assertEqual(s.skill_coverage, 0.0); self.assertEqual(s.score, s.text_similarity)

    def test_empty_resume_is_safe(self):
        self.assertEqual(matcher.screen("", JD).score, 0.0)


class StorageTest(unittest.TestCase):
    def test_save_and_rank(self):
        st = Store(); job = st.add_job("analyst", JD)
        for ref, txt in (("a", GOOD), ("b", PARTIAL), ("c", OFFTOPIC)):
            st.save(ref, job, matcher.screen(txt, JD))
        self.assertEqual([r[0] for r in st.top(job)], ["a", "b", "c"])


class DatasetTest(unittest.TestCase):
    def test_helpful_error_when_missing(self):
        with self.assertRaisesRegex(FileNotFoundError, "snehaanbhawal"):
            dataset.load("nope.csv")


if __name__ == "__main__":
    unittest.main()
