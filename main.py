from fastapi import FastAPI

from matching_service import extract_profiles, generate_detailed_match
from matcher import calculate_match
from schemas import DetailedMatchResponse, ExtractionDetailResponse, MatchRequest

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


@app.post("/match/detail", response_model=DetailedMatchResponse)
def match_job_detail(data: MatchRequest) -> DetailedMatchResponse:
    return generate_detailed_match(data.resume, data.job_description)


@app.post("/extract/detail", response_model=ExtractionDetailResponse)
def extract_detail(data: MatchRequest) -> ExtractionDetailResponse:
    return extract_profiles(data.resume, data.job_description)
