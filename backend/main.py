import os
import re
import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load API key from backend/.env
load_dotenv(Path(__file__).with_name(".env"))

API_KEY = os.getenv("GEMINI_API_KEY")

client = (
    genai.Client(
        api_key=API_KEY,
        http_options=types.HttpOptions(timeout=10000)
    )
    if API_KEY else None
)
MODEL_NAME = "gemini-3.5-flash-lite"

# Store previously analysed requests
analysis_cache = {}

app = FastAPI(
    title="BriefReady API",
    description="AI-Powered Client Requirement Intelligence Platform",
    version="2.0.0"
)

DEFAULT_ORIGINS = [
    "http://localhost:4200",
    "https://brief-ready-abishek6.vercel.app",
    "https://brief-ready-abishekk6.vercel.app",
    "https://brief-ready-jade-zeta.vercel.app",
    "https://brief-ready-psq1.vercel.app",
]

extra_origins = [
    origin.strip().rstrip("/")
    for origin in os.getenv("CORS_ORIGINS", "").split(",")
    if origin.strip()
]

ALLOWED_ORIGINS = list(dict.fromkeys(DEFAULT_ORIGINS + extra_origins))

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    request: str


VAGUE_WORDS = re.compile(
    r"\b(soon|quickly|asap|modern|beautiful|attractive|"
    r"necessary|appropriate|best|user-friendly|professional|"
    r"easy|good|simple|fast)\b",
    re.IGNORECASE
)


def find_missing(source):
    checks = [
        (
            "Project deadline",
            r"\b(deadline|due date|within \d+ days|"
            r"by \w+day|by \d{1,2}[/-]\d{1,2})\b",
            "What is the exact project deadline?"
        ),
        (
            "Project budget",
            r"\b(budget|cost|price|payment|quotation)\b",
            "What is the expected project budget?"
        ),
        (
            "Target audience",
            r"\b(target audience|target users|customers|"
            r"end users|user group)\b",
            "Who is the intended target audience?"
        )
    ]

    missing = []
    questions = []

    for label, pattern, question in checks:
        if not re.search(pattern, source, re.IGNORECASE):
            missing.append({
                "text": label,
                "status": "Missing",
                "quote": ""
            })
            questions.append(question)

    return missing, questions


def fallback_analysis(source):
    statements = [
        item.strip()
        for item in re.split(r"(?<=[.!?])\s+|\n+", source)
        if item.strip()
    ]

    requirements = []

    for statement in statements:
        status = (
            "Unclear" if VAGUE_WORDS.search(statement)
            else "Confirmed"
        )

        requirements.append({
            "text": statement,
            "status": status,
            "quote": statement
        })

    missing, questions = find_missing(source)

    deliverables = [
        item["text"] for item in requirements
        if item["status"] == "Confirmed"
    ]

    return build_response(
        source, requirements, missing, questions, deliverables
    )


def build_response(source, requirements, missing, questions, deliverables):
    brief = (
        "PROJECT BRIEF\n\n"
        f"ORIGINAL CLIENT REQUEST:\n{source}\n\n"
        "EXTRACTED REQUIREMENTS:\n"
        + "\n".join(
            f"- {item['status']}: {item['text']}"
            for item in requirements
        )
        + "\n\nMISSING INFORMATION:\n"
        + "\n".join(f"- {item['text']}" for item in missing)
    )

    confirmed = sum(
        1 for item in requirements
        if item["status"] == "Confirmed"
    )

    unclear = sum(
        1 for item in requirements
        if item["status"] == "Unclear"
    )

    return {
        "requirements": requirements + missing,
        "deliverables": deliverables,
        "questions": questions,
        "brief": brief,
        "summary": {
            "total": len(requirements) + len(missing),
            "confirmed": confirmed,
            "unclear": unclear,
            "missing": len(missing)
        }
    }


def gemini_analysis(source):
    prompt = f"""
You are BriefReady, an expert client requirement analyst.

Analyse the following client request.

CLIENT REQUEST:
{source}

Return ONLY valid JSON with these fields:

{{
  "requirements": [
    {{
      "text": "individual requirement",
      "status": "Confirmed or Unclear",
      "quote": "exact words copied from the client request"
    }}
  ],
  "questions": [
    "important question to ask the client"
  ],
  "deliverables": [
    "specific deliverable"
  ]
}}

STRICT RULES:
1. Break compound sentences into individual requirements.
2. Confirmed means the client clearly and specifically stated it.
3. Unclear means the requirement is vague or needs clarification.
4. Every quote must be an exact substring of the original request.
5. Never invent a quote.
6. Do not treat assumptions as confirmed facts.
7. Identify vague terms such as modern, soon, attractive and necessary.
8. Do not add deadline, budget or audience details that are not provided.
9. Deliverables must come only from clearly stated requirements.
10. Return JSON only. No Markdown or explanations.
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    raw = response.text.strip()

    # Remove Markdown code fences if present
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)

    result = json.loads(raw)

    requirements = []

    for item in result.get("requirements", []):
        text = str(item.get("text", "")).strip()
        quote = str(item.get("quote", "")).strip()
        status = item.get("status", "Unclear")

        if not text:
            continue

        # Verify the quote against the original request
        if not quote or quote not in source:
            status = "Unclear"
            quote = ""

        if status not in ["Confirmed", "Unclear"]:
            status = "Unclear"

        requirements.append({
            "text": text,
            "status": status,
            "quote": quote
        })

    missing, default_questions = find_missing(source)

    questions = result.get("questions", [])
    if not isinstance(questions, list):
        questions = []

    questions = [
        str(q).strip() for q in questions if str(q).strip()
    ]

    # Avoid duplicate missing-information questions
    for question in default_questions:
        q = question.lower()

        if "deadline" in q or "exact project deadline" in q:
            keywords = [
                "deadline", "due date", "what date", "timeframe",
                "completion date", "target completion", "when do you need"
            ]
        elif "budget" in q:
            keywords = ["budget", "cost", "price", "payment"]
        else:
            keywords = ["target audience", "target users", "customers", "end users"]

        already_asked = any(
            any(keyword in existing.lower() for keyword in keywords)
            for existing in questions
        )

        if not already_asked:
            questions.append(question)


    # Prepare confirmed deliverables
    deliverables = [
        item["text"]
        for item in requirements
        if item["status"] == "Confirmed"
    ]

    # Return the complete analysis response
    return build_response(
        source,
        requirements,
        missing,
        questions,
        deliverables
    )


@app.get("/")
def home():
    return {
        "message": "Welcome to BriefReady API",
        "status": "running"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "project": "BriefReady",
        "ai_enabled": client is not None,
        "model": MODEL_NAME
    }



@app.post("/api/analyze")
def analyze_request(data: AnalyzeRequest):

    source = data.request.strip()

    if not source:
        raise HTTPException(
            status_code=400,
            detail="Please enter a client request."
        )

    # Return cached result for repeated requests
    if source in analysis_cache:
        print("Returning cached analysis.")
        return analysis_cache[source]

    if client is not None:
        try:
            print("Starting Gemini analysis...")

            result = gemini_analysis(source)

            analysis_cache[source] = result

            print("Gemini analysis successful.")
            return result

        except Exception as error:
            print("Gemini analysis failed:", str(error))
            print("Using rule-based fallback.")

    result = fallback_analysis(source)

    # Cache fallback result too
    analysis_cache[source] = result

    return result
