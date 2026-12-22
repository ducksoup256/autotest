# Developer and reviewer responsibilities

- Developers implement only the assigned requirements on a feature branch based on the authorized commit. Preserve accepted interfaces and cumulative regression tests. Use Python 3.10 or newer and the standard library.
- Reviewers independently inspect the committed diff and verify the requirements, tests and public-safe content. Developers must not approve their own changes.
- Keep changes within this repository and the assignment scope. Use fictional data and a repository-local fictional commit identity. Exclude credentials, personal information and private environment details from commits.
- Run the complete cumulative suite with `python -B -m unittest discover -s tests -v` from the repository root. Record actual output and exit status, the base, head and tree IDs, branch, author, clean status, committed diff and SHA-256 hashes of tracked test files.
- Integrate through a reviewed pull request into `main` after acceptance evidence and authorization. Do not push directly to `main`, force push or rewrite accepted history.
