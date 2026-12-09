import csv
import re
from functools import cache
from io import TextIOWrapper
from pathlib import Path
from zipfile import ZipFile

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).resolve().parent

# Converts text to lowercase and removes punctuation for consistent comparisons
def normalize(text):
    return ' '.join(re.findall(r'\w+', text.casefold()))

# Standardizes experience levels into consistent categories
def experience(text):
    value = normalize(text)
    return {'entry': 'entry level', 'junior': 'entry level',
            'junior level': 'entry level', 'associate level': 'associate',
            'mid senior': 'mid senior level', 'senior level': 'senior',
            'mid level': 'mid', 'unknown': 'unknown', 'unspecified': 'unknown',
            '': 'unknown'}.get(value, value)

# Checks whether a job posting matches the requested location
def location_matches(posting, requested):
    place = normalize(posting).removeprefix('greater ')
    target = normalize(requested)
    return (place == target or place.startswith(target + ' ')
            or any(normalize(p) == target for p in posting.split(',')[1:]))

# Splits text into individual terms while preserving technical keywords
def tokenize(text):
    # Keep technical terms such as C++, C#, .NET and Node.js intact.
    words = re.findall(r'(?u)(?:\.[a-z0-9]+|\b\w+(?:\+\+|#|(?:\.\w+)+)?)', text.casefold())
    aliases = {'engineering': 'engineer', 'engineers': 'engineer',
               'developers': 'developer', 'analysts': 'analyst', 'jobs': 'job'}
    return [aliases.get(w, w) for w in words]

# Checks whether a job contains any of the requested skills.
def skills_match(posting_skills, requested_skills):
    # AND takes precedence over OR; commas and semicolons also mean OR.
    available = ' ' + ' '.join(tokenize(posting_skills or '')) + ' '
    groups = re.split(r'\s+or\s+|[,;]', requested_skills.casefold())
    return any(all(tokens and (' ' + ' '.join(tokens) + ' ') in available
                   for tokens in map(tokenize, re.split(r'\s+and\s+', group)))
               for group in groups)

# Reads job postings from a CSV or ZIP file into a list of dictionaries
def read_rows(path):
    if path.suffix == '.zip':
        with ZipFile(path) as archive:
            name = next(n for n in archive.namelist() if n.endswith('.csv'))
            with archive.open(name) as raw, TextIOWrapper(raw, encoding='utf-8-sig') as stream:
                return list(csv.DictReader(stream))
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))

# Handles job retrieval and ranking using TF-IDF and cosine similarity
class SearchEngine:
    # Loads job postings, standardizes fields, and constructs the TF-IDF index
    def __init__(self, dataset_path):
        self.jobs = []
        seen = set()
        for row in read_rows(Path(dataset_path)):
            job_id = row['job_id']
            if job_id in seen:
                raise ValueError(f'Duplicate job ID: {job_id}')
            seen.add(job_id)
            company = row.get('company_name', row.get('company', ''))
            level = experience(row.get('experience_level', row.get('formatted_experience_level', '')))
            skills = row.get('skills', row.get('skills_desc', '')) or ''
            if normalize(skills) == 'unspecified':
                skills = ''
            search_text = row.get('search_text') or ' '.join((row['title'], skills, row['description']))
            self.jobs.append({**row, 'job_id': job_id, 'company': company,
                              'company_name': company, 'experience_level': level,
                              'skills': skills, 'search_text': search_text})
        self.vectorizer = TfidfVectorizer(tokenizer=tokenize, token_pattern=None,
                                          stop_words=None, ngram_range=(1, 1))
        self.matrix = self.vectorizer.fit_transform([j['search_text'] for j in self.jobs]) if self.jobs else None

    # Calculates cosine similarity, applies filters, and returns the top-ranked jobs
    def search_jobs(self, query_text, filters=None, top_k=10):
        if (top_k is not None and top_k <= 0) or not self.jobs:
            return []
        filters = filters or {}
        location = (filters.get('location') or '').strip()
        level = (filters.get('experience_level') or '').strip()
        skills = (filters.get('skills') or '').strip()
        query = (query_text or '').strip()
        if not query and not (location or level or skills):
            return []
        scores = cosine_similarity(self.vectorizer.transform([query]), self.matrix)[0] if query else [0.0] * len(self.jobs)
        results = []
        for job, score in zip(self.jobs, scores):
            if location and not location_matches(job['location'], location):
                continue
            if level and job['experience_level'] != experience(level):
                continue
            if skills and not skills_match(job['skills'], skills):
                continue
            if query and score <= 0:
                continue
            results.append({**job, 'search_score': float(max(0, min(1, score)))})
        results.sort(key=lambda job: (-job['search_score'], job['job_id']))
        # Remove duplicate postings even when they have different IDs.
        unique = {}
        for job in results:
            key = tuple(' '.join(job[field].casefold().split())
                        for field in ('title', 'company', 'location', 'description'))
            unique.setdefault(key, job)
        return list(unique.values())[:top_k]

@cache
# Locates the dataset and caches the search engine to avoid rebuilding the index
def get_engine():
    for name in ('data/cleaned_jobs.csv', 'post_edit_trimmed.csv', 'post_edit_trimmed.csv.zip'):
        path = ROOT / name
        if path.exists():
            return SearchEngine(path)
    raise FileNotFoundError('No supported job dataset found beside the search engine.')

# Provides a public interface for searching and ranking job postings
def search_jobs(query_text, filters=None, top_k=10):
    return get_engine().search_jobs(query_text, filters, top_k)