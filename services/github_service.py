import os
import httpx
from datetime import datetime
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")


# Fetch all open issues for "owner/repo", following pagination
async def fetch_issues(repo: str) -> List[Dict[str, Any]]:
    if not GITHUB_TOKEN:
        print("Warning: GITHUB_TOKEN not found in environment variables.")

    headers = {"Accept": "application/vnd.github.v3+json"}
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"

    url = f"https://api.github.com/repos/{repo}/issues"
    params = {"state": "open", "per_page": 100, "page": 1}
    all_issues = []

    async with httpx.AsyncClient() as client:
        while True:
            try:
                response = await client.get(url, headers=headers, params=params)
                response.raise_for_status()
            except httpx.HTTPStatusError as e:
                if e.response.status_code == 404:
                    raise ValueError(f"Repository '{repo}' not found.")
                raise

            issues = response.json()
            if not issues:
                break

            for issue in issues:
                # The issues API also returns pull requests, skip them
                if "pull_request" in issue:
                    continue
                all_issues.append({
                    "github_id": issue["id"],
                    "repo": repo,
                    "title": issue["title"],
                    "body": issue.get("body") or "",
                    "html_url": issue["html_url"],
                    "created_at": datetime.fromisoformat(issue["created_at"].replace("Z", "+00:00")),
                })

            # Stop when GitHub reports no next page
            if "next" not in response.links:
                break
            params["page"] += 1

    return all_issues
