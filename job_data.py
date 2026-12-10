import csv
from pathlib import Path

from recommendation import calculate_profile_similarity
from resume_parser import extract_skills


# read the jobs from the CSV provided by the team
def load_jobs(file_path):
    jobs = []
    with open(file_path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        needed = ["job_id", "title", "description", "company_name", "location"]
        if not reader.fieldnames or any(name not in reader.fieldnames for name in needed):
            raise ValueError("The job CSV is missing some required columns.")

        for row in reader:
            # the CSV's skills_desc field usually says "unspecified"
            # look for known skills in both the description and skills_desc
            description = row.get("description", "") or ""
            extra_skills = row.get("skills_desc", "") or ""
            if extra_skills.lower().strip() == "unspecified":
                extra_skills = ""

            text = description + " " + extra_skills
            skills = extract_skills(text)
            jobs.append({
                "job_id": row["job_id"].strip(),
                "title": (row.get("title") or "").strip(),
                "company": (row.get("company_name") or "").strip(),
                "location": (row.get("location") or "").strip(),
                "experience": (row.get("formatted_experience_level") or "").strip(),
                "description": description,
                "skills": skills
            })
    return jobs


# compare the uploaded resume or typed profile with jobs from the CSV
def find_matching_jobs(profile, jobs, location="", max_results=10):
    location = location.strip().lower()

    # only use jobs in the requested location when a location is entered
    if location:
        jobs = [job for job in jobs if location in job["location"].lower()]

    if not jobs:
        return []

    scores = calculate_profile_similarity(profile, jobs)
    results = []
    user_skills = profile.get("skills", [])

    for job, score in zip(jobs, scores):
        similarity = score["profile_score"]
        matching_skills = score["matching_skills"]

        # skip jobs with very little similarity
        if similarity < 0.10:
            continue

        # if the resume has recognized skills, require at least one to match
        if user_skills and not matching_skills:
            continue

        results.append({
            "job_id": job["job_id"],
            "title": job["title"],
            "company": job["company"],
            "location": job["location"],
            "experience": job["experience"],
            "description": job["description"],
            "matching_skills": matching_skills,
            "profile_score": similarity
        })

    results.sort(key=lambda job: job["profile_score"], reverse=True)
    unique = {}
    for job in results:
        key = tuple(" ".join(job[field].casefold().split())
                    for field in ("title", "company", "location", "description"))
        unique.setdefault(key, job)
    return list(unique.values())[:max_results]


# Member 3: use the SAME in-memory jobs as the team's ranked search engine.
# Do not load the older 300-job resume CSV or change the team's search logic.
def load_active_resume_jobs():
    from search_engine import get_engine

    jobs = []
    for row in get_engine().jobs:
        description = row.get("description", "") or ""
        skills_text = row.get("skills", "") or ""
        jobs.append({
            "job_id": row["job_id"],
            "title": row["title"],
            "company": row["company_name"],
            "location": row["location"],
            "experience": row.get("experience_level", ""),
            "description": description,
            "skills": extract_skills(description + " " + skills_text),
        })
    return jobs
