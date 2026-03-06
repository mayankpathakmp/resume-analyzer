# AI Resume Analyzer

An AI-powered resume analysis tool that extracts skills, scores resumes, and matches them against job descriptions using NLP.

![Next.js](https://img.shields.io/badge/Next.js-14-black?logo=next.js)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python)
![TailwindCSS](https://img.shields.io/badge/Tailwind-3.4-06B6D4?logo=tailwindcss)

## Architecture

```
┌─────────────────────────────────────────────────┐
│                   Frontend                       │
│              (Next.js + Tailwind)                │
│                                                  │
│  ┌──────────────┐  ┌─────────────────────────┐  │
│  │  FileUpload   │  │   ResultsDashboard      │  │
│  │  - Drag/Drop  │  │   - Score Ring          │  │
│  │  - Job Desc   │  │   - Skill Tags          │  │
│  │    textarea   │  │   - Score Bars          │  │
│  └──────┬───────┘  │   - Keyword Match       │  │
│         │          │   - Suggestions          │  │
│         │          └─────────────────────────┘  │
└─────────┼───────────────────────────────────────┘
          │ POST /analyze (multipart/form-data)
          ▼
┌─────────────────────────────────────────────────┐
│                   Backend                        │
│                  (FastAPI)                        │
│                                                  │
│  ┌──────────────────────────────────────────┐   │
│  │              ResumeParser                 │   │
│  │  - PDF extraction (pdfplumber)            │   │
│  │  - DOCX extraction (python-docx)          │   │
│  │  - Contact info regex                     │   │
│  │  - Section detection                      │   │
│  └──────────────┬───────────────────────────┘   │
│                 ▼                                │
│  ┌──────────────────────────────────────────┐   │
│  │            ResumeAnalyzer                 │   │
│  │  - Skill extraction (100+ tech skills)    │   │
│  │  - Education analysis                     │   │
│  │  - Experience timeline detection          │   │
│  │  - Action verb & metrics analysis         │   │
│  └──────────────┬───────────────────────────┘   │
│                 ▼                                │
│  ┌──────────────────────────────────────────┐   │
│  │             ResumeScorer                  │   │
│  │  - Multi-dimensional scoring              │   │
│  │  - TF-IDF job description matching        │   │
│  │  - Keyword gap analysis                   │   │
│  │  - Actionable suggestions                 │   │
│  └──────────────────────────────────────────┘   │
└─────────────────────────────────────────────────┘
```

## Features

- **Resume Parsing** — Supports PDF, DOCX, and TXT uploads
- **Skill Extraction** — Detects 100+ skills across languages, frameworks, data science, cloud/DevOps, databases, and soft skills
- **Multi-Dimensional Scoring** — Rates skills, experience, education, formatting, and impact separately
- **Job Description Matching** — TF-IDF cosine similarity + keyword gap analysis
- **Actionable Suggestions** — Specific improvements to boost your resume
- **Beautiful UI** — Score rings, progress bars, skill tags, and responsive layout

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- npm or yarn

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the API server
uvicorn main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`. Docs at `http://localhost:8000/docs`.

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start the dev server
npm run dev
```

Open `http://localhost:3000` in your browser.

## API Endpoints

| Method | Endpoint   | Description                          |
|--------|-----------|--------------------------------------|
| GET    | `/health` | Health check                         |
| POST   | `/analyze` | Analyze a resume (multipart upload) |

### POST `/analyze`

**Request:** `multipart/form-data`
- `file` (required) — Resume file (PDF, DOCX, or TXT, max 5MB)
- `job_description` (optional) — Job description text for matching

**Response:**
```json
{
  "score": 72.5,
  "summary": {
    "skills_score": 80.0,
    "experience_score": 70.0,
    "education_score": 85.0,
    "formatting_score": 55.0,
    "impact_score": 45.0
  },
  "skills": {
    "languages": ["python", "javascript"],
    "frameworks": ["react", "fastapi"],
    "data_science": ["pandas", "scikit-learn"]
  },
  "experience": {
    "year_range": "2020-2025",
    "estimated_years": 5,
    "has_section": true
  },
  "education": {
    "degrees": ["master"],
    "has_section": true
  },
  "suggestions": [
    "Quantify your impact with numbers",
    "Add missing sections: Summary"
  ],
  "keyword_match": {
    "similarity_pct": 45.2,
    "matched_keywords": ["python", "react", "api"],
    "missing_keywords": ["kubernetes", "terraform"],
    "match_rate": 62.5
  }
}
```

## Tech Stack

| Layer     | Technology                  |
|-----------|-----------------------------|
| Frontend  | Next.js 14, React 18, Tailwind CSS, Lucide Icons |
| Backend   | FastAPI, Python 3.11+       |
| NLP       | scikit-learn (TF-IDF), regex-based entity extraction |
| Parsing   | pdfplumber, python-docx     |

## Project Structure

```
resume-analyzer/
├── backend/
│   ├── main.py                  # FastAPI app & /analyze endpoint
│   ├── requirements.txt
│   └── services/
│       ├── parser.py            # Resume text extraction & parsing
│       ├── analyzer.py          # Skill/experience/education analysis
│       └── scorer.py            # Scoring engine & suggestions
├── frontend/
│   ├── package.json
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   └── src/
│       ├── app/
│       │   ├── layout.tsx
│       │   ├── page.tsx         # Main page with upload + results
│       │   └── globals.css
│       ├── components/
│       │   ├── FileUpload.tsx   # Drag & drop upload + job desc
│       │   └── ResultsDashboard.tsx  # Score rings, bars, suggestions
│       └── types.ts
└── README.md
```

## License

MIT
