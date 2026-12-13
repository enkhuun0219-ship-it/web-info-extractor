
# AGENTS.md

## 1. Project Overview

This project is a Python web information extractor.
Its purpose is to retrieve a web page and extract:
- The page title.
- Valid HTTP and HTTPS hyperlinks.
- The number of unique hyperlinks.

## 2. Development Tools

- Python 3.14+
- uv for project and dependency management
- requests for HTTP requests
- beautifulsoup4 for HTML parsing
- Git and GitHub for version control
- pytest for automated testing (planned)

## 3. Project Structure

- `src/web_info_extractor/`: Main Python package.
- `tests/`: Automated tests.
- `pyproject.toml`: Project metadata and dependencies.
- `README.md`: Project documentation.
- `AGENTS.md`: Instructions for coding agents.

## 4. Coding Standards

- Follow PEP 8 conventions.
- Use clear and descriptive names.
- Keep functions small and focused.
- Add docstrings to public functions and classes.
- Handle HTTP errors and invalid input appropriately.
- Separate HTML parsing from HTTP requests.
- Avoid unnecessary dependencies.

## 5. Coding Agent Instructions

- Read this file before modifying the project.
- Follow the assignment requirements.
- Do not invent test results or claim checks passed without running them.
- Do not remove existing functionality without justification.
- Prefer simple, maintainable Python code.
- Explain significant changes.
- Run relevant tests before reporting completion.
