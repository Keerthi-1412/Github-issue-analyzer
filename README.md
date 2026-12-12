# GitHub Issue Analyzer

A small FastAPI backend that pulls the open issues of any public GitHub repo, caches them in SQLite, and lets you ask Gemini questions about them. Things like "what are the most common bugs people report" or "group these issues by feature area".

## Setup

Install the dependencies

    pip install -r requirements.txt

Create a .env file in the project folder with your keys

    GITHUB_TOKEN=your github personal access token
    GEMINI_API_KEY=your gemini api key

The GitHub token is optional but without it you will hit the rate limit pretty quickly on bigger repos.

Start the server

    uvicorn main:app --reload

It runs on http://127.0.0.1:8000 and you can try out the endpoints from the Swagger page at http://127.0.0.1:8000/docs

## Endpoints

POST /scan takes a repo like "fastapi/fastapi", fetches all its open issues (pull requests are skipped) and saves them to the local database. Running it again on the same repo updates the existing rows instead of duplicating them.

POST /analyze takes the repo and a prompt, and returns Gemini's answer as plain text. The repo has to be scanned first.

POST /analyze-md is the same thing but returns markdown.

## Why SQLite

I only needed a cache that survives restarts, and SQLite does that without running a separate database server. It also plays nicely with SQLModel so the table and the request models live in the same place.

## Project layout

main.py has the routes, models.py the table and request/response schemas, database.py the engine setup, and the services folder has the GitHub fetching and the Gemini call.
