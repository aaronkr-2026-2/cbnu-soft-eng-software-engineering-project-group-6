# Habit Builder

Habit Builder is a web-based productivity application that helps users create, manage, and track their daily habits.

The project started as a Python command-line MVP and was gradually developed into a Flask web application using software engineering practices.

**Live application:** https://habit-builder-a1di.onrender.com

## Features

### User Authentication
- Register and log in using a username and password.
- Passwords are stored as hashes.
- Sign in using Google OAuth.
- Maintain authenticated sessions.
- Log out securely.

### Habit Management
- Create new habits.
- View personal habits.
- Mark habits as completed or incomplete.
- Delete habits.
- Associate habits with their owners.

### Progress Tracking
- View daily habit statistics.
- Track yearly progress.
- Browse a monthly calendar.
- View progress statistics and visualizations.

### User Interface
- Dashboard for managing habits.
- Light and dark themes.
- Responsive layout for different screen sizes.

### Security
- Password hashing.
- Session-based authentication.
- CSRF protection using Flask-WTF.
- Google OAuth state validation.
- Verified Google email checking.
- User ownership checks for habit operations.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Flask | Web application framework |
| MongoDB Atlas | Database |
| PyMongo | MongoDB integration |
| HTML | Page structure |
| CSS | User interface styling |
| Werkzeug | Password hashing and security utilities |
| Requests | Google OAuth HTTP requests |
| Flask-WTF | CSRF protection |
| pytest | Automated testing |
| Gunicorn | Production WSGI server |
| Render | Cloud deployment |
| Git and GitHub | Version control and repository hosting |

## Project Structure

```text
habit-builder/
├── app.py
├── main.py
├── database.py
├── habits.json
├── requirements.txt
├── .gitignore
├── AI_LOG.md
├── PRODUCT_VISION.md
├── personas.md
├── README.md
├── tests/
│   └── test_app.py
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   └── progress.html
├── static/
│   └── style.css
└── docs/
    ├── architecture.md
    ├── design-critique.md
    ├── agile-scrum.md
    ├── api-documentation.md
    └── adr/
        └── 001-monolithic-flask-architecture.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/shokhsalijanoff-eng/habit-builder.git
cd habit-builder
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

The application requires these environment variables:

```text
SECRET_KEY=your_secret_key
MONGO_URI=your_mongodb_connection_string
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
SESSION_COOKIE_SECURE=false
```

Use your own credentials. Never commit `.env` or publish secret values.

For local development, `SESSION_COOKIE_SECURE=false` allows the application to work over localhost HTTP. Production deployment should use HTTPS and set this variable to `true`.

Google OAuth requires a correctly configured Google Cloud OAuth client and matching redirect URI.

### 5. Run the application

```bash
python app.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

## Running Automated Tests

The project uses pytest.

Run the test suite with:

```bash
python -m pytest -v
```

The current test suite contains 10 automated tests covering important application behavior, including authentication requirements, CSRF protection, habit creation, ownership checks, logout security, and invalid Google OAuth state.

## Database Structure

The application uses MongoDB Atlas.

**Database:** `habit_builder`

**Collections:**

- `users` — user account information.
- `habits` — habit information, completion dates, and user ownership.

Each habit contains a `user_id` field to associate it with its owner.

The original command-line MVP is preserved in `main.py`. Its initial JSON-based functionality is separate from the MongoDB-backed Flask web application.

## Deployment

The web application is deployed on Render.

Production deployment uses Gunicorn and environment variables configured in the hosting platform.

## Project Documentation

Additional project documents are available in the `docs/` directory:

- [Architecture Diagram](docs/architecture.md)
- [Design Critique](docs/design-critique.md)
- [Agile and Scrum Process](docs/agile-scrum.md)
- [API Documentation](docs/api-documentation.md)
- [Architecture Decision Record](docs/adr/001-monolithic-flask-architecture.md)

Other project documents:

- [Product Vision](PRODUCT_VISION.md)
- [User Personas](personas.md)
- [AI Collaboration Log](AI_LOG.md)

## Architecture

Habit Builder currently follows a monolithic Flask architecture.

The Flask application handles authentication, habit management, and progress tracking. MongoDB Atlas provides persistent storage.

This architecture was selected because it is appropriate for the current project scope and avoids unnecessary microservices complexity.

## Future Improvements

Potential future improvements include:

- Expanding automated test coverage.
- Adding continuous integration with GitHub Actions.
- Improving application modularity.
- Expanding API and integration testing.
- Adding further accessibility and usability improvements.

## License

No open-source license has been specified for this project yet.