# Deploying to Streamlit Cloud

Quick steps:

1. Push this repo to GitHub.
2. Go to https://share.streamlit.io and sign in with GitHub.
3. Create a new app and select this repository, branch, and `streamlit_app.py` as the entry point.
4. (Optional) Add any secrets in the app's settings if needed.

Additional notes:
- The app reads `full_grouped.csv` from the repo root. If the file grows large, consider hosting it externally or using Git LFS.
- Test locally with `streamlit run streamlit_app.py` before pushing.
