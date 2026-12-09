from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from resume_parser import extract_skills


def calculate_profile_similarity(profile, jobs):
    # get the user's resume text and skills
    profile_text = profile.get("profile_text", "")
    user_skills = profile.get("skills", [])
    if not profile_text.strip():
        profile_text = " ".join(user_skills)

    if not jobs:
        return []

    # make text for each job using its title, skills, and description
    job_texts = []
    for job in jobs:
        job_skills = job.get("skills", [])
        if isinstance(job_skills, list):
            job_skills = " ".join(job_skills)

        job_text = (str(job.get("title", "")) + " " +
                    str(job_skills) + " " +
                    str(job.get("description", "")))
        job_texts.append(job_text)

    # compare the profile with the jobs using TF-IDF and cosine similarity
    scores = [0.0] * len(jobs)
    if profile_text.strip():
        vectorizer = TfidfVectorizer(stop_words="english")
        try:
            vectors = vectorizer.fit_transform(job_texts + [profile_text])
            scores = cosine_similarity(vectors[-1], vectors[:-1])[0]
        except ValueError as error:
            if "empty vocabulary" not in str(error):
                raise

    # return scores and matching skills for each job
    results = []
    for i, job in enumerate(jobs):
        job_skills = job.get("skills", [])
        if isinstance(job_skills, str):
            job_skills = extract_skills(job_skills)
        if not job_skills:
            job_skills = extract_skills(job.get("description", ""))

        matching_skills = []
        for skill in user_skills:
            if skill.lower() in [item.lower() for item in job_skills]:
                if skill.lower() not in matching_skills:
                    matching_skills.append(skill.lower())

        results.append({
            "job_id": job.get("job_id", job.get("id")),
            "profile_score": float(scores[i]),
            "matching_skills": matching_skills
        })

    return results


def recommend_jobs(profile, search_results, jobs):
    # get the jobs returned by the search engine
    job_lookup = {}
    for job in jobs:
        job_id = job.get("job_id", job.get("id"))
        job_lookup[job_id] = job

    selected_jobs = []
    selected_search = []
    for result in search_results:
        job_id = result.get("job_id", result.get("id"))
        if job_id in job_lookup:
            selected_jobs.append(job_lookup[job_id])
            selected_search.append(result)

    # calculate how well each job matches the user's profile
    profile_results = calculate_profile_similarity(profile, selected_jobs)

    # combine the search score and profile score for each job
    recommendations = []
    for i, result in enumerate(profile_results):
        search_score = float(selected_search[i].get("search_score", 0))
        profile_score = result["profile_score"]
        final_score = 0.7 * search_score + 0.3 * profile_score

        recommendations.append({
            "job_id": result["job_id"],
            "search_score": search_score,
            "profile_score": profile_score,
            "final_score": final_score,
            "matching_skills": result["matching_skills"]
        })

    # show the jobs with the highest scores first
    recommendations.sort(key=lambda job: job["final_score"], reverse=True)
    return recommendations
