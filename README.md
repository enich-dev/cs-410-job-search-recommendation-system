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

<!-- Add how to run and use resume matching here. -->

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
