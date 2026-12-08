import streamlit as st

from job_cards import RESULT_LIMIT, show_job_cards
from job_search import search_jobs
from query_parser import SearchQuery, parse_query


PROJECT_NAME = "Job Search and Recommendation System"


def show_search_results(text):
    query = parse_query(text, SearchQuery())
    if not (query.title or query.location or query.experience_level):
        st.write("Enter a job title, location, or experience level.")
        return

    jobs = search_jobs(query.title, query.location, query.experience_level)
    count = len(jobs)
    if count > RESULT_LIMIT:
        st.write(f"Showing {RESULT_LIMIT} of {count} jobs.")
    elif count:
        noun = "job" if count == 1 else "jobs"
        st.write(f"{count} {noun} found.")
    else:
        st.write("No jobs found.")

    if query.skills:
        st.caption(f"Skills requested · {query.skills}. Search uses title, location, and experience.")

    show_job_cards(jobs[:RESULT_LIMIT])


def show_home():
    st.html("""
        <style>
        .st-key-home_search {
            max-width: 36rem;
            margin: clamp(1rem, 10vh, 6rem) auto 4rem;
        }

        .st-key-chat_launcher button {
            position: fixed;
            right: max(1rem, env(safe-area-inset-right, 0px));
            bottom: max(1rem, env(safe-area-inset-bottom, 0px));
            z-index: 100;
            width: max-content;
            min-height: 44px;
            padding-inline: 1rem;
            border-radius: 999px;
            box-shadow: 0 0.25rem 0.75rem #0003;
        }
        </style>
    """)

    with st.container(key="home_search"):
        st.title(PROJECT_NAME, text_alignment="center")
        text = st.text_input(
            "Search jobs",
            placeholder="Search by job title or location",
            icon=":material/search:",
            label_visibility="collapsed",
        )
        if text.strip():
            show_search_results(text)

    with st.container(key="chat_launcher", width="content"):
        if st.button("Open chatbot", type="primary", icon=":material/chat:"):
            st.switch_page(chatbot_page)


home_page = st.Page(show_home, title=PROJECT_NAME, default=True)
chatbot_page = st.Page("chatbot.py", title="Job Search", url_path="chat")
page = st.navigation([home_page, chatbot_page], position="hidden")

if page.url_path == chatbot_page.url_path and st.button("Back to home", icon=":material/arrow_back:"):
    st.switch_page(home_page)

page.run()
