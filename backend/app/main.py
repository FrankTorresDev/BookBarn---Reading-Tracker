from fastapi import FastAPI

from app.routers import books, auth


app = FastAPI(
    title="BookBarn API",
    description="REST API for a personal book tracking application.",
    version="0.1.0"
)


app.include_router(books.router)
app.include_router(auth.router)

@app.get("/")
def root():
    return {"message": "Welcome to BookBarn API"}


@app.get("/api/health")
def health():
    return {"status": "healthy"}