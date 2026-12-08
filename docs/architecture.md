
flowchart TB
    U["User / Web Browser"]

    subgraph FRONTEND["Frontend Layer"]
        T1["index.html"]
        T2["login.html"]
        T3["register.html"]
        T4["progress.html"]
        CSS["static/style.css"]
    end

    subgraph APP["Flask Application — app.py"]
        AUTH["Authentication<br/>Register / Login / Logout"]
        GOOGLE["Google OAuth<br/>Login / Callback"]
        HABIT["Habit Management<br/>Add / Complete / Delete"]
        PROGRESS["Yearly Progress<br/>Calendar / Statistics"]
        CSRF["CSRF Protection"]
    end

    subgraph DATA["Data Layer"]
        DBPY["database.py"]
        MONGO[("MongoDB Atlas<br/>habit_builder")]
        USERS[("users collection")]
        HABITS[("habits collection")]
    end

    GOOGLEID["Google OAuth Service"]
    ENV["Environment Variables<br/>.env locally / Render settings"]
    HOST["Render<br/>Gunicorn"]

    U --> HOST
    HOST --> T1
    HOST --> T2
    HOST --> T3
    HOST --> T4
    T1 --- CSS
    T2 --- CSS
    T3 --- CSS
    T4 --- CSS

    T1 --> APP
    T2 --> APP
    T3 --> APP
    T4 --> APP

    APP --> CSRF
    APP --> AUTH
    APP --> GOOGLE
    APP --> HABIT
    APP --> PROGRESS

    GOOGLE <--> GOOGLEID
    AUTH --> DBPY
    HABIT --> DBPY
    PROGRESS --> DBPY
    DBPY --> MONGO
    MONGO --> USERS
    MONGO --> HABITS
    ENV -.-> APP
    ENV -.-> DBPY
