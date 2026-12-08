# ADR-001: Use a Monolithic Flask Architecture

- **Status:** Accepted
- **Date:** December 7, 2026
- **Project:** Habit Builder

## 1. Context

Habit Builder is a web-based habit tracking application. It includes user authentication, habit management, progress tracking, and database operations.

The project needs an architecture that is easy to develop, test, deploy, and maintain within the scope of an individual semester project.

## 2. Decision

We decided to use a monolithic architecture based on Flask.

The application's main features are handled within one Flask application:

- User registration and login
- Google OAuth authentication
- Habit creation, completion, and deletion
- Yearly progress tracking
- Database interaction through MongoDB

The application is deployed on Render using Gunicorn.

## 3. Alternatives Considered

### Microservices

Each major feature could be developed and deployed as an independent service.

However, this would introduce additional complexity in service communication, deployment, monitoring, and testing.

### Separate Backend Services

Authentication, habit management, and progress tracking could be separated into independent backend services.

This was not considered necessary for the current application size.

## 4. Consequences

### Positive Consequences

- Simpler application structure.
- Easier local development and debugging.
- Simpler deployment.
- Easier automated testing.
- Lower infrastructure complexity.

### Negative Consequences

- The main application may become harder to maintain as it grows.
- Features cannot be scaled independently.
- Poor separation of responsibilities could make future development more difficult.

## 5. Future Considerations

If the application grows significantly, its internal modules can be separated further.

A transition to microservices should only be considered when there is a clear technical need, such as independent scaling or separate deployment requirements.

## 6. Conclusion

The monolithic Flask architecture is the most practical choice for the current scope of Habit Builder. It provides sufficient functionality without introducing unnecessary architectural complexity.