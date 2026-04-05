from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai
import os
import json
import re

app = FastAPI(title="AI Interview Coach API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure Gemini
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY_HERE")
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")


class EvaluateRequest(BaseModel):
    question: str
    answer: str
    filler_count: int
    avg_eye_contact: float      # 0-100
    avg_posture: float          # 0-100
    avg_smile: float            # 0-100
    duration_seconds: int


class ScoreResponse(BaseModel):
    star_score: int             # 0-100
    relevance_score: int        # 0-100
    depth_score: int            # 0-100
    communication_score: int    # 0-100
    overall_score: int          # 0-100
    feedback: str
    strengths: list[str]
    improvements: list[str]
    star_breakdown: dict


EVAL_PROMPT = """
You are an expert interview coach evaluating a candidate's response.

QUESTION: {question}

CANDIDATE'S ANSWER: {answer}

BEHAVIORAL METRICS:
- Eye contact score: {eye_contact}/100
- Posture score: {posture}/100
- Smile/confidence score: {smile}/100
- Filler words used ("um", "uh", "like", "you know"): {filler_count}
- Answer duration: {duration} seconds

Evaluate the answer using STAR method (Situation, Task, Action, Result) and return ONLY a JSON object with this exact structure:
{{
  "star_score": <0-100, how well they used STAR structure>,
  "relevance_score": <0-100, how relevant the answer is to the question>,
  "depth_score": <0-100, depth and specificity of the answer>,
  "communication_score": <0-100, combined verbal clarity + behavioral score>,
  "overall_score": <0-100, weighted average>,
  "feedback": "<2-3 sentence overall feedback>",
  "strengths": ["<strength 1>", "<strength 2>", "<strength 3>"],
  "improvements": ["<improvement 1>", "<improvement 2>", "<improvement 3>"],
  "star_breakdown": {{
    "situation": "<did they set context? yes/partial/no>",
    "task": "<did they define their role? yes/partial/no>",
    "action": "<did they explain actions? yes/partial/no>",
    "result": "<did they share outcomes? yes/partial/no>"
  }}
}}

Return ONLY the JSON, no markdown, no explanation.
"""


@app.get("/")
def root():
    return {"status": "AI Interview Coach API running"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/questions")
def get_questions():
    questions = [
        "Tell me about yourself and your background.",
        "Describe a challenging project you worked on. What was your role and what was the outcome?",
        "Tell me about a time you had to work under pressure or a tight deadline.",
        "How do you handle disagreements with team members or stakeholders?",
        "Describe a situation where you had to learn something new quickly.",
        "Tell me about a time you failed. What did you learn from it?",
        "Where do you see yourself in 5 years?",
        "Why are you interested in this role/company?",
        "Describe your most significant technical achievement.",
        "How do you prioritize tasks when everything seems urgent?"
    ]
    return {"questions": questions}


@app.post("/evaluate", response_model=ScoreResponse)
async def evaluate_answer(req: EvaluateRequest):
    if not req.answer.strip():
        raise HTTPException(status_code=400, detail="Answer cannot be empty")

    prompt = EVAL_PROMPT.format(
        question=req.question,
        answer=req.answer,
        eye_contact=round(req.avg_eye_contact),
        posture=round(req.avg_posture),
        smile=round(req.avg_smile),
        filler_count=req.filler_count,
        duration=req.duration_seconds
    )

    try:
        response = model.generate_content(prompt)
        raw = response.text.strip()

        # Strip markdown if present
        raw = re.sub(r"^```json\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)

        data = json.loads(raw)

        # Clamp all scores to 0-100
        for key in ["star_score", "relevance_score", "depth_score", "communication_score", "overall_score"]:
            data[key] = max(0, min(100, int(data.get(key, 50))))

        return ScoreResponse(**data)

    except json.JSONDecodeError as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse Gemini response: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gemini API error: {str(e)}")


@app.post("/session-summary")
async def session_summary(answers: list[dict]):
    """Takes all per-answer scores, returns an overall session summary from Gemini."""
    if not answers:
        raise HTTPException(status_code=400, detail="No answers provided")

    summary_prompt = f"""
You are an expert interview coach. Here is a candidate's performance across {len(answers)} interview questions:

{json.dumps(answers, indent=2)}

Write a concise session summary (4-6 sentences) covering:
1. Overall performance level (strong/average/needs work)
2. Top 2 strengths demonstrated consistently
3. Top 2 areas to focus on before next interview
4. One specific actionable tip

Return ONLY a JSON object:
{{
  "summary": "<your summary text>",
  "overall_grade": "<A/B/C/D/F>",
  "top_strengths": ["<strength 1>", "<strength 2>"],
  "focus_areas": ["<area 1>", "<area 2>"],
  "action_tip": "<one specific tip>"
}}
"""
    try:
        response = model.generate_content(summary_prompt)
        raw = response.text.strip()
        raw = re.sub(r"^```json\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
        return json.loads(raw)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
