from fastapi import FastAPI
from routers import health, pull_requests, statistics, teams, users

app = FastAPI(title="PR Reviewer Assignment Service", version="1.0.0")

app.include_router(teams.router)
app.include_router(users.router)
app.include_router(pull_requests.router)
app.include_router(health.router)
app.include_router(statistics.router)


@app.get("/")
def root():
    return {"message": "PR Reviewer Assignment Service"}
