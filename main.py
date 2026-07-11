from fastapi import FastAPI
from pydantic import BaseModel

from matcher import calculate_match


class MatchRequest(BaseModel):
    resume: str
    job_description: str

app = FastAPI()

@app.get("/")
def root():
    return {"message":"Hello JobMatch AI"}

@app.get("/health")
def health_check():
    return {"status":"ok"}


@app.post("/match")
def match_job(data: MatchRequest):
    return calculate_match(data.resume, data.job_description)
