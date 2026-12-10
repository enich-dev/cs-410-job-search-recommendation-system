from pathlib import Path
import tempfile
from pypdf.errors import PdfReadError

from job_data import find_matching_jobs, load_active_resume_jobs
from resume_parser import build_profile, extract_resume_text


def build_resume_reply(uploaded_file):
    # Member 3: only an explicit PDF/TXT upload starts resume matching.
    # Regular typed searches continue through the team's existing chatbot.
    try:
        if uploaded_file is None:
            raise ValueError("Please attach a PDF or TXT resume.")

        ending = Path(uploaded_file.name).suffix.lower()
        if ending not in (".pdf", ".txt"):
            raise ValueError("Please upload a PDF or TXT file.")

        temp_path = None
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=ending) as temp_file:
                temp_file.write(uploaded_file.getvalue())
                temp_path = Path(temp_file.name)
            resume_text = extract_resume_text(temp_path)
        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)

        profile = build_profile(resume_text)

        # Member 3: rank resumes against the team's active 996-job dataset.
        # Requiring a recognized skill prevents generic text from producing
        # misleading weak matches; this does not affect regular searches.
        matches = []
        if profile["skills"]:
            matches = find_matching_jobs(profile, load_active_resume_jobs())

        if matches:
            reply = f"Found {len(matches)} matching jobs from our dataset."
        else:
            reply = "No matching jobs found in our dataset for those skills or resume details."

        return {
            "role": "assistant",
            "text": reply,
            "resume_mode": True,
            "resume_skills": profile["skills"],
            "resume_jobs": matches,
        }

    except (OSError, ValueError, KeyError, RuntimeError, PdfReadError) as error:
        # Show a readable error without crashing the Streamlit chatbot.
        return {
            "role": "assistant",
            "text": f"Could not read or match that resume: {error}",
            "resume_mode": True,
            "resume_skills": [],
            "resume_jobs": [],
        }


# Member 3: display extracted skills and recommendation scores inside the chat.
def show_resume_results(message):
    import streamlit as st

    skills = message.get("resume_skills", [])
    st.write("**Skills found:** " + (", ".join(skills) if skills else "None from our skills list"))

    jobs = message.get("resume_jobs", [])
    if jobs:
        st.caption("Similarity is based on TF-IDF and cosine similarity, not a hiring probability.")

    for number, job in enumerate(jobs, start=1):
        with st.container(border=True):
            st.markdown(f"**{number}. {job['title']}**")
            st.caption(f"{job['company']} · {job['location']}")
            st.write(f"Experience: {job['experience'] or 'Not specified'}")
            st.write(f"Similarity score: {job['profile_score']:.3f}")
            matched = job["matching_skills"]
            st.write("Matching skills: " + (", ".join(matched) if matched else "None found"))
            with st.expander("Job description"):
                st.write(job["description"])
