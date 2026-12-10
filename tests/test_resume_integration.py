"""Member 3 regression checks for the combined 996-job Streamlit project."""

import runpy
import sys
import types
import unittest
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch

from job_data import find_matching_jobs, load_active_resume_jobs
from job_search import search_jobs
from recommendation import calculate_profile_similarity
from resume_chat import build_resume_reply
from resume_parser import build_profile, extract_skills
from search_engine import get_engine, tokenize


PROJECT_DIR = Path(__file__).resolve().parent.parent


# A small uploaded-file stand-in lets us test file handling without a browser.
class ExampleUpload:
    def __init__(self, name, content):
        self.name = name
        self.content = content

    def getvalue(self):
        return self.content


# Streamlit stores chatbot history and previous searches in a dictionary.
class FakeSession(dict):
    def __getattr__(self, name):
        return self[name]

    def __setattr__(self, name, value):
        self[name] = value


def run_chatbot_once(text=None, upload=None, click_upload=False, session=None):
    # Run our real chatbot with fake visual elements and no Streamlit server.
    fake = types.ModuleType("streamlit")
    fake.session_state = session if session is not None else FakeSession()
    fake.chat_message = lambda *args, **kwargs: nullcontext()
    fake.container = lambda *args, **kwargs: nullcontext()
    fake.expander = lambda *args, **kwargs: nullcontext()
    for name in ("title", "caption", "write", "markdown"):
        setattr(fake, name, lambda *args, **kwargs: None)
    fake.file_uploader = lambda *args, **kwargs: upload
    fake.button = lambda *args, **kwargs: click_upload
    fake.checkbox = lambda *args, **kwargs: False
    fake.chat_input = lambda *args, **kwargs: text

    # Fake job cards so importing the teammate's UI doesn't require Streamlit.
    cards = types.ModuleType("job_cards")
    cards.RESULT_LIMIT = 5
    cards.show_job_cards = lambda jobs: None

    with patch.dict(sys.modules, {"streamlit": fake, "job_cards": cards}):
        runpy.run_path(str(PROJECT_DIR / "chatbot.py"), run_name="__main__")

    return fake.session_state["messages"], fake.session_state


class TeamSearchRegressionTests(unittest.TestCase):
    """These expected outputs were captured from the ORIGINAL teammate ZIP."""

    def test_active_dataset_has_996_jobs(self):
        self.assertEqual(len(get_engine().jobs), 996)

    def test_team_engine_and_resume_matcher_have_identical_job_ids(self):
        expected_ids = {job["job_id"] for job in get_engine().jobs}
        actual = load_active_resume_jobs()
        self.assertEqual(len(actual), 996)
        self.assertEqual({job["job_id"] for job in actual}, expected_ids)

    def test_software_engineer_search_unchanged(self):
        jobs = search_jobs("Software engineer", "")
        self.assertEqual(len(jobs), 206)
        self.assertEqual([j["job_id"] for j in jobs[:3]],
                         ["3902350304", "3900071205", "3904365832"])

    def test_java_jersey_city_search_unchanged(self):
        jobs = search_jobs("java developer", "Jersey City")
        self.assertEqual(len(jobs), 1)
        self.assertEqual(jobs[0]["job_id"], "3884912496")

    def test_jersey_city_location_only_search_unchanged(self):
        jobs = search_jobs("", "Jersey City")
        self.assertEqual([j["job_id"] for j in jobs],
                         ["3884912496", "3902737885"])

    def test_python_developer_search_unchanged(self):
        jobs = search_jobs("python developer", "")
        self.assertEqual(len(jobs), 112)
        self.assertEqual(jobs[0]["job_id"], "3894548567")

    def test_denver_search_unchanged(self):
        jobs = search_jobs("software engineer", "Denver")
        self.assertEqual(len(jobs), 3)
        self.assertEqual([j["job_id"] for j in jobs],
                         ["3903431055", "3900084007", "3900080538"])

    def test_experience_filter_unchanged(self):
        jobs = search_jobs("java developer", "Jersey City", "entry level")
        self.assertEqual(len(jobs), 1)
        self.assertEqual(jobs[0]["job_id"], "3884912496")

    def test_technical_tokenizer_unchanged(self):
        tokens = tokenize("C++ C# .NET Node.js")
        for term in ("c++", "c#", ".net", "node.js"):
            self.assertIn(term, tokens)

    def test_chatbot_software_engineer_reply_keeps_all_results(self):
        messages, _ = run_chatbot_once("Software engineer")
        self.assertEqual(messages[-1]["text"],
                         "206 jobs for “Software engineer” found.")
        self.assertEqual(len(messages[-1]["jobs"]), 206)
        self.assertEqual(messages[-1]["jobs"][0]["job_id"], "3902350304")
        self.assertNotIn("resume_mode", messages[-1])

    def test_chatbot_skill_phrase_filters_results(self):
        messages, _ = run_chatbot_once("Find Python developer jobs requiring SQL")
        reply = messages[-1]
        expected = search_jobs("Python developer", "", skills="SQL")
        self.assertTrue(reply["jobs"])
        self.assertEqual([job["job_id"] for job in reply["jobs"]],
                         [job["job_id"] for job in expected])
        self.assertTrue(all("sql" in tokenize(job["skills"]) for job in reply["jobs"]))
        self.assertIn("requiring SQL", reply["text"])
        self.assertNotIn("resume_mode", reply)

    def test_typed_python_still_uses_teammate_search(self):
        messages, _ = run_chatbot_once("python")
        self.assertEqual(messages[-1]["text"], "50 jobs for “python” found.")
        self.assertNotIn("resume_mode", messages[-1])

    def test_followup_still_uses_previous_title(self):
        session = FakeSession()
        run_chatbot_once("Java developer in Jersey City", session=session)
        messages, _ = run_chatbot_once("Only in Jersey City", session=session)
        self.assertEqual(messages[-1]["text"],
                         "1 job for “Java developer” in Jersey City found.")
        self.assertEqual(messages[-1]["jobs"][0]["job_id"], "3884912496")

    def test_text_search_does_not_use_resume_even_if_file_selected(self):
        uploaded = ExampleUpload("resume.txt", b"Python SQL Git")
        messages, _ = run_chatbot_once("Software engineer", upload=uploaded)
        self.assertEqual(messages[-1]["text"],
                         "206 jobs for “Software engineer” found.")
        self.assertNotIn("resume_mode", messages[-1])


