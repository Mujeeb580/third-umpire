from fastapi import FastAPI

app = FastAPI()


@app.get("/health/live")
def check_live() -> dict[str, str]:
    return {"status": "broken"}
