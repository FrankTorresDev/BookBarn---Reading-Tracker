import httpx

from app.core.config import settings
from app.schemas.book import BookSearchResult
from app.schemas.book import BookDetails, AuthorMetadata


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

class OpenLibraryNotFoundError(OpenLibraryError):
    pass


async def fetch_json(
    client: httpx.AsyncClient,
    path: str
) -> dict:

    try:
        response = await client.get(
            f"{settings.open_library_base_url}{path}"
        )

        if response.status_code == 404:
            raise OpenLibraryNotFoundError(
                "Open Library resource not found."
            )

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, dict):
            raise ValueError("Unexpected response format.")

        return data

    except (httpx.HTTPError, ValueError) as exc:
        raise OpenLibraryError(
            "Unable to retrieve Open Library metadata."
        ) from exc


async def get_book_details(
    edition_id: str
) -> BookDetails:

    headers = {
        "User-Agent": settings.open_library_user_agent
    }

    async with httpx.AsyncClient(
        timeout=settings.open_library_timeout,
        headers=headers
    ) as client:

        edition = await fetch_json(
            client,
            f"/books/{edition_id}.json"
        )

        work = {}

        works = edition.get("works") or []

        if works:
            work_key = works[0].get("key")

            if work_key:
                try:
                    work = await fetch_json(
                        client,
                        f"{work_key}.json"
                    )
                except OpenLibraryNotFoundError:
                    pass

        author_refs = edition.get("authors") or []

        if not author_refs:
            author_refs = [
                item.get("author", {})
                for item in work.get("authors", [])
            ]

        authors = []
        seen_authors = set()

        for reference in author_refs:

            author_key = reference.get("key")

            if not author_key:
                continue

            author_id = author_key.split("/")[-1]

            if author_id in seen_authors:
                continue

            try:
                author = await fetch_json(
                    client,
                    f"/authors/{author_id}.json"
                )
            except OpenLibraryNotFoundError:
                continue

            name = author.get("name")

            if name:
                authors.append(
                    AuthorMetadata(
                        open_library_id=author_id,
                        name=name
                    )
                )

                seen_authors.add(author_id)

        description = (
            edition.get("description")
            or work.get("description")
        )

        if isinstance(description, dict):
            description = description.get("value")

        isbn_values = (
            edition.get("isbn_13")
            or edition.get("isbn_10")
            or []
        )

        publication_year = extract_year(
            edition.get("publish_date", "")
        )

        subjects = work.get("subjects") or []

        return BookDetails(
            open_library_id=edition_id,
            title=edition["title"],
            description=description,
            page_count=edition.get("number_of_pages"),
            publication_year=publication_year,
            isbn=isbn_values[0] if isbn_values else None,
            genre=subjects[0][:255] if subjects else None,
            cover_url=(
                "https://covers.openlibrary.org/b/olid/"
                f"{edition_id}-M.jpg?default=false"
            ),
            authors=authors
        )


def extract_year(publish_date: str) -> int | None:
    import re

    match = re.search(r"\b\d{4}\b", publish_date or "")

    return int(match.group()) if match else None