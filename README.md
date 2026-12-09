# Job Search and Recommendation System

A team project for searching job postings and recommending jobs based on a resume.

## Run locally

```sh
python3 -m pip install -r requirements.txt
python3 -m streamlit run app.py
```

Open the home page at [localhost:8501](http://localhost:8501).

## Components

### Dataset and preprocessing

The app uses [`post_edit_trimmed.csv`](post_edit_trimmed.csv), which contains 996 postings with experience labels.

<!-- Add the dataset source and preprocessing steps here. -->

### Search and ranking

The search engine (`search_engine.py`) uses TF-IDF (Term Frequency-Inverse Document Frequency) and cosine similarity to retrieve and rank job postings based on user queries.

#### Implementation

- Loads job postings from the CSV dataset.
- Combines job titles, skills, and descriptions into searchable text.
- Uses unigram tokenization while preserving technical terms such as C++, C#, and .NET.
- Constructs TF-IDF vectors for job postings and search queries.
- Calculates cosine similarity to determine relevance.
- Supports location and experience-level filtering.
- Returns the top-k results in descending order of relevance.
- Caches the search index to avoid rebuilding it for every query.

#### Dependencies

The search engine uses scikit-learn, included in `requirements.txt`.

#### Example usage

```python
from search_engine import search_jobs

results = search_jobs(
    query_text="java developer",
    filters={"location": "Jersey City", "experience_level": "entry level"},
    top_k=5
)

for job in results:
    print(job["title"], job["search_score"])
```

The `search_jobs()` function accepts three parameters:

- `query_text`: Keywords describing the desired job.
- `filters`: Optional location and experience-level filters.
- `top_k`: Maximum number of results to return (default: 10). Use `None` for all matches.

Each returned job contains its posting information and a `search_score` between 0 and 1. Higher scores indicate greater textual similarity to the query.

#### Manual checks

Import `search_jobs()` into a Python terminal and try a few cases.

- Keyword searches
- Location filtering
- Experience-level filtering
- Location-only searches
- Empty queries
- Unmatched queries
- Top-k boundaries
- Cosine similarity score boundaries
- Consistency of ranked results
- Technical keyword preservation

#### Limitations

Some postings are missing skills. Job descriptions are also included in the searchable text. The experience filter uses the dataset's labels, which can differ from the requirements in the job description.

Search scores represent textual relevance, not the probability of being hired.

### Resume matching and recommendations

Member 3 added **PDF/TXT resume parsing and content-based recommendations**.

1. Open the chatbot from the home page.
2. Drag a PDF/TXT file into **Attach a resume (PDF or TXT)** (or browse for it).
3. Click **Find jobs matching this resume** to extract technical skills and see up to
   ten jobs ranked by TF-IDF/cosine similarity to the resume.
4. Remove the attachment in the uploader to clear it. Ordinary typed chatbot searches
   always use the original ranked search, experience filter and job cards.

Resume matching uses the same active job postings loaded by `search_engine.get_engine()`
(currently 996 rows in `post_edit_trimmed.csv`), **not** the older 300-job ZIP.
The score is textual similarity, not a probability of being hired. Resumes with no
recognized technical skills return no recommendations rather than weak matches.
See fictional uploads in `sample_resumes/`, and run integration checks with
`python -m unittest discover -s tests -v`.

### Main UI

[`app.py`](app.py) handles the home page and navigation. Enter a search like `Java developer in Jersey City` to see the total and the first five ranked jobs below the search bar. Each home search starts fresh.

<!-- Add the main UI setup and usage here. -->

### Chatbot

Choose **Open chatbot** on the home page and try one of these prompts. Follow-ups like `Only in Jersey City` keep the previous job title and experience level.

- `Find Java developer jobs`
- `Only in Jersey City` (after the previous search)
- `Jobs in Jersey City`
- `Java developer in Jersey City`
- `Show me Oracle consultant jobs in Jersey City`
- `Find entry-level jobs in Jersey City`
- `Find Java developer jobs in Jersey City at entry level`
- `Find Java developer jobs in Jersey City that require Java or Python`

The chatbot sends title, location, and experience to the search engine. The last prompt also displays the requested skills alongside the results.

[`chatbot.py`](chatbot.py) runs the chat screen, and [`query_parser.py`](query_parser.py) handles search phrasing.
