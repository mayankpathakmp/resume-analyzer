from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import tempfile
import os

from services.parser import ResumeParser
from services.analyzer import ResumeAnalyzer
from services.scorer import ResumeScorer

app = FastAPI(title="AI Resume Analyzer", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalysisResponse(BaseModel):
    score: float
    summary: dict
    skills: dict
    experience: dict
    education: dict
    suggestions: list[str]
    keyword_match: dict


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_resume(
    file: UploadFile = File(...),
    job_description: str = Form(default=""),
):
    allowed_types = {
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "text/plain",
    }
    if file.content_type not in allowed_types:
        from fastapi import HTTPException
        raise HTTPException(400, "Unsupported file type. Upload PDF, DOCX, or TXT.")

    suffix_map = {
        "application/pdf": ".pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
        "text/plain": ".txt",
    }
    suffix = suffix_map.get(file.content_type, ".txt")

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        content = await file.read()
        if len(content) > 5 * 1024 * 1024:
            from fastapi import HTTPException
            raise HTTPException(400, "File too large. Maximum 5MB.")
        tmp.write(content)
        tmp_path = tmp.name

    try:
        parser = ResumeParser()
        raw_text = parser.extract_text(tmp_path, file.content_type)
        parsed = parser.parse(raw_text)

        analyzer = ResumeAnalyzer()
        analysis = analyzer.analyze(parsed)

        scorer = ResumeScorer()
        result = scorer.score(analysis, job_description)

        return result
    finally:
        os.unlink(tmp_path)
