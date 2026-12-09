# Job Search and Recommendation System

A team project for searching job postings and recommending jobs based on a resume.

## Run locally

### 1. Create a virtual environment

**macOS / Linux:**

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

**Windows (PowerShell):**

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Run the application

```bash
python -m streamlit run app.py
```

Open the home page at [localhost:8501](http://localhost:8501/).

The application uses Streamlit, scikit-learn, and pypdf. All required libraries are listed in `requirements.txt`.

## Components

### Dataset and preprocessing

The app uses [`post_edit_trimmed.csv`](post_edit_trimmed.csv), which contains 996 postings with experience labels.

More up-to-date data can be uploaded by uploading `postings.py` and running `postings_trimmer.py` for preprocessing. Current database source is from old linkedin job postings, found in https://www.kaggle.com/datasets/arshkon/linkedin-job-postings/data. 

The seven required fields for functionality are job_id, company_name, title, description, location, formatted_experience_level, and skills_desc.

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

The application supports PDF and TXT resume uploads and provides content-based job recommendations using the existing dataset of 996 job postings.

How to use

Start the application and select Open chatbot from the homepage.

Drag and drop a PDF or TXT resume into the Attach a resume (PDF or TXT) uploader, or click Browse files.

Click Find jobs matching this resume.

The application extracts technical skills and displays ranked job recommendations.

Example resumes are available in the sample_resumes/ folder for testing.

Implementation

Resume parsing (resume_parser.py): Extracts text from PDF and TXT resumes using Python and pypdf.

Skill extraction: Uses regular expressions (regex) to identify predefined technical skills, such as Python, SQL, and JavaScript.

Content-based recommendations (recommendation.py): Uses TF-IDF vectorization and cosine similarity from scikit-learn to compare resume content against job descriptions.

Dataset integration (job_data.py): Uses the same 996-job dataset as the regular job search engine.

Chatbot integration (resume_chat.py, chatbot.py): Processes uploaded resumes and displays matching jobs.

The resume recommendation feature operates separately from the regular search engine. Normal chatbot searches continue using the existing query parsing, ranking, and filtering functionality.

Recommendation scores represent textual similarity between the resume and job postings, not the probability of being hired.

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
