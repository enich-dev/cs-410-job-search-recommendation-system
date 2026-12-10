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

More up-to-date data can be uploaded by uploading `postings.csv` and running `postings_trimmer.py` for preprocessing. Current database source is from old linkedin job postings, found in https://www.kaggle.com/datasets/arshkon/linkedin-job-postings/data.

The seven required fields for functionality are job_id, company_name, title, description, location, formatted_experience_level, and skills_desc.

### Search and ranking

The search engine (`search_engine.py`) uses TF-IDF (Term Frequency-Inverse Document Frequency) and cosine similarity to retrieve and rank job postings based on user queries.

#### Features

- Loads job postings from the CSV dataset.
- Combines job titles, skills, and descriptions into searchable text.
- Constructs TF-IDF vectors for job postings and search queries.
- Calculates cosine similarity to rank results by relevance.
- Supports location, experience-level, and skills filtering.
- Supports AND and OR Boolean expressions for skills filtering.
- Matches requested skills directly against the dataset's skills field.
- Preserves technical keywords such as C++, C#, .NET, and Node.js.
- Supports case-insensitive matching and keyword normalization.
- Supports singular and plural keyword variations.
- Removes duplicate job postings.
- Handles empty queries and searches with no matching results.
- Caches the search index to improve performance.
- Returns the top-k results in descending order of relevance.
- Supports returning all matching job postings by setting `top_k=None`.

#### Dependencies

Install scikit-learn:

```sh
python -m pip install "scikit-learn>=1.5,<2"
```

#### Example usage

```python
from search_engine import search_jobs

results = search_jobs(
    query_text="developer",
    filters={
        "location": "Atlanta",
        "skills": "Java or Python"
    },
    top_k=5
)

for job in results:
    print(job["title"], job["skills"], job["search_score"])
```

#### Function parameters

- `query_text`: Keywords describing the desired job.
- `filters`: Optional dictionary containing location, experience level, and skills.
- `top_k`: Maximum number of results to return (default: 10). Use `None` to return all matching results.

#### Skills filtering

The search engine supports Boolean expressions to enforce skill requirements.

| Expression | Matching requirement |
| --- | --- |
| Java | Must contain Java |
| Java or Python | Must contain at least one skill |
| Java and Python | Must contain both skills |
| Java and Python and SQL | Must contain all three skills |
| Java and Python or SQL | Must contain both Java and Python, or SQL |

AND takes precedence over OR. Skills are matched directly against the dataset's skills field. For example, JavaScript does not qualify as a match for Java.

#### Search results

The function returns a list of dictionaries containing:

- `job_id`
- `title`
- `company`
- `company_name`
- `location`
- `experience_level`
- `skills`
- `description`
- `search_text`
- `search_score`

Search scores range from 0 to 1, with higher scores indicating greater textual relevance. An empty list is returned when no matching postings are found.

#### Testing

The search engine can be tested independently of the chatbot by importing `search_jobs()` into a Python terminal.

Test cases include:

- Keyword retrieval and relevance ranking
- Location and experience-level filtering
- AND and OR skills filtering
- Combined search filters
- Location-only and skills-only searches
- Technical keyword preservation
- Case-insensitive matching
- Singular and plural keyword matching
- Duplicate posting removal
- Empty and unmatched queries
- Top-k boundaries
- Cosine similarity score boundaries
- Consistency of ranked results

#### Limitations

- Search accuracy depends on the quality of the dataset.
- Missing or poorly formatted skills may result in missed matches.
- Typo correction and semantic synonym matching are not supported.
- Parenthesized Boolean expressions and NOT operators are not supported.
- Search scores represent textual relevance, not the probability of being hired.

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

[`app.py`](app.py) handles the home page and navigation. Enter a search like `Java developer in Jersey City` to see the total and the first five ranked jobs below the search bar. The search bar supports the same filters as chat. Each home search starts fresh.

#### Search results display

- Displays the top five ranked job postings by default.
- Provides a "Show all results" option when more than five jobs match a query.
- Displays the number of visible results and total matching jobs.
- Allows users to collapse the results back to the top five.
- Preserves relevance ranking and all applied search filters.

### Chatbot

Choose **Open chatbot** on the home page and try one of these prompts. Follow-ups like `Only in Jersey City` keep the previous job title, experience level, and skills.

- `Find Java developer jobs`
- `Only in Jersey City` (after the previous search)
- `Jobs in Jersey City`
- `Java developer in Jersey City`
- `Show me Oracle consultant jobs in Jersey City`
- `Find entry-level jobs in Jersey City`
- `Find Java developer jobs in Jersey City at entry level`
- `Developer in Atlanta that requires Java or Python`
- `Find jobs that require Java and Python`

The job title is used to rank results. Location, experience, and skills filter the results. Use `or` to match any listed skill or `and` to require all of them.

[`chatbot.py`](chatbot.py) runs the chat screen, and [`query_parser.py`](query_parser.py) handles search phrasing.

The chatbot pulls details like job title and location from each message, sends them to the same search engine the home page uses, and displays the matching listings.