class ResumeIntegrationTests(unittest.TestCase):
    def test_skill_extraction_is_whole_word(self):
        self.assertEqual(extract_skills("I use JavaScript and SQL."),
                         ["javascript", "sql"])

    def test_resume_jobs_share_teammate_company_fields(self):
        original = get_engine().jobs[0]
        converted = load_active_resume_jobs()[0]
        self.assertEqual(converted["company"], original["company_name"])
        self.assertEqual(converted["experience"], original["experience_level"])

    def test_txt_resume_matches_active_dataset(self):
        answer = build_resume_reply(ExampleUpload("skills.txt", b"Python SQL Flask Git"))
        self.assertTrue(answer["resume_mode"])
        self.assertIn("python", answer["resume_skills"])
        self.assertTrue(answer["resume_jobs"])
        self.assertLessEqual(len(answer["resume_jobs"]), 10)
        active_ids = {j["job_id"] for j in get_engine().jobs}
        self.assertTrue(all(job["job_id"] in active_ids for job in answer["resume_jobs"]))

    def test_pdf_resume_matches_active_dataset(self):
        file = PROJECT_DIR / "sample_resumes" / "01_experienced_backend_engineer.pdf"
        answer = build_resume_reply(ExampleUpload("backend.pdf", file.read_bytes()))
        self.assertIn("python", answer["resume_skills"])
        self.assertTrue(answer["resume_jobs"])

    def test_resume_scores_sorted(self):
        answer = build_resume_reply(ExampleUpload("skills.txt", b"Python SQL"))
        scores = [job["profile_score"] for job in answer["resume_jobs"]]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertTrue(all(score >= 0.10 for score in scores))

    def test_resume_recommendations_remove_duplicates_before_limit(self):
        sample = PROJECT_DIR / "sample_resumes" / "03_midlevel_data_analyst.txt"
        jobs = build_resume_reply(ExampleUpload(sample.name, sample.read_bytes()))["resume_jobs"]
        unique = {
            tuple(" ".join(job[field].casefold().split())
                  for field in ("title", "company", "location", "description"))
            for job in jobs
        }
        self.assertEqual(len(jobs), 10)
        self.assertEqual(len(unique), len(jobs))

    def test_no_skills_does_not_create_weak_job_matches(self):
        answer = build_resume_reply(ExampleUpload("generic.txt", b"I need any job. Please hire me."))
        self.assertEqual(answer["resume_jobs"], [])
        self.assertIn("No matching jobs", answer["text"])

    def test_no_skills_sample_does_not_create_weak_matches(self):
        sample = PROJECT_DIR / "sample_resumes" / "05_fast_food_only_no_tech_skills.txt"
        answer = build_resume_reply(ExampleUpload("food.txt", sample.read_bytes()))
        self.assertEqual(answer["resume_jobs"], [])

    def test_invalid_pdf_does_not_crash(self):
        answer = build_resume_reply(ExampleUpload("broken.pdf", b"invalid file"))
        self.assertIn("Could not", answer["text"])
        self.assertEqual(answer["resume_jobs"], [])

    def test_unsupported_extension_does_not_crash(self):
        answer = build_resume_reply(ExampleUpload("bad.docx", b"file content"))
        self.assertIn("PDF or TXT", answer["text"])
        self.assertFalse(answer["resume_jobs"])

    def test_chatbot_upload_button_handles_resume(self):
        upload = ExampleUpload("skills.txt", b"Python SQL Flask")
        messages, _ = run_chatbot_once(None, upload=upload, click_upload=True)
        self.assertEqual(messages[-2]["filename"], "skills.txt")
        self.assertTrue(messages[-1]["resume_mode"])
        self.assertTrue(messages[-1]["resume_jobs"])

    def test_chatbot_upload_without_button_does_not_change_results(self):
        upload = ExampleUpload("skills.txt", b"Python SQL Flask")
        messages, _ = run_chatbot_once(None, upload=upload, click_upload=False)
        self.assertEqual(messages, [])

    def test_resumes_do_not_mutate_teammate_engine_jobs(self):
        first_before = dict(get_engine().jobs[0])
        build_resume_reply(ExampleUpload("skills.txt", b"Python SQL"))
        self.assertEqual(get_engine().jobs[0], first_before)

    def test_resume_then_ordinary_chat_keeps_original_search(self):
        session = FakeSession()
        upload = ExampleUpload("skills.txt", b"Python SQL Flask")
        run_chatbot_once(None, upload=upload, click_upload=True, session=session)
        messages, _ = run_chatbot_once("Software engineer", session=session)
        self.assertTrue(messages[1]["resume_mode"])
        self.assertEqual(messages[-1]["text"],
                         "206 jobs for “Software engineer” found.")


if __name__ == "__main__":
    unittest.main()
