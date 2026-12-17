# Online Bookstore – Software Testing Project (CSE 3238)

Helin Harman (220315030) – individual project.
Repository: https://github.com/helinHarman/bookstore_project

The application code is in `bookstore/`, the final test suite in `tests/`.
The authoritative requirements are the ones in the project brief, not the
implementation.

## Running the final tests (Python 3.12)

Run every command from this directory (the one that contains `requirements.txt`):

    python -m pip install -r requirements.txt
    python -m pytest -v
    python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml

Expected result: 52 passed; 100% statement coverage (50/50) and 100% branch
coverage (26/26). `coverage.xml` is written to this directory.

## Reproducing the evidence

| Evidence | Command | Output |
|---|---|---|
| Mutation experiment (M01–M10, starter vs expanded suite) | `python evidence/mutation/run_mutations.py` | `evidence/mutation/mutation_log.md`, `evidence/mutation/mutation_results.csv` |
| Order-dependent test, before the fix | `python -m pytest -q -p no:cacheprovider evidence/flaky_demo/flaky_before.py` | 1 failed, 1 passed |
| Same test after the fix | `python -m pytest -q -p no:cacheprovider evidence/flaky_demo/flaky_after.py` | 2 passed |

Save the final terminal output as evidence:

    python -m pytest -v > evidence/final_test_output.txt

The mutation script applies one mutant at a time, restores the original file
after every run and refuses to start if the baseline is not green.

To repeat the flaky demonstration ten times in PowerShell:

    1..10 | ForEach-Object { python -m pytest -q -p no:cacheprovider evidence/flaky_demo/flaky_before.py }
    1..10 | ForEach-Object { python -m pytest -q -p no:cacheprovider evidence/flaky_demo/flaky_after.py }

The files in `evidence/flaky_demo/` do not start with `test_`, so a normal
`python -m pytest` run never collects them and the final suite stays stable.

## Continuous integration

`.github/workflows/tests.yml` runs the suite with branch coverage on every
push and pull request (ubuntu-latest, Python 3.12) and uploads `coverage.xml`
as the `coverage` artifact. Links to the recorded runs are listed in
`evidence/ci_runs.md`.
