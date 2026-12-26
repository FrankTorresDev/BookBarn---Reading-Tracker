import httpx

from app.core.config import settings
from app.schemas.book import BookSearchResult


class OpenLibraryError(Exception):
    pass


async def search_books(
    query: str,
    limit: int = 10,
    page: int = 1
) -> list[BookSearchResult]:

    url = f"{settings.open_library_base_url}/search.json"

    params = {
        "q": query,
        "limit": limit,
        "page": page,
        "fields": (
            "key,title,author_name,"
            "editions,editions.key,editions.title"
        )
    }

    headers = {
        "User-Agent": settings.open_library_user_agent
    }

    try:
        async with httpx.AsyncClient(
            timeout=settings.open_library_timeout,
            headers=headers
        ) as client:

            response = await client.get(
                url,
                params=params
            )

            response.raise_for_status()

            data = response.json()

    except (httpx.HTTPError, ValueError) as exc:
        raise OpenLibraryError(
            "Unable to retrieve books from Open Library."
        ) from exc

    results = []

    for work in data.get("docs", []):

        editions = work.get("editions", {}).get("docs", [])

        for edition in editions:

            edition_key = edition.get("key")
            title = edition.get("title") or work.get("title")

            if not edition_key or not title:
                continue

            edition_id = edition_key.split("/")[-1]

            if not edition_id.endswith("M"):
                continue

            book = BookSearchResult(
                open_library_id=edition_id,
                title=title,
                author_names=work.get("author_name") or [],
                cover_url=(
                    "https://covers.openlibrary.org/b/olid/"
                    f"{edition_id}-M.jpg?default=false"
                )
            )

            results.append(book)

    return results