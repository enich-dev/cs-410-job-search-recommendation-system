from pathlib import Path
from pypdf import PdfReader


def extract_resume_text(file_path):
    # check if the resume file exists
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError("Resume file was not found.")

    # read a text resume
    if path.suffix.lower() == ".txt":
        text = path.read_text(encoding="utf-8")

    # read the text from every page of a PDF resume
    elif path.suffix.lower() == ".pdf":
        reader = PdfReader(str(path))
        pages = []
        for page in reader.pages:
            pages.append(page.extract_text() or "")
        text = "\n".join(pages)

    else:
        raise ValueError("Only PDF and TXT resumes are supported.")

    # make sure we got some text from the resume
    text = text.strip()
    if not text:
        raise ValueError("No text was found in the resume.")

    return text


def extract_skills(text):
    # skills that the program will look for in a resume
    skills = [
        "python", "java", "javascript", "typescript", "sql", "html", "css",
        "react", "angular", "node.js", "flask", "django", "spring boot",
        "git", "github", "docker", "aws", "azure", "linux", "excel",
        "pandas", "numpy", "machine learning", "data analysis",
        "rest api", "c++", "c#", "go", "mongodb", "postgresql"
    ]

    # find skills as whole words, so java doesn't match javascript
    import re
    found_skills = []
    for skill in skills:
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"
        if re.search(pattern, text, re.IGNORECASE):
            found_skills.append(skill)

    return found_skills


def build_profile(text="", preferences=None):
    # use an empty dictionary if no preferences were entered
    if preferences is None:
        preferences = {}

    # find skills in the resume, then add skills typed by the user
    skills = extract_skills(text)
    manual_skills = preferences.get("skills", [])
    if isinstance(manual_skills, str):
        manual_skills = manual_skills.split(",")

    for skill in manual_skills:
        skill = skill.strip().lower()
        if skill and skill not in skills:
            skills.append(skill)

    # save basic preferences for the recommendation system
    role = preferences.get("desired_role", "").strip()
    location = preferences.get("location", "").strip()
    experience = preferences.get("experience_level", "").strip()

    # combine the resume and skills into text that can be compared with jobs
    profile_text = (text + " " + " ".join(skills) + " " + role).strip()

    return {
        "skills": skills,
        "profile_text": profile_text,
        "desired_role": role,
        "location": location,
        "experience_level": experience
    }
