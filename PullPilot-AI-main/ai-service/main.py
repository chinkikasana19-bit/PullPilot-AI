import os
import json
import re
import time
from typing import List, Optional, Any, Dict

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from groq import Groq


load_dotenv()

app = FastAPI(title="PullPilot AI Review Service")


# -----------------------------
# Request models
# -----------------------------

class PRFile(BaseModel):
    filename: str
    status: Optional[str] = ""
    additions: Optional[int] = 0
    deletions: Optional[int] = 0
    changes: Optional[int] = 0
    patch: Optional[str] = ""


class AnalyzeRequest(BaseModel):
    repo: str
    pullNumber: str
    totalFiles: int
    files: List[PRFile]


# -----------------------------
# Groq client
# -----------------------------

def get_client() -> Groq:
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key or api_key == "PASTE_YOUR_GROQ_API_KEY_HERE":
        raise HTTPException(
            status_code=400,
            detail=(
                "GROQ_API_KEY is missing. "
                "Add your Groq API key inside ai-service/.env"
            ),
        )

    return Groq(
        api_key=api_key,
        timeout=45.0,
    )


# -----------------------------
# Prompt helpers
# -----------------------------

def limit_patch_text(
    files: List[PRFile],
    max_chars_per_file: int = 7000,
    max_total_chars: int = 30000,
) -> str:
    """
    Limits patch size so very large pull requests do not create
    an unnecessarily large AI prompt.
    """

    formatted_files = []
    total_chars = 0

    for file in files:
        patch = file.patch or ""

        if len(patch) > max_chars_per_file:
            patch = (
                patch[:max_chars_per_file]
                + "\n\n[PATCH TRUNCATED DUE TO LENGTH]"
            )

        file_text = f"""
FILE: {file.filename}
STATUS: {file.status}
ADDITIONS: {file.additions}
DELETIONS: {file.deletions}
CHANGES: {file.changes}

PATCH:
{patch}
"""

        remaining_chars = max_total_chars - total_chars

        if remaining_chars <= 0:
            formatted_files.append(
                "\n[ADDITIONAL FILES OMITTED DUE TO PROMPT SIZE]"
            )
            break

        if len(file_text) > remaining_chars:
            formatted_files.append(
                file_text[:remaining_chars]
                + "\n[CONTENT TRUNCATED DUE TO TOTAL PROMPT SIZE]"
            )
            break

        formatted_files.append(file_text)
        total_chars += len(file_text)

    return "\n\n".join(formatted_files)


def extract_json_from_text(text: str) -> Dict[str, Any]:
    """
    Extracts valid JSON even when the AI surrounds it with
    markdown code fences.
    """

    cleaned = (text or "").strip()

    cleaned = re.sub(
        r"^```json\s*",
        "",
        cleaned,
        flags=re.IGNORECASE,
    ).strip()

    cleaned = re.sub(r"^```\s*", "", cleaned).strip()
    cleaned = re.sub(r"\s*```$", "", cleaned).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", cleaned, re.DOTALL)

    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass

    return {
        "overallScore": 50,
        "riskLevel": "Medium",
        "summary": "The AI response could not be parsed as valid JSON.",
        "issues": [
            {
                "title": "Invalid AI response format",
                "severity": "Medium",
                "file": "N/A",
                "description": cleaned[:500] or "The AI returned an empty response.",
                "suggestion": "Run the analysis again or reduce the PR size.",
            }
        ],
        "fileReviews": [],
        "recommendations": [],
        "testsToAdd": [],
        "positivePoints": [],
    }


