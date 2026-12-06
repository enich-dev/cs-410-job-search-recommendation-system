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

<!-- Add the dataset source and preprocessing steps here. -->

### Search and ranking

<!-- Add how to run and use the retrieval code here. -->

### Resume matching and recommendations

<!-- Add how to run and use resume matching here. -->

### Main UI

[`app.py`](app.py) handles the home page and navigation. The home search bar is a placeholder.

<!-- Add the main UI setup and usage here. -->

### Chatbot

Choose **Open chatbot** on the home page and try one of these prompts.

- `Find software engineering jobs`
- `Only in Denver` (after the previous search)
- `Jobs in Denver`
- `Software engineer in Denver`
- `Show me marketing coordinator jobs in Denver`
- `Look for workplace counselor jobs in Denver`
- `Find entry-level software engineering jobs in Denver`
- `Find software engineer jobs in Denver that require Java or Python`

The last two prompts show how the chat recognizes experience and skills. The CSV search uses title and location.

[`chatbot.py`](chatbot.py) runs the chat screen, and [`query_parser.py`](query_parser.py) handles search phrasing.
