# API Documentation — Habit Builder

## 1. Overview

Habit Builder uses Flask routes to handle browser requests.

The application currently uses server-rendered HTML templates and form submissions. It does not expose a separate JSON REST API.

Most operations return HTML pages or redirect users to another page.

## 2. Authentication

Protected routes require an authenticated user session.

The application uses:
- Username and password authentication.
- Google OAuth authentication.
- Flask sessions to maintain login state.
- CSRF protection for form submissions.

## 3. Endpoint Reference

### 3.1 User Registration

**Endpoint:** `/register`

**Methods:** GET, POST

**Authentication:** Not required.

**GET:** Displays the registration page.

**POST:** Accepts:
- `username`
- `password`
- `csrf_token`

The username must contain at least 3 characters, and the password must contain at least 8 characters.

A successful registration creates a user account and redirects to the login page.

### 3.2 User Login

**Endpoint:** `/login`

**Methods:** GET, POST

**Authentication:** Not required.

**GET:** Displays the login page.

**POST:** Accepts:
- `username`
- `password`
- `csrf_token`

Valid credentials create an authenticated session and redirect the user to the dashboard.

Invalid credentials display an error message.

### 3.3 User Logout

**Endpoint:** `/logout`

**Method:** POST

**Authentication:** Not required. The route clears the current browser session if one exists.

**CSRF protection:** Required.

Clears the current session and redirects the user to the login page.

GET requests are not supported.

### 3.4 Google Login

**Endpoint:** `/google/login`

**Method:** GET

**Authentication:** Not required.

Starts the Google OAuth authentication process.

The application generates an OAuth state value and redirects the browser to Google's authorization page.

### 3.5 Google OAuth Callback

**Endpoint:** `/google/callback`

**Method:** GET

**Authentication:** Not required before OAuth completion.

Handles the response from Google after authorization.

The application validates the OAuth state, exchanges the authorization code for an access token, and retrieves the user's Google profile information.

The application checks that the email address is verified before creating or authenticating the user.

Successful authentication redirects the user to the dashboard. Failed authentication redirects the user to the login page.

### 3.6 Dashboard

**Endpoint:** `/`

**Method:** GET

**Authentication:** Required.

Displays the authenticated user's habits and daily progress statistics.

The dashboard includes:
- Total habits.
- Completed habits.
- Remaining habits.
- Completion percentage.

### 3.7 Add Habit

**Endpoint:** `/add`

**Method:** POST

**Authentication:** Required.

**CSRF protection:** Required.

Accepts:
- `name`
- `csrf_token`

Creates a new habit associated with the authenticated user's ID.

Empty or whitespace-only habit names are not added.

After processing, the user is redirected to the dashboard.

### 3.8 Complete Habit

**Endpoint:** `/complete/<habit_id>`

**Method:** POST

**Authentication:** Required.

**CSRF protection:** Required.

Uses the habit ID from the URL.

The application validates the ID and checks that the habit belongs to the authenticated user.

The current date is added to or removed from the habit's completion dates, allowing the user to toggle its completion status.

The user is redirected to the dashboard.

### 3.9 Delete Habit

**Endpoint:** `/delete/<habit_id>`

**Method:** POST

**Authentication:** Required.

**CSRF protection:** Required.

Uses the habit ID from the URL.

The application deletes the habit only when its ID and authenticated user's ID match.

The user is redirected to the dashboard.

### 3.10 Yearly Progress

**Endpoint:** `/progress`

**Method:** GET

**Authentication:** Required.

Displays the user's yearly progress and calendar information.

Optional query parameters:
- `year`: Selects the year.
- `month`: Selects the month.

Example:

`/progress?year=2026&month=12`

The application validates the requested year and month before calculating progress information.

## 4. Data Storage

The application uses MongoDB Atlas.

Database name: `habit_builder`

Collections:
- `users` — stores user account information.
- `habits` — stores habits and completion dates.

Each habit is associated with a user through its `user_id` field.

## 5. Security

The application includes the following security measures:

- Password hashing using Werkzeug.
- Session-based authentication.
- CSRF protection using Flask-WTF.
- Google OAuth state validation.
- Google verified-email checking.
- User ownership checks for habit operations.
- Secure session cookie configuration through environment variables.

## 6. Limitations

This documentation describes the current browser-facing Flask routes.

The application does not currently provide a separate public JSON API with documented JSON request and response schemas.

The complete Google OAuth token exchange flow has not yet been covered by automated integration tests.