from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse
from sqlmodel import Session, select

from database import create_db_and_tables, engine
from models import Issue, ScanRequest, ScanResponse, AnalyzeRequest, AnalyzeResponse
from services.github_service import fetch_issues
from services.llm_service import analyze_issues


# Create the tables once when the app starts
@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/", response_class=PlainTextResponse)
async def root():
    return "Server Running..."


# Fetch open issues from GitHub and upsert them into the cache
@app.post("/scan", response_model=ScanResponse)
async def scan_repo(request: ScanRequest):
    try:
        issues_data = await fetch_issues(request.repo)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching issues: {str(e)}")

    saved_count = 0
    with Session(engine) as session:
        for issue_dict in issues_data:
            existing = session.exec(select(Issue).where(Issue.github_id == issue_dict["github_id"])).first()
            if existing:
                for key, value in issue_dict.items():
                    setattr(existing, key, value)
            else:
                session.add(Issue(**issue_dict))
            saved_count += 1
        session.commit()

    return ScanResponse(repo=request.repo, issues_fetched=saved_count, cached_successfully=True)


# Load cached issues for a repo, 404 if it was never scanned
def load_cached_issues(repo: str):
    with Session(engine) as session:
        issues = session.exec(select(Issue).where(Issue.repo == repo)).all()
        if not issues:
            raise HTTPException(status_code=404, detail=f"No cached issues found for {repo}. Try running /scan first.")
        return [{"github_id": i.github_id, "title": i.title, "body": i.body or ""} for i in issues]


@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze_repo(request: AnalyzeRequest):
    issues_list = load_cached_issues(request.repo)
    result = await analyze_issues(issues_list, request.prompt, format_type="text")
    return AnalyzeResponse(analysis=result)


@app.post("/analyze-md", response_model=AnalyzeResponse)
async def analyze_repo_md(request: AnalyzeRequest):
    issues_list = load_cached_issues(request.repo)
    result = await analyze_issues(issues_list, request.prompt, format_type="markdown")
    return AnalyzeResponse(analysis=result)
