# Member 3 integration into current team main

Base: the supplied `cs410-team-main.zip`, with its existing 996-row CSV.

## Unchanged team files (byte-for-byte)
- `app.py`
- `search_engine.py`
- `job_search.py`
- `query_parser.py`
- `job_cards.py`
- `post_edit_trimmed.csv`
- `post_edit_trimmed.csv.zip`

## Small edits to team files
- `chatbot.py`: import Member 3 resume helper, show stored upload/recommendation
  messages, and add a separate PDF/TXT uploader and explicit matching button.
  The existing regular-chat search block remains byte-for-byte unchanged.
- `requirements.txt`: append `pypdf`; other dependency specifications remain.
- `README.md`: replace only the resume-matching section's placeholder.

## New Member 3 files
- `resume_parser.py`: original resume extraction and regex skill detection.
- `recommendation.py`: original TF-IDF and cosine similarity implementation.
- `job_data.py`: original job scoring plus an adapter to convert the *active*
  engine jobs to Member 3's resume-matching fields. Legacy CSV loader is kept
  for compatibility but not called in the app.
- `resume_chat.py`: resume-only handler, updated to use the active engine jobs;
  removes automatic typed-skill interception.
- `sample_resumes/`: fictional files for manual tests.
- `tests/`: new regression/integration tests.
- `.gitignore`: excludes local environments and temporary files.

The teammate's regular job search receives exactly the same query and returns
exactly the same results as before when a user types a message. Resume matching
is invoked only by clicking its button with a PDF/TXT file attached.

Do not overwrite the team's current main branch until the combined application
has been tested in the browser and reviewed through a pull request.
