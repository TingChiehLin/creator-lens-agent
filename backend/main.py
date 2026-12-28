from fastapi import FastAPI

app = FastAPI(title="CreatorLens API")


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "app": "CreatorLens"
    }
