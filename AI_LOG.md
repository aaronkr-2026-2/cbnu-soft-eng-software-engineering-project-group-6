# AI Collaboration Log

## Week 3 — MVP Deployment and Web Version — October 1, 2026

**Tool(s) used:** ChatGPT, VS Code, Git, GitHub, Render

**What I asked for:**
I asked AI to help convert the existing Habit Builder CLI MVP
into a Flask web application and deploy it online.

**What I kept as-is:**
I kept the original Habit Builder MVP functionality:
- Add Habit
- View Habits
- Complete Habit
- Delete Habit
- JSON-based data storage

The original `main.py` MVP was preserved.

**What I changed or rejected, and why:**
I added a Flask web interface using `app.py`, HTML templates,
CSS styling, and `requirements.txt`.

I did not replace the original MVP because it represents the
initial working version of the project.

**Something the AI got wrong that I had to catch:**
During deployment, Render initially failed because
`requirements.txt` was not included in the deployed commit.

I checked the Git status and repository structure, moved
`requirements.txt` to the project root, committed the required
web files, and pushed them to GitHub.

After the correction, the application was successfully deployed
on Render.

**Milestone result:**
The Habit Builder MVP is now available as a live Flask web
application.
## Week 10–12 — Security Audit and Automated Testing — December 7, 2026

**Tool(s) used:** ChatGPT, VS Code, PowerShell, Python, Flask, pytest, Git

**What I asked for:**

I asked AI to help review the security of the Habit Builder application, improve logout security, inspect Google OAuth implementation, and expand automated tests.

**What I kept as-is:**

I kept the existing Flask application structure, MongoDB integration, password hashing, and Google OAuth implementation.

The existing OAuth state validation and verified-email checks were reviewed and retained.

**What I changed or added, and why:**

- Changed the logout route to accept POST requests only.
- Updated the logout form to include a CSRF token.
- Added tests to verify that GET logout requests are rejected and logout requests without a valid CSRF token are rejected.
- Added a Google OAuth test to verify that an invalid state is rejected.
- Changed `app.run(debug=True)` to `app.run(debug=False)`.
- Added `.pytest_cache/` to `.gitignore`.
- Checked that `.env` and `.pytest_cache` are ignored by Git.
- Ran `git diff --check` and corrected trailing whitespace.

**Something the AI got wrong that I had to catch:**

The first versions of the logout tests treated the `client` fixture as a Flask test client. However, the fixture returned a tuple containing the test client and a fake database collection.

I corrected the tests by unpacking the tuple before making requests.

Windows Application Control also blocked the direct `pytest.exe` command. I used `python -m pytest -v` instead.

**Testing result:**

All 10 automated tests passed.

The tests cover login and registration page loading, authentication requirements, CSRF protection, habit creation, habit ownership checks, logout security, and invalid Google OAuth state.

**Limitations:**

The Google OAuth review was based on code inspection and an invalid-state test. A complete automated test of the Google token exchange and user-information flow has not yet been performed.

The security review is an initial project-level audit, not a professional penetration test.

**Milestone result:**

The application has additional security checks, improved logout protection, and an expanded automated test suite with 10 passing tests.
## Week 13 — Documentation and Continuous Integration — December 7, 2026

**Tool(s) used:** ChatGPT, VS Code, PowerShell, Git, GitHub, GitHub Actions

**What I asked for:**

I asked AI to help review and update the project's documentation, prepare API documentation, document the application architecture and design decisions, and configure automated testing with GitHub Actions.

**What I kept as-is:**

I kept the existing Flask monolithic architecture and the current application functionality.

I preserved the original CLI MVP and maintained the separation between the original JSON-based CLI application and the MongoDB-backed web application.

**What I changed or added, and why:**

- Updated `README.md` to describe the current application, features, technology stack, installation, testing, and deployment.
- Added `docs/architecture.md` to document the application architecture.
- Added `docs/design-critique.md` to discuss the architecture's strengths, limitations, and possible improvements.
- Added `docs/agile-scrum.md` to document the project's development process.
- Added `docs/adr/001-monolithic-flask-architecture.md` to record the architectural decision.
- Added `docs/api-documentation.md` to describe the browser-facing Flask routes and their behavior.
- Updated `PRODUCT_VISION.md` to reflect the application's implemented features.
- Created `.github/workflows/tests.yml` to run automated tests on GitHub Actions when code is pushed to the main branch or a pull request targets main.

**Something the AI got wrong that I had to catch:**

During API documentation review, I noticed that the logout route was incorrectly described as requiring authentication.

I checked the actual Flask route and corrected the documentation to explain that the route clears the current browser session and requires a POST request with CSRF protection.

**Testing result:**

All 10 automated tests passed locally.

The GitHub Actions workflow also completed successfully after the documentation and CI changes were pushed to GitHub.

**Milestone result:**

The project now includes updated documentation, an architecture decision record, API documentation, and an automated CI workflow.

The Product Vision and README now better reflect the implemented application rather than only the original MVP.