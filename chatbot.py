import streamlit as st

from job_cards import RESULT_LIMIT, show_job_cards
from job_search import search_jobs
from query_parser import SearchQuery, parse_query

# Member 3: resume uploads and content-based matching are separate from search.
from resume_chat import build_resume_reply, show_resume_results


def show_message(message, message_id):
    role = message["role"]
    icon = ":material/person:" if role == "user" else ":material/search:"

    with st.chat_message(role, avatar=icon):
        st.write(message["text"])

        if message.get("filename"):
            st.caption("Attached resume: " + message["filename"])

        if message.get("resume_mode"):
            show_resume_results(message)

        jobs = message.get("jobs", [])
        show_all = False

        if len(jobs) > RESULT_LIMIT and not message.get("resume_mode"):
            show_all = st.checkbox(
                "Show all results",
                key=f"chat_show_all_{message_id}"
            )

            visible_count = len(jobs) if show_all else RESULT_LIMIT
            st.caption(f"Showing {visible_count} of {len(jobs)} jobs.")

        if message.get("resume_mode"):
            show_job_cards(jobs)
        else:
            show_job_cards(jobs if show_all else jobs[:RESULT_LIMIT])

st.title("Job Search")
st.caption("Try a job title or a search like “Jobs in Jersey City.”")

messages = st.session_state.setdefault("messages", [])
for i, message in enumerate(messages):
    show_message(message, i)

# Member 3: separate uploader avoids a file-drag overlay on st.chat_input.
resume_file = st.file_uploader(
    "Attach a resume (PDF or TXT)",
    type=["pdf", "txt"],
    key="chat_resume_upload",
)

# Only this explicit button calls the resume recommender. Regular chat
# messages below always use the teammate's ORIGINAL ranking and filters.
if resume_file is not None and st.button("Find jobs matching this resume"):
    user_message = {
        "role": "user",
        "text": "Find jobs matching my resume",
        "filename": resume_file.name,
    }
    messages.append(user_message)
    show_message(user_message, len(messages) - 1)

    answer = build_resume_reply(resume_file)
    messages.append(answer)
    show_message(answer, len(messages) - 1)

if prompt := st.chat_input("Java developer in Jersey City"):
    user_message = {"role": "user", "text": prompt}
    messages.append(user_message)
    show_message(user_message, len(messages) - 1)

    previous = st.session_state.get("active_query")
    if previous is None:
        previous = SearchQuery(title=st.session_state.get("active_title", ""))
    query = parse_query(prompt, previous)
    title, location = query.title, query.location
    experience = query.experience_level

    if experience or query.skills or any(char.isalnum() or char == "_" for char in title + location):
        st.session_state.active_query = query
        matches = search_jobs(title, location, experience, query.skills)
        count = len(matches)
        label = "job" if count == 1 else "jobs"
        if title:
            label += f" for “{title}”"
        if location:
            label += f" in {location}"
        if experience:
            label += f" at {experience}"
        if query.skills:
            label += f" requiring {query.skills}"

        if count:
            reply = f"{count} {label} found."
        else:
            reply = f"No {label}."
    else:
        matches = []
        reply = "Try a search like “Jobs in Jersey City.”"

    answer = {"role": "assistant", "text": reply, "jobs": matches}
    messages.append(answer)
    show_message(answer, len(messages) - 1)
