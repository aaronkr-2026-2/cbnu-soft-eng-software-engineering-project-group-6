# Design Critique — Habit Builder

## 1. Current Architecture

Habit Builder uses a monolithic architecture built with Python and Flask. The application handles authentication, habit management, and progress tracking within one Flask application. MongoDB Atlas is used for persistent data storage.

This architecture is suitable for the current project size because it is relatively simple to develop, test, deploy, and maintain.

## 2. Strengths

- **Simple architecture:** The application has a straightforward structure and is easier to understand than a distributed system.
- **Persistent storage:** MongoDB Atlas stores user and habit data.
- **User authentication:** Users can register and log in using password-based authentication or Google OAuth.
- **Data ownership:** Habit operations check user ownership to prevent users from modifying other users' habits.
- **Security measures:** Password hashing, CSRF protection, OAuth state validation, and secure session cookie settings provide important security controls.
- **Automated testing:** Pytest tests cover important application behavior and security checks.

## 3. Weaknesses and Limitations

- **Monolithic structure:** Most application logic is located in `app.py`, which may become difficult to maintain as the project grows.
- **Limited test coverage:** The current automated tests do not cover every route and the complete Google OAuth token exchange process.
- **Database dependency:** The application depends on MongoDB Atlas availability and a valid database connection.
- **Limited scalability:** A single Flask application may become harder to scale independently if different features require significantly different resources.
- **Documentation gaps:** API documentation and architecture decision records need further development.

## 4. Possible Improvements

- Separate authentication, habit management, and progress logic into dedicated Python modules.
- Expand automated tests to cover more routes and edge cases.
- Add integration tests for MongoDB operations and Google OAuth.
- Introduce CI using GitHub Actions to run tests automatically.
- Add API documentation and Architecture Decision Records.
- Consider caching or background processing if future usage requires them.

## 5. Architectural Decision: Why Not Microservices?

Microservices were not selected because Habit Builder currently has a relatively small scope and a limited number of core features.

A microservices architecture would introduce additional complexity, including service communication, deployment, monitoring, and distributed testing.

A modular monolithic architecture is a more practical choice at this stage. Individual components can be separated into modules without introducing unnecessary distributed-system complexity.

## 6. Conclusion

The current monolithic Flask architecture is appropriate for the Habit Builder MVP and its current feature set. It provides a practical balance between simplicity, functionality, and maintainability.

The main priority for future development should be improving modularity, test coverage, documentation, and automated deployment checks rather than introducing microservices prematurely.