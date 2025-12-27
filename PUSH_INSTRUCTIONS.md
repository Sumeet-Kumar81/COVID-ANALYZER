# Push repo to GitHub — instructions

Choose one of the two methods below.

Option A — via Git (recommended) — run these commands in repo root:

```bash
# initialize git (if not already)
git init
git add .
git commit -m "Initial commit: Streamlit COVID-19 dashboard"

# create remote repo (replace <user> and <repo> with your choices)
# using GitHub CLI (if installed and authenticated):
# gh repo create <user>/<repo> --public --source=. --remote=origin --push

# or using manual remote creation:
# 1) create repo on github.com (click New → repo)
# 2) then run:
# git remote add origin https://github.com/<user>/<repo>.git
# git branch -M main
# git push -u origin main
```

Option B — use GitHub web UI

1. Create a new repository on GitHub (https://github.com/new).
2. Select "Add a README" if you want, otherwise create empty repo.
3. Follow the web instructions to push an existing repository from the command line (they are shown on the page).

Notes:
- Git and GitHub CLI are required for the scripted steps.
- Repo names cannot contain spaces — e.g., use `COIVD-19` or `COVID-19`.
