# Apply Member 3 integration without overwriting team main

The full project ZIP is provided for inspection and local testing. Use the
changes-only ZIP when you want a minimal Git commit based on the team's `main`.

**If Git is currently showing an unfinished merge**, run `git merge --abort`
inside your Git-connected repository first. This discards the unfinished
merge, not the commits already saved on your resume-matching branch.
Your original resume commit and backup branch are still available.

1. Run `git status` and make sure there are no unrelated local edits.
2. Run `git fetch origin`.
3. Create a separate integration branch **from main**:

   ```sh
   git switch -c integrate-resume-matching origin/main
   ```

4. Unzip `CS410_Member3_Integration_Patch.zip` into a separate folder and
   copy its **contents** (not its enclosing folder) into your Git repository.
   This adds Member 3 files and replaces only `chatbot.py`, `requirements.txt`
   and the resume section of `README.md`. It never contains `.git`.
5. Review with `git status --short` and `git diff --stat`.
6. Install dependencies and run:

   ```sh
   python -m pip install -r requirements.txt
   python -m unittest discover -s tests -v
   python -m streamlit run app.py
   ```

7. Check the homepage searches and regular chatbot searches, then upload
   sample PDF/TXT resumes and click **Find jobs matching this resume**.
8. After testing and review:

   ```sh
   git add -A
   git diff --cached --stat
   git commit -m "Integrate resume matching with ranked job search"
   git push -u origin integrate-resume-matching
   ```

9. Open a pull request from `integrate-resume-matching` into `main`.

Do not force-push or directly overwrite `main`. If `origin/main` has changed
since the supplied teammate ZIP, review the newer changes before applying.
