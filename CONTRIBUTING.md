# Contributing to Dirtgen

Contributions are welcome! Help improve Dirtgen by fixing bugs, adding corruption rules, improving tests, or updating documentation.

## Getting Started

1. Fork and clone the repository.
2. Install the project locally:

   ```bash
   pip install -e .
   ```

3. Create a new branch:

   ```bash
   git switch -c feature/your-change
   ```

## Guidelines

- Keep code simple, readable, and focused.
- Maintain zero third-party runtime dependencies.
- Preserve deterministic behavior when using seeds.
- Add tests for new features and bug fixes.
- Update documentation when necessary.
- Use synthetic data in examples and tests. Never commit credentials, real datasets, or mutation reports; review staged files before committing (`git diff --cached --stat`).

## Running Tests

```bash
python -m unittest discover -s tests -v
```

Ensure all tests pass before submitting a pull request.
The CI workflow also checks the installed wheel and CLI on Linux and Windows
across the supported Python versions.

## Submitting a Pull Request

- Describe your changes clearly.
- Explain why the changes are needed.
- Include relevant tests.
- Keep pull requests focused.

## Reporting Bugs

Open an issue with steps to reproduce the problem, expected behavior, actual behavior, and the seed used, if applicable.

## License

By contributing, you agree that your contributions will be licensed under the [MIT License](LICENSE.md).

*Thanks for making Dirtgen better!*
