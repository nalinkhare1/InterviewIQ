import os
import json
import random
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import google.generativeai as genai

app = FastAPI(title="InterviewIQ API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

QUESTION_BANK = {
    "behavioral": [
        "Tell me about a time you handled a difficult team conflict.",
        "Describe a situation where you had to meet a tight deadline.",
        "Give an example of when you showed leadership under pressure.",
        "Tell me about a time you failed and what you learned from it.",
        "Describe a situation where you had to adapt quickly to change.",
        "Tell me about a time you went above and beyond for a project.",
        "Describe a moment when you had to influence someone without authority.",
        "Tell me about a time you received critical feedback and how you handled it.",
    ],
    "technical": [
        "Explain the difference between REST and GraphQL APIs.",
        "How would you optimize a slow database query?",
        "Walk me through how you would design a URL shortener.",
        "What is the difference between process and thread?",
        "How does garbage collection work in Python/Java?",
        "Explain the CAP theorem in distributed systems.",
        "What are SOLID principles and why do they matter?",
        "How would you approach debugging a memory leak in production?",
    ],
    "situational": [
        "What would you do if you disagreed with your manager's decision?",
        "How would you handle a situation where two team members are in conflict?",
        "If you had three urgent tasks and limited time, how would you prioritize?",
        "What would you do if you realized you made a mistake that affected a client?",
        "How would you handle being assigned a project with unclear requirements?",
    ]
}

class EvaluateRequest(BaseModel):
    question: str
    answer: str
    question_type: str = "behavioral"

class SessionSummaryRequest(BaseModel):
    answers: list
    behavioral_scores: dict

class QuestionRequest(BaseModel):
    category: str = "behavioral"
    count: int = 5

@app.get("/health")
def health():
    return {"status": "ok", "gemini_configured": bool(GEMINI_API_KEY)}

@app.post("/questions")
def get_questions(req: QuestionRequest):
    category = req.category if req.category in QUESTION_BANK else "