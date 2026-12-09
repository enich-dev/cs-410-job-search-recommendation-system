import streamlit as st


RESULT_LIMIT = 5


def show_job_cards(jobs):
    for job in jobs:
        with st.container(border=True):
            st.markdown(f"**{job['title']}**")
            st.caption(f"{job['company_name']} · {job['location']}")
            with st.expander("Job description"):
                st.write(job["description"])
