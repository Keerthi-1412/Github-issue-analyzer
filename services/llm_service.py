import os
import google.generativeai as genai
from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

FORMAT_INSTRUCTIONS = {
    "text": "Return the response in PLAIN TEXT format. Do NOT use markdown headers, bold, italics, or code blocks.",
    "markdown": "Return the response in MARKDOWN format. Use headers, bolding, and lists where appropriate.",
}


# Send the cached issues plus the user's prompt to Gemini and return its answer
async def analyze_issues(issues: List[Dict[str, str]], prompt: str, format_type: str = "text") -> str:
    if not GEMINI_API_KEY:
        return "Error: GEMINI_API_KEY not found in environment variables."
    if not issues:
        return "No issues found to analyze."

    context_parts = []
    for issue in issues:
        part = f"Issue #{issue['github_id']}: {issue['title']}\n"
        if issue["body"]:
            # Cap each body at 2000 chars to keep the prompt size reasonable
            part += f"Body: {issue['body'][:2000]}...\n"
        context_parts.append(part)

    joined_context = "\n---\n".join(context_parts)
    format_instruction = FORMAT_INSTRUCTIONS.get(format_type.lower(), "")

    full_prompt = f"""
        You are a GitHub Repository Analyzer.
        Here are the open issues for a repository:

        {joined_context}

        ---
        User Request: {prompt}

        {format_instruction}

        Please analyze the issues above and answer the user's request.
        """

    try:
        model = genai.GenerativeModel("gemini-3-flash-preview")
        response = model.generate_content(full_prompt)
        return response.text
    except Exception as e:
        return f"Error calling Gemini API: {str(e)}"
