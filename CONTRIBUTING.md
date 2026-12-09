# Contributing

Thanks for considering a contribution.

## Reporting issues

Open a GitHub issue with:

- what you expected and what happened,
- the command and the relevant part of the plan JSON,
- GPU model, driver, CUDA and Python versions,
- the tail of the backend log if a render failed.

Please do not attach model weights or generated videos.

## Pull requests

1. Fork and create a topic branch.
2. Keep changes focused; avoid reformatting unrelated code.
3. Add or update tests under `tests/`.
4. Run `pytest` and `python demo/quickstart.py` locally.
5. Describe the change and any hardware-specific verification in the PR.

## Scope

This repository targets sm_75 (Turing) with the `tela` engine. Changes that make
the Python layer portable or the documentation clearer are always welcome.
Engine changes should be proposed as patches against upstream `tela` first when
possible.

## Code style

- Python 3.10+, standard library first.
- Avoid hard-coded absolute paths; use `TARECN_ROOT` and the helpers in
  `src/tarecn/paths.py`.
- Keep user-facing messages in UTF-8 and English in code, Chinese is fine in docs.

## Support

Use GitHub issues for questions and bug reports. Security-sensitive reports
should be sent privately to the maintainers listed in `CITATION.cff`.
