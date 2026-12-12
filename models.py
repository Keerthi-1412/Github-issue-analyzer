from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel


# Cached GitHub issue stored in SQLite
class Issue(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    github_id: int = Field(unique=True, index=True)
    repo: str = Field(index=True)
    title: str
    body: Optional[str] = None
    html_url: str
    created_at: datetime


class ScanRequest(SQLModel):
    repo: str


class ScanResponse(SQLModel):
    repo: str
    issues_fetched: int
    cached_successfully: bool


class AnalyzeRequest(SQLModel):
    repo: str
    prompt: str


class AnalyzeResponse(SQLModel):
    analysis: str
