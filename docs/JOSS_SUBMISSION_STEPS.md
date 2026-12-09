# JOSS submission steps

The repository is public at **https://github.com/leoring123/tarecn-sm75** and
has been pushed with tags up to `v0.1.6` (includes `media/` with two
EP01 generated preview videos via Git LFS).

## 0. Status

- Branch: `main`
- Tag: `v0.1.6`
- Tests: `22 passed` (`python -m pytest`)
- Demo: `python demo/quickstart.py` prints 34 validated shots

## 1. Enable CI and releases

1. GitHub → Actions → confirm the `CI` workflow runs and passes.
2. Releases → “Draft a new release” → choose tag `v0.1.6` → publish.
3. Connect the repository to Zenodo (Settings → Integrations → Zenodo), then
   create a release so Zenodo mints a DOI. Add the DOI badge to `README.md`.

## 2. Push updates

The local repository uses an SSH remote over port 443:

```bash
cd D:\telah3\tarecn-sm75
git push origin main
git push origin --tags
```

## 3. Remaining identity metadata

- `paper/paper.md`: author names and affiliations are filled; **ORCID is still
  missing for both authors**. Register free ORCIDs and add them before JOSS
  submission.
- `CITATION.cff`: repository URL and authors are filled; add ORCIDs when available.
- AI usage disclosure: filled with TARE CN 0.0.27.
- `media/` directory with two EP01 preview videos (9-shot v10 + 3-shot v11
  pilot) rendered on the reference sm_75 GPU, tracked via Git LFS.

## 4. Submit to JOSS

1. Go to <https://joss.theoj.org/> → “Submit”.
2. Provide the repository URL, the tag/DOI (`v0.1.6` / Zenodo DOI), and the paper
   path `paper/paper.md`.
3. Confirm the pre-review gates, especially the **six-month public history**
   rule in `docs/JOSS_CHECKLIST.md`.
4. Respond to the public review issue; push fixes to the same repository.
