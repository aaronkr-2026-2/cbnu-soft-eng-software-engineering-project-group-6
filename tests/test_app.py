
import pytest
import app as app_module
from bson import ObjectId


class FakeCollection:
    def __init__(self):
        self.inserted = []
        self.updated = []
        self.deleted = []
        self.habit = None

    def find(self, query):
        return []

    def insert_one(self, document):
        self.inserted.append(document)

    def find_one(self, query):
        self.last_find_query = query

        if self.habit is None:
            return None

        if self.habit.get("_id") != query.get("_id"):
            return None

        if self.habit.get("user_id") != query.get("user_id"):
            return None

        return self.habit
    def update_one(self, query, update):
        self.updated.append((query, update))

    def delete_one(self, query):
        self.deleted.append(query)


@pytest.fixture
def client(monkeypatch):
    app_module.app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=True,
        SECRET_KEY="test-secret-key"
    )

    fake_habits = FakeCollection()
    fake_users = FakeCollection()

    monkeypatch.setattr(
        app_module, "habits_collection", fake_habits
    )
    monkeypatch.setattr(
        app_module, "users_collection", fake_users
    )

    test_client = app_module.app.test_client()

    return test_client, fake_habits


def get_csrf_token(client):
    response = client.get("/login")
    assert response.status_code == 200

    import re
    match = re.search(
        rb'name="csrf_token" value="([^"]+)"',
        response.data
    )

    assert match is not None
    return match.group(1).decode()


def login_test_user(client):
    with client.session_transaction() as session:
        session["user_id"] = "test-user-123"


def test_login_page_loads(client):
    test_client, _ = client
    response = test_client.get("/login")

    assert response.status_code == 200
    assert b"Welcome Back" in response.data


def test_register_page_loads(client):
    test_client, _ = client
    response = test_client.get("/register")

    assert response.status_code == 200
    assert b"Create Account" in response.data


def test_dashboard_requires_login(client):
    test_client, _ = client
    response = test_client.get("/")

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_register_rejects_missing_csrf_token(client):
    test_client, _ = client

    response = test_client.post(
        "/register",
        data={
            "username": "testuser",
            "password": "testpassword123"
        }
    )

    assert response.status_code == 400


def test_add_habit(client):
    test_client, fake_habits = client
    login_test_user(test_client)
    token = get_csrf_token(test_client)

    response = test_client.post(
        "/add",
        data={"name": "Read a book", "csrf_token": token}
    )

    assert response.status_code == 302
    assert len(fake_habits.inserted) == 1
    assert fake_habits.inserted[0]["name"] == "Read a book"
    assert fake_habits.inserted[0]["user_id"] == "test-user-123"


def test_complete_habit_checks_user_ownership(client):
    test_client, fake_habits = client
    login_test_user(test_client)

    habit_id = str(ObjectId())
    fake_habits.habit = {
        "_id": ObjectId(habit_id),
        "user_id": "another-user",
        "completed_dates": []
    }

    token = get_csrf_token(test_client)

    response = test_client.post(
        f"/complete/{habit_id}",
        data={"csrf_token": token}
    )

    assert response.status_code == 302
    assert fake_habits.last_find_query["user_id"] == "test-user-123"
    assert len(fake_habits.updated) == 0


def test_delete_habit_checks_user_ownership(client):
    test_client, fake_habits = client
    login_test_user(test_client)

    habit_id = str(ObjectId())
    token = get_csrf_token(test_client)

    response = test_client.post(
        f"/delete/{habit_id}",
        data={"csrf_token": token}
    )

    assert response.status_code == 302
    assert fake_habits.deleted[0]["user_id"] == "test-user-123"
def test_logout_requires_post(client):
    test_client, _ = client

    response = test_client.get("/logout")
    assert response.status_code == 405


def test_logout_rejects_missing_csrf_token(client):
    test_client, _ = client

    response = test_client.post("/logout")
    assert response.status_code == 400
def test_google_callback_rejects_invalid_state(client):
    test_client, _ = client

    response = test_client.get(
        "/google/callback?state=invalid-state"
    )

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]