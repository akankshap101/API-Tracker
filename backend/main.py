from fastapi import FastAPI

app = FastAPI(title="API_Tracker")

@app.get("/")
def root():
    return {"message": "API Tracker is running"}

@app.get("/health")
def health():
    return {"status": "healthy"}