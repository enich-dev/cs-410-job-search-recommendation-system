import streamlit as st

from job_search import search_jobs
from query_parser import SearchQuery, parse_query


RESULT_LIMIT = 5


def show_message(message):
    role = message["role"]
    icon = ":material/person:" if role == "user" else ":material/search:"
    with st.chat_message(role, avatar=icon):
        st.write(message["text"])
        for job in message.get("jobs", []):
            with st.container(border=True):
                st.markdown(f"**{job['title']}**")
                st.caption(f"{job['company_name']} · {job['location']}")
                with st.expander("Job description"):
                    st.write(job["description"])


st.title("Job Search")
st.caption("Try a job title or a search like “Jobs in Jersey City.”")

messages = st.session_state.setdefault("messages", [])
for message in messages:
    show_message(message)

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
