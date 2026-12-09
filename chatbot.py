import streamlit as st

from job_cards import RESULT_LIMIT, show_job_cards
from job_search import search_jobs
from query_parser import SearchQuery, parse_query

# Member 3: resume uploads and content-based matching are separate from search.
from resume_chat import build_resume_reply, show_resume_results


def show_message(message):
    role = message["role"]
    icon = ":material/person:" if role == "user" else ":material/search:"
    with st.chat_message(role, avatar=icon):
        st.write(message["text"])
        # Member 3: show uploaded file names and separate resume results.
        if message.get("filename"):
            st.caption("Attached resume: " + message["filename"])
        if message.get("resume_mode"):
            show_resume_results(message)
        show_job_cards(message.get("jobs", []))


st.title("Job Search")
st.caption("Try a job title or a search like “Jobs in Jersey City.”")

messages = st.session_state.setdefault("messages", [])
for message in messages:
    show_message(message)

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
    show_message(user_message)

    answer = build_resume_reply(resume_file)
    messages.append(answer)
    show_message(answer)

if prompt := st.chat_input("Java developer in Jersey City"):
    user_message = {"role": "user", "text": prompt}
    messages.append(user_message)
    show_message(user_message)

    previous = st.session_state.get("active_query")
    if previous is None:
        previous = SearchQuery(title=st.session_state.get("active_title", ""))
    query = parse_query(prompt, previous)
    title, location = query.title, query.location
    experience = query.experience_level

    if experience or any(char.isalnum() or char == "_" for char in title + location):
        st.session_state.active_query = query
        matches = search_jobs(title, location, experience)
        count = len(matches)
        label = "job" if count == 1 else "jobs"
        if title:
            label += f" for “{title}”"
        if location:
            label += f" in {location}"
        if experience:
            label += f" at {experience}"

        if count > RESULT_LIMIT:
            reply = f"Showing {RESULT_LIMIT} of {count} {label}."
        elif count:
            reply = f"{count} {label}."
        else:
            reply = f"No {label}."
    else:
        matches = []
        reply = "Try a search like “Jobs in Jersey City.”"

    if query.skills:
        reply += f"\n\nSkills requested · {query.skills}. Search uses title, location, and experience."

    answer = {"role": "assistant", "text": reply, "jobs": matches[:RESULT_LIMIT]}
    messages.append(answer)
    show_message(answer)
