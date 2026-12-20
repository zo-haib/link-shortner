import pytest
from fastapi.testclient import TestClient

from main import app, links

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_links():
    links.clear()
    yield
    links.clear()


def test_create_link_returns_201_and_location():
    response = client.post(
        "/api/v1/links",
        json={"url": "https://example.com", "code": "exam"},
    )
    assert response.status_code == 201
    assert response.json()["code"] == "exam"
    assert response.json()["clicks"] == 0
    assert response.headers["location"] == "/api/v1/links/exam"


def test_generated_code_has_six_characters():
    response = client.post("/api/v1/links", json={"url": "https://example.com"})
    assert response.status_code == 201
    assert len(response.json()["code"]) == 6


def test_duplicate_custom_code_returns_409():
    payload = {"url": "https://example.com", "code": "same"}
    assert client.post("/api/v1/links", json=payload).status_code == 201
    assert client.post("/api/v1/links", json=payload).status_code == 409


def test_invalid_url_returns_422():
    response = client.post("/api/v1/links", json={"url": "not-a-url"})
    assert response.status_code == 422


def test_custom_code_must_be_4_to_12_alphanumeric_characters():
    response = client.post(
        "/api/v1/links", json={"url": "https://example.com", "code": "ab"}
    )
    assert response.status_code == 422


def test_get_one_link():
    client.post(
        "/api/v1/links",
        json={"url": "https://example.com", "code": "exam"},
    )
    response = client.get("/api/v1/links/exam")
    assert response.status_code == 200
    assert response.json()["url"] == "https://example.com/"


def test_unknown_code_returns_404():
    assert client.get("/api/v1/links/nope").status_code == 404


def test_list_links_pagination():
    for code in ["one1", "two2", "three"]:
        client.post(
            "/api/v1/links",
            json={"url": "https://example.com", "code": code},
        )

    response = client.get("/api/v1/links?page=1&limit=2")
    assert response.status_code == 200
    assert response.json()["total"] == 3
    assert len(response.json()["items"]) == 2
    assert response.json()["page"] == 1
    assert response.json()["limit"] == 2


def test_invalid_pagination_returns_422():
    assert client.get("/api/v1/links?page=0").status_code == 422
    assert client.get("/api/v1/links?limit=1000").status_code == 422


def test_patch_updates_url():
    client.post(
        "/api/v1/links",
        json={"url": "https://example.com", "code": "exam"},
    )
    response = client.patch(
        "/api/v1/links/exam", json={"url": "https://openai.com"}
    )
    assert response.status_code == 200
    assert response.json()["url"] == "https://openai.com/"


def test_patch_unknown_code_returns_404():
    response = client.patch(
        "/api/v1/links/nope", json={"url": "https://openai.com"}
    )
    assert response.status_code == 404


def test_delete_link_returns_204():
    client.post(
        "/api/v1/links",
        json={"url": "https://example.com", "code": "exam"},
    )
    response = client.delete("/api/v1/links/exam")
    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/api/v1/links/exam").status_code == 404


def test_delete_unknown_code_returns_404():
    assert client.delete("/api/v1/links/nope").status_code == 404


def test_redirect_increments_click_count():
    client.post(
        "/api/v1/links",
        json={"url": "https://example.com", "code": "exam"},
    )

    redirect = client.get("/exam", follow_redirects=False)
    assert redirect.status_code == 307
    assert redirect.headers["location"] == "https://example.com/"

    details = client.get("/api/v1/links/exam")
    assert details.json()["clicks"] == 1


def test_redirect_unknown_code_returns_404():
    response = client.get("/missing", follow_redirects=False)
    assert response.status_code == 404
