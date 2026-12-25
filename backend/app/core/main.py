from fastapi import FastAPI

app = FastAPI(
    title="BookBarn API",
    description="REST API for a personal book tracking application.",
    version="0.1.0"
)


@app.get("/")
def root():
    return {"message": "Welcome to BookBarn API"}


@app.get("/api/health")
def health_check():
    return {"status": "healthy"}