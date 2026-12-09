from typing import TypedDict

from search_engine import normalize
from search_engine import search_jobs as ranked_search


class JobPosting(TypedDict):
    title: str
    company_name: str
    location: str
    description: str


def search_jobs(title: str, location: str, experience_level: str = "", skills: str = "") -> list[JobPosting]:
    """Return all matches in ranked order so the app can show the total."""
    filters = {
        "location": location,
        "experience_level": normalize(experience_level).removesuffix(" level"),
        "skills": skills,
    }
    return ranked_search(title, filters=filters, top_k=None)
