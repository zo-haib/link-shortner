import secrets
import string
from datetime import datetime, timezone

from fastapi import APIRouter, FastAPI, HTTPException, Query, Response
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field, HttpUrl

ALPHABET = string.ascii_letters + string.digits

app = FastAPI(title="Link Shortener API", version="1.0.0")
api = APIRouter(prefix="/api/v1", tags=["links"])

# Temporary in-memory storage. All data is lost when the server restarts.
links: dict[str, dict] = {}


class LinkCreate(BaseModel):
    url: HttpUrl
    code: str | None = Field(default=None, pattern=r"^[A-Za-z0-9]{4,12}$")


class LinkUpdate(BaseModel):
    url: HttpUrl


class LinkOut(BaseModel):
    code: str
    url: str
    clicks: int
    created_at: datetime


class Page(BaseModel):
    items: list[LinkOut]
    total: int
    page: int
    limit: int


def new_code() -> str:
    """Generate a unique six-character code."""
    while True:
        code = "".join(secrets.choice(ALPHABET) for _ in range(6))
        if code not in links:
            return code


@api.post("/links", response_model=LinkOut, status_code=201)
def create_link(body: LinkCreate, response: Response):
    code = body.code or new_code()

    if code in links:
        raise HTTPException(status_code=409, detail="Code already taken")

    link = {
        "code": code,
        "url": str(body.url),
        "clicks": 0,
        "created_at": datetime.now(timezone.utc),
    }
    links[code] = link
    response.headers["Location"] = f"/api/v1/links/{code}"
    return link


@api.get("/links", response_model=Page)
def list_links(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
):
    all_links = sorted(
        links.values(), key=lambda item: item["created_at"], reverse=True
    )
    total = len(all_links)
    start = (page - 1) * limit
    end = start + limit

    return {
        "items": all_links[start:end],
        "total": total,
        "page": page,
        "limit": limit,
    }


@api.get("/links/{code}", response_model=LinkOut)
def get_link(code: str):
    link = links.get(code)
    if link is None:
        raise HTTPException(status_code=404, detail="Link not found")
    return link


@api.patch("/links/{code}", response_model=LinkOut)
def update_link(code: str, body: LinkUpdate):
    link = links.get(code)
    if link is None:
        raise HTTPException(status_code=404, detail="Link not found")

    link["url"] = str(body.url)
    return link


@api.delete("/links/{code}", status_code=204)
def delete_link(code: str):
    if code not in links:
        raise HTTPException(status_code=404, detail="Link not found")

    del links[code]
    return Response(status_code=204)


# Register API routes before the catch-all redirect route.
app.include_router(api)


@app.get("/{code}", include_in_schema=False)
def follow(code: str):
    link = links.get(code)
    if link is None:
        raise HTTPException(status_code=404, detail="Link not found")

    link["clicks"] += 1
    return RedirectResponse(url=link["url"], status_code=307)
