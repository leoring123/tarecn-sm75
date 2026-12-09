# JOSS submission checklist

> **Important gate.** JOSS requires a **public repository with more than six
> months of active development history** (see “Pre-review screening criteria”).
> A repository created on 2026-12-09 cannot enter review before roughly
> **2027-06-09**. Plan to make the repository public now, keep development and
> releases visible, and submit after that window. Submitting earlier risks a
> desk rejection that can only be addressed by resubmission later.

## Local preparation status (2026-12-09)

- [x] Package installs (`pip install -e ".[dev]"`) and tests pass (`22 passed`)
- [x] `python demo/quickstart.py` validates 34 shots without GPU or weights
- [x] Commits on `main`, tag `v0.1.1`; author metadata and AI disclosure filled
- [ ] Push to GitHub (requires the author's credentials)
- [ ] Zenodo DOI
- [ ] ORCID for both authors (currently none; JOSS requires one per author at submission)

## Hard requirements

- [x] OSI-approved license (`LICENSE`, MIT for our code)
- [x] Public, browsable repository with issues and pull requests enabled
- [x] `paper.md` + `paper.bib` + figures inside the same repository
- [x] Documentation: README, install, usage, architecture
- [x] Automated tests (`pytest`) and GitHub Actions CI
- [x] Contribution and support guidance (`CONTRIBUTING.md`, issue templates)
- [ ] Public development history ≥ 6 months (see gate above)
- [ ] Tagged release with a DOI (Zenodo–GitHub integration)
- [ ] ORCID for every author
- [x] Author/affiliation metadata filled in `paper/paper.md`

## Evidence of research use (required)

JOSS expects demonstrated research impact, at minimum by the developers:

- [x] The stack was used to render 11 production shots (39.12 s) for a short
      drama; logs are in `docs/logs/` and timings in `docs/REPRODUCIBILITY.md`.
- [x] A full systems manuscript accompanies the software (paper draft outside
      this repository). Add its preprint/DOI to `paper.md` once available.
- [ ] Add a “Used by” section to the README when external groups adopt it.

## Scope check

- [x] The paper is about the software, not about new model results.
- [x] Not a thin wrapper or single-function utility: it includes a production
      planner, retry-aware queue, engine porting patch, CI and tests.
- [x] Builds on an existing ecosystem (`tela`, CUTLASS) rather than reinventing it.

## Paper checks (750–1750 words)

- [x] Summary (non-specialist)
- [x] Statement of need
- [x] State of the field + build-vs-contribute justification
- [x] Software design and trade-offs
- [x] Research impact statement
- [x] AI usage disclosure
- [x] Acknowledgements
- [x] References in `paper.bib` with citation keys

## Before submitting

1. Replace `YOUR NAME`, ORCID and affiliation in `paper/paper.md`.
2. Fill the AI disclosure with the exact tools/models and versions used.
3. Create the GitHub repository and push this tree.
4. Enable Actions; confirm the CI badge is green.
5. Create `v0.1.0` release; archive it with Zenodo and put the DOI in the paper.
6. Tag and push; make sure the paper branch contains the code.
7. Submit at <https://joss.theoj.org/> with the repository URL and version.
8. Respond to the public review issue; keep changes in the same repository.

## Suggested repository settings

- Issues: enabled; Discussions: optional.
- Branch protection on `main`: require CI.
- `CITATION.cff` and `LICENSE` visible in the root.
- Release notes summarizing the sm_75 patch and the measured results.