def build_review_prompt(data: AnalyzeRequest) -> str:
    files_text = limit_patch_text(data.files)

    return f"""
You are PullPilot AI, a senior software engineer reviewing a GitHub pull request.

Review the changed code carefully.

Repository: {data.repo}
Pull Request Number: {data.pullNumber}
Total Changed Files: {data.totalFiles}

Changed files and patches:

{files_text}

Review the pull request for:

1. Bugs and incorrect logic
2. Possible runtime errors
3. Security vulnerabilities
4. Authentication and authorization problems
5. Missing input validation
6. Code smells
7. Performance problems
8. Maintainability problems
9. Missing edge-case handling
10. Missing tests
11. Positive aspects of the implementation

Return only one valid JSON object.

Use exactly this structure:

{{
  "overallScore": 0,
  "riskLevel": "Low",
  "summary": "Short overall review summary",
  "issues": [
    {{
      "title": "Issue title",
      "severity": "Low",
      "file": "filename",
      "description": "Clear description of the problem",
      "suggestion": "Practical explanation of how to fix it"
    }}
  ],
  "fileReviews": [
    {{
      "filename": "filename",
      "status": "modified",
      "summary": "Short file-level review",
      "quality": "Good"
    }}
  ],
  "recommendations": [
    "Recommendation 1",
    "Recommendation 2"
  ],
  "testsToAdd": [
    "Test case suggestion 1",
    "Test case suggestion 2"
  ],
  "positivePoints": [
    "Positive point 1",
    "Positive point 2"
  ]
}}

Rules:

- overallScore must be a number from 0 to 100.
- riskLevel must be exactly Low, Medium, or High.
- severity must be exactly Low, Medium, or High.
- quality must be exactly Good, Needs Improvement, or Risky.
- Mention exact filenames wherever possible.
- Do not invent problems that are not visible in the supplied patch.
- For a safe pull request, the score should normally be above 75.
- For serious security or runtime problems, the score should normally be below 60.
- If no issues are found, return an empty issues array.
- Return valid JSON only.
- Do not use markdown code fences.
- Do not include explanations outside the JSON object.
"""


# -----------------------------
# Routes
# -----------------------------

@app.get("/")
def home():
    return {
        "success": True,
        "message": "PullPilot AI Groq service is running",
        "provider": "Groq",
    }


@app.get("/health")
def health():
    return {
        "success": True,
        "status": "healthy",
        "provider": "Groq",
        "model": os.getenv(
            "GROQ_MODEL",
            "llama-3.3-70b-versatile",
        ),
        "apiKeyLoaded": bool(os.getenv("GROQ_API_KEY")),
    }


@app.post("/analyze-pr")
def analyze_pr(data: AnalyzeRequest):
    try:
        if not data.files:
            raise HTTPException(
                status_code=400,
                detail="The pull request does not contain any changed files.",
            )

        client = get_client()

        model_name = os.getenv(
            "GROQ_MODEL",
            "llama-3.3-70b-versatile",
        )

        prompt = build_review_prompt(data)

        response = None
        last_error = None

        # Retry temporary rate-limit and service errors.
        for attempt in range(2):
            try:
                print(
                    f"Groq analysis attempt {attempt + 1}/2 "
                    f"using {model_name}"
                )

                response = client.chat.completions.create(
                    model=model_name,
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                "You are an expert code reviewer. "
                                "Always return valid JSON only."
                            ),
                        },
                        {
                            "role": "user",
                            "content": prompt,
                        },
                    ],
                    temperature=0.2,
                    max_tokens=4000,
                    response_format={
                        "type": "json_object",
                    },
                )

                print("Groq response received successfully")
                break

            except Exception as error:
                last_error = error
                error_text = str(error)

                print(
                    f"Groq attempt {attempt + 1} failed: "
                    f"{repr(error)}"
                )

                is_temporary_error = any(
                    code in error_text
                    for code in ["429", "500", "502", "503", "504"]
                )

                if is_temporary_error and attempt == 0:
                    print("Waiting 2 seconds before retry...")
                    time.sleep(2)
                    continue

                raise

        if response is None:
            raise Exception(
                f"Groq did not return a response: {last_error}"
            )

        if not response.choices:
            raise Exception("Groq returned no completion choices.")

        ai_text = response.choices[0].message.content or ""

        if not ai_text.strip():
            raise Exception("Groq returned an empty response.")

        parsed_review = extract_json_from_text(ai_text)

        return {
            "success": True,
            "message": "PR analyzed successfully",
            "provider": "Groq",
            "model": model_name,
            "repo": data.repo,
            "pullNumber": data.pullNumber,
            "review": parsed_review,
        }

    except HTTPException:
        raise

    except Exception as error:
        print("Groq AI review error:", repr(error))

        error_message = str(error)

        if "401" in error_message:
            status_code = 401
            public_message = (
                "Invalid Groq API key. Check GROQ_API_KEY "
                "inside ai-service/.env."
            )

        elif "429" in error_message:
            status_code = 429
            public_message = (
                "Groq rate limit reached. Wait briefly and try again."
            )

        elif any(
            code in error_message
            for code in ["500", "502", "503", "504"]
        ):
            status_code = 503
            public_message = (
                "Groq is temporarily unavailable. Please try again."
            )

        else:
            status_code = 500
            public_message = f"AI review failed: {error_message}"

        raise HTTPException(
            status_code=status_code,
            detail=public_message,
        )