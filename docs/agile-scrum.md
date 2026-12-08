# Agile and Scrum Process — Habit Builder

## 1. Development Approach

Habit Builder was developed using a lightweight Agile approach.

The project was improved incrementally throughout the semester. Instead of building every feature at once, development was divided into smaller tasks and milestones.

Because this was an individual project, a simplified Scrum workflow was used rather than a full Scrum team structure.

## 2. Product Backlog

The main product backlog included the following tasks:

| Priority | Task | Status |
|---|---|---|
| High | Create the initial Habit Builder MVP | Completed |
| High | Build the Flask web application | Completed |
| High | Add user registration and login | Completed |
| High | Integrate MongoDB Atlas | Completed |
| High | Add Google OAuth authentication | Implemented |
| High | Add habit ownership checks | Implemented |
| High | Add yearly progress and calendar features | Implemented |
| High | Add CSRF protection | Implemented |
| High | Create automated tests | Implemented |
| Medium | Improve UI and dark mode | Implemented |
| High | Complete technical documentation | In progress |
| High | Add Continuous Integration | Planned |

## 3. Iterative Development

Development was organized into several major iterations:

### Iteration 1 — Initial MVP

- Developed the original command-line application.
- Implemented adding, viewing, completing, and deleting habits.
- Used JSON for initial data storage.

### Iteration 2 — Web Application

- Converted the MVP into a Flask web application.
- Created HTML templates and CSS styling.
- Deployed the application using Render.

### Iteration 3 — User Accounts and Database

- Added user registration and login.
- Integrated MongoDB Atlas.
- Introduced user-specific habit ownership.
- Added Google OAuth authentication.

### Iteration 4 — Progress and Interface

- Developed yearly progress tracking.
- Added calendar and progress visualization.
- Improved the dashboard and dark mode.

### Iteration 5 — Security and Testing

- Added CSRF protection.
- Improved logout security.
- Reviewed Google OAuth state validation.
- Created automated tests using pytest.
- Achieved 10 passing automated tests.

### Iteration 6 — Final Preparation

- Reviewed the application architecture.
- Prepared design critique and technical documentation.
- Planned CI and final presentation preparation.

## 4. Development Workflow

The following workflow was used:

1. Identify a feature or problem.
2. Break it into smaller development tasks.
3. Track work using GitHub Issues where appropriate.
4. Create a feature branch for isolated development.
5. Implement and test the changes locally.
6. Review the changes before merging.
7. Merge completed work into the main branch.
8. Push changes to GitHub.

## 5. Tools Used

- **Git:** Version control.
- **GitHub:** Repository hosting and project task tracking.
- **GitHub Issues:** Recording and organizing development tasks.
- **Feature branches:** Isolating individual features.
- **Pull requests:** Reviewing and integrating changes.
- **VS Code:** Development environment.
- **pytest:** Automated testing.
- **Render:** Application deployment.

## 6. Review and Improvement

After implementing features, the application was tested locally. Errors and unexpected behavior were corrected before changes were integrated into the main branch.

The security review and automated testing milestone helped identify areas requiring improvement, including CSRF protection, logout behavior, and test coverage.

## 7. Limitations of the Process

The project was developed individually, so it did not use a full Scrum team structure.

Formal daily stand-ups, a dedicated Scrum Master, and team sprint planning meetings were not part of the workflow.

The lightweight Agile approach was selected because it was more practical for an individual semester project.

## 8. Conclusion

The lightweight Agile process helped organize Habit Builder development into manageable tasks and iterations.

GitHub, feature branches, incremental implementation, and automated testing supported a more structured development process.

Future improvements could include a more formal sprint backlog, clearer acceptance criteria, and automated CI checks.