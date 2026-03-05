import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app

engine = create_engine("sqlite:///./test.db", connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app)


def make_entry(client, title="Тест", content="Содержимое"):
    r = client.post("/api/v1/entries/", json={"title": title, "content": content})
    assert r.status_code == 201
    return r.json()


def test_create_entry(client):
    r = client.post("/api/v1/entries/", json={"title": "День первый", "content": "Всё хорошо."})
    assert r.status_code == 201
    assert r.json()["is_done"] is False


def test_list_entries(client):
    make_entry(client, "Запись 1", "Контент 1")
    make_entry(client, "Запись 2", "Контент 2")
    r = client.get("/api/v1/entries/")
    assert r.json()["total"] == 2


def test_list_filter_is_done(client):
    e = make_entry(client, "Выполненная")
    client.patch(f"/api/v1/entries/{e['id']}/done", params={"is_done": True})
    make_entry(client, "Активная")
    r = client.get("/api/v1/entries/?is_done=true")
    assert r.json()["total"] == 1


def test_list_search(client):
    make_entry(client, "Поход в горы", "Маршрут")
    make_entry(client, "Работа", "Отчёт")
    r = client.get("/api/v1/entries/?search=горы")
    assert r.json()["total"] == 1


def test_get_entry(client):
    e = make_entry(client)
    r = client.get(f"/api/v1/entries/{e['id']}")
    assert r.status_code == 200
    assert r.json()["id"] == e["id"]


def test_get_entry_not_found(client):
    assert client.get("/api/v1/entries/9999").status_code == 404


def test_update_entry(client):
    e = make_entry(client)
    r = client.patch(f"/api/v1/entries/{e['id']}", json={"title": "Новый заголовок"})
    assert r.status_code == 200
    assert r.json()["title"] == "Новый заголовок"
    assert r.json()["content"] == e["content"]


def test_mark_done(client):
    e = make_entry(client)
    r = client.patch(f"/api/v1/entries/{e['id']}/done", params={"is_done": True})
    assert r.status_code == 200
    assert r.json()["is_done"] is True


def test_delete_entry(client):
    e = make_entry(client)
    assert client.delete(f"/api/v1/entries/{e['id']}").status_code == 200
    assert client.get(f"/api/v1/entries/{e['id']}").status_code == 404
