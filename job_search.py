import csv
import re
from functools import cache
from io import TextIOWrapper
from pathlib import Path
from typing import TypedDict
from zipfile import ZipFile

# TODO: To be overwritten with the full dataset soon.
DATASET = Path(__file__).with_name("post_edit_trimmed.csv.zip")


class JobPosting(TypedDict):
    title: str
    company_name: str
    location: str
    description: str


def search_jobs(title: str, location: str) -> list[JobPosting]:
    """Return all matches in display order. An empty string skips that filter."""
    # TODO: Temporary CSV search until [Wiigis] retrieval code is ready to plug in here.
    return _search_csv(title, location)


@cache
def _load_jobs() -> list[JobPosting]:
    with ZipFile(DATASET) as archive, archive.open("post_edit_trimmed.csv") as member:
        with TextIOWrapper(member, encoding="utf-8-sig", newline="") as table:
            return [
                JobPosting(
                    title=row["title"],
                    company_name=row["company_name"],
                    location=row["location"],
                    description=row["description"],
                )
                for row in csv.DictReader(table)
            ]


def _normalize(text: str) -> str:
    return " ".join(re.findall(r"\w+", text.casefold()))


def _title_words(text: str) -> set[str]:
    words = set()
    for word in _normalize(text).split():
        # Let "software engineering" find "software engineer" in the CSV demo file.
        if word == "engineering":
            word = "engineer"
        if len(word) > 4 and word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]
        words.add(word)
    return words


def _location_matches(posting_location: str, location: str) -> bool:
    place = _normalize(posting_location).removeprefix("greater ")
    if place == location or place.startswith(f"{location} "):
        return True
    return any(_normalize(part) == location for part in posting_location.split(",")[1:])


def _search_csv(title: str, location: str) -> list[JobPosting]:
    keywords = _title_words(title)
    place = _normalize(location)
    return [
        job.copy()
        for job in _load_jobs()
        if keywords <= _title_words(job["title"])
        and (not place or _location_matches(job["location"], place))
    ]
