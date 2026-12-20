# Link Shortener API

A small REST API built with Python 3.13, FastAPI and Pydantic. It creates short codes for long URLs, redirects visitors and counts clicks.

> **Storage note:** This Day 1 version stores data in a Python dictionary. All links and click counts are lost when the application stops or restarts. A database is intentionally not used in this project.

## Requirements

- Python 3.13
- uv

Install uv using the official instructions at https://docs.astral.sh/uv/getting-started/installation/.

## Setup

```bash
git clone <your-repository-url>
cd link-shortener
uv sync
```

## Run the API

```bash
uv run fastapi dev main.py
```

Open the interactive API documentation at http://127.0.0.1:8000/docs.

## Endpoints

| Method | Path | Purpose | Success |
|---|---|---|---|
| POST | `/api/v1/links` | Create a short link | 201 |
| GET | `/api/v1/links` | List links with pagination | 200 |
| GET | `/api/v1/links/{code}` | Get link details and clicks | 200 |
| PATCH | `/api/v1/links/{code}` | Update destination URL | 200 |
| DELETE | `/api/v1/links/{code}` | Delete a link | 204 |
| GET | `/{code}` | Redirect to destination | 307 |

## Examples with curl

Create a link with a custom code:

```bash
curl -i -X POST http://127.0.0.1:8000/api/v1/links \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com","code":"exam"}'
```

Create a link with an automatically generated code:

```bash
curl -i -X POST http://127.0.0.1:8000/api/v1/links \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com"}'
```

List links:

```bash
curl "http://127.0.0.1:8000/api/v1/links?page=1&limit=10"
```

Get details:

```bash
curl http://127.0.0.1:8000/api/v1/links/exam
```

Follow the short link without automatically following the redirect in curl:

```bash
curl -i http://127.0.0.1:8000/exam
```

Update the destination:

```bash
curl -X PATCH http://127.0.0.1:8000/api/v1/links/exam \
  -H "Content-Type: application/json" \
  -d '{"url":"https://openai.com"}'
```

Delete a link:

```bash
curl -i -X DELETE http://127.0.0.1:8000/api/v1/links/exam
```

## Run tests

```bash
uv run pytest
```

## Status codes

- `201 Created`: link created; response includes a `Location` header.
- `200 OK`: link read, listed or updated.
- `204 No Content`: link deleted; empty response body.
- `307 Temporary Redirect`: redirect to the saved destination and increment clicks.
- `404 Not Found`: short code does not exist.
- `409 Conflict`: requested custom code is already taken.
- `422 Unprocessable Entity`: invalid URL, code format or pagination input.

## Project structure

```text
link-shortener/
├── main.py
├── pyproject.toml
├── README.md
├── .gitignore
└── tests/
    └── test_main.py
```

## Notes

- Generated codes contain six random letters or digits.
- Custom codes must contain 4–12 letters or digits.
- Pagination defaults to page 1 and limit 10; limit must be between 1 and 100.
- The redirect route is registered after the API router so it does not capture API paths.
- HTTP 307 is used so the browser does not permanently cache the redirect as it might with 301; requests can reach the API again and be counted.

## License

This project is for learning and educational use.
