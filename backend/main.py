from fastapi import FastAPI
from pydantic import BaseModel
from agent import run_agent

app = FastAPI(title="CreatorLens API")

# Define the request model for research requests
class ResearchRequest(BaseModel):
    topic: str

# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "app": "CreatorLens"
    }

# Agent main endpoint for research requests
@app.post("/research")
def research(request: ResearchRequest):
    #Call the agent function to process the research request
    result = run_agent(request.topic)
    return result