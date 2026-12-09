# JOSS submission steps

This document assumes the repository is at `D:\telah3\tarecn-sm75` and that you
have a GitHub account. Replace `YOUR_GITHUB_USERNAME` below.

## 0. Local status

- Branch: `main`
- Commits: 3 (feature, docs/tests/CI, paper)
- Tag: `v0.1.0`
- Tests: `22 passed` (`python -m pytest`)
- Demo: `python demo/quickstart.py` prints 34 validated shots

## 1. Create the remote repository

Web UI: <https://github.com/new> → name `tarecn-sm75`, **Public**, do not
initialize with a README/LICENSE (the local repository already has them).

Or with GitHub CLI:

```bash
gh auth login
gh repo create tarecn-sm75 --public --source=. --remote=origin --push
```

## 2. Push

```bash
cd D:\telah3\tarecn-sm75
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/tarecn-sm75.git
git push -u origin main
git push origin v0.1.0
```

## 3. Enable CI and releases

1. GitHub → Actions → confirm the `CI` workflow runs and passes.
2. Releases → “Draft a new release” → choose tag `v0.1.0` → publish.
3. Connect the repository to Zenodo (Settings → Integrations → Zenodo), then
   create a new release so Zenodo mints a DOI. Add the DOI badge to `README.md`.

## 4. Fill identity metadata

Edit these before submitting:

- `paper/paper.md`: author name, ORCID, affiliation, and the AI usage disclosure
  tool/version list.
- `CITATION.cff`: author name, ORCID, repository URL.
- `README.md`: replace `YOUR_GITHUB_USERNAME` in the clone URL.

## 5. Submit to JOSS

1. Go to <https://joss.theoj.org/> → “Submit”.
2. Provide the repository URL, the tag/DOI (`v0.1.0` / Zenodo DOI), and the paper
   path `paper/paper.md`.
3. Confirm the submission meets the pre-review gates, especially the **six-month
   public history** rule described in `docs/JOSS_CHECKLIST.md`.
4. Respond to the public review issue. Keep changes in the same repository and
   push new commits/releases as needed.

## 6. If JOSS is not yet possible

Because the six-month public-history gate cannot be waived, consider:

- **ChinaXiv / arXiv** preprint now (locks priority, no peer review).
- **ACM TACO** or **Journal of Systems Architecture** for a full systems paper
  (see the project’s general submission guide).
- Keep developing the repository publicly in parallel; submit to JOSS after the
  gate is satisfied.
