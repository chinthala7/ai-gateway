# Development workflow

1. Start from the latest `main`.
2. Create a feature branch (for example, `feature/provider-adapters`).
3. Implement a focused change and add tests.
4. Run `python3 -m unittest discover -s tests -v` locally.
5. Commit with a descriptive message.
6. Push the branch and open a pull request against `main`.
7. Review the change and CI results before merging.

Keep credentials, environment files, local databases and generated archives out of Git. Use mock data by default and avoid adding secrets to test fixtures.

Each pull request should explain the problem, implementation, verification, and any known limitations.
