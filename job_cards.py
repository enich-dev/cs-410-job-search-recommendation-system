import streamlit as st
from html import escape

RESULT_LIMIT = 5


def show_job_cards(jobs):
    for job in jobs:
        with st.container(border=True):
            st.markdown(f"**{job['title']}**")
            st.caption(f"{job['company_name']} · {job['location']}")

            skills = job.get("skills") or job.get("skills_desc") or ""

            if skills:
                st.markdown("**Skills**")

                tags = "".join(
                    f'<span style="display:inline-block; '
                    f'background-color:#1c3047; color:#93c5fd; '
                    f'padding:5px 12px; border-radius:20px; '
                    f'margin:3px; font-size:13px;">'
                    f'{escape(skill.strip())}</span>'
                    for skill in skills.split(",")
                    if skill.strip()
                )

                st.markdown(tags, unsafe_allow_html=True)

            with st.expander("Job description"):
                st.write(job["description"])