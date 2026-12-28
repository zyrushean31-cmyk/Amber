from fastapi import FastAPI

app = FastAPI(
    title = "Amber",
    description = "Personal Finance Intelligence Platform"
)

@app.get("/")
def home():
    return {
        "status": "online",
        "message": "FastAPi is running"
    }

