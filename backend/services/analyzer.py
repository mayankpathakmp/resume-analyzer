import re


TECH_SKILLS = {
    "languages": [
        "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust",
        "ruby", "php", "swift", "kotlin", "scala", "r", "matlab", "sql", "html",
        "css", "dart", "perl", "lua", "shell", "bash",
    ],
    "frameworks": [
        "react", "angular", "vue", "next.js", "nextjs", "django", "flask",
        "fastapi", "spring", "express", "node.js", "nodejs", "rails",
        "flutter", "swiftui", ".net", "laravel", "svelte", "nuxt",
    ],
    "data_science": [
        "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "keras",
        "matplotlib", "seaborn", "plotly", "spark", "hadoop", "airflow",
        "mlflow", "dbt", "tableau", "power bi", "jupyter", "opencv",
        "nltk", "spacy", "huggingface", "langchain", "transformers",
    ],
    "cloud_devops": [
        "aws", "azure", "gcp", "docker", "kubernetes", "terraform",
        "jenkins", "github actions", "ci/cd", "linux", "nginx",
        "redis", "kafka", "rabbitmq", "elasticsearch",
    ],
    "databases": [
        "postgresql", "mysql", "mongodb", "redis", "sqlite", "dynamodb",
        "cassandra", "neo4j", "firebase", "supabase",
    ],
    "tools": [
        "git", "jira", "confluence", "figma", "postman", "swagger",
        "webpack", "vite", "graphql", "rest api", "microservices",
        "agile", "scrum",
    ],
}

SOFT_SKILLS = [
    "leadership", "communication", "teamwork", "problem solving",
    "critical thinking", "time management", "collaboration",
    "project management", "mentoring", "presentation",
]

DEGREE_PATTERNS = [
    r"(bachelor|b\.?s\.?|b\.?a\.?|b\.?tech|b\.?e\.?)",
    r"(master|m\.?s\.?|m\.?a\.?|m\.?tech|m\.?e\.?|mba)",
    r"(ph\.?d|doctorate|doctoral)",
    r"(associate|diploma|certificate)",
]

ACTION_VERBS = [
    "developed", "designed", "implemented", "built", "created", "led",
    "managed", "optimized", "improved", "increased", "decreased", "reduced",
    "launched", "deployed", "architected", "automated", "analyzed",
    "engineered", "collaborated", "delivered", "integrated", "scaled",
    "mentored", "researched", "published", "presented",
]


class ResumeAnalyzer:
    """Analyzes parsed resume data for skills, experience, and quality."""

    def analyze(self, parsed: dict) -> dict:
        raw = parsed["raw_text"].lower()
        sections = parsed["sections"]

        return {
            "raw_text": parsed["raw_text"],
            "contact": parsed["contact"],
            "word_count": parsed["word_count"],
            "line_count": parsed["line_count"],
            "skills": self._extract_skills(raw),
            "education": self._analyze_education(sections.get("education", "")),
            "experience": self._analyze_experience(raw, sections),
            "sections_found": list(sections.keys()),
            "action_verbs_used": self._find_action_verbs(raw),
            "metrics_used": self._find_metrics(parsed["raw_text"]),
        }

    def _extract_skills(self, text: str) -> dict:
        found = {}
        for category, skills in TECH_SKILLS.items():
            matched = [s for s in skills if s.lower() in text]
            if matched:
                found[category] = matched

        soft = [s for s in SOFT_SKILLS if s.lower() in text]
        if soft:
            found["soft_skills"] = soft

        return found

    def _analyze_education(self, edu_text: str) -> dict:
        text_lower = edu_text.lower()
        degrees = []
        for pattern in DEGREE_PATTERNS:
            if re.search(pattern, text_lower):
                match = re.search(pattern, text_lower)
                degrees.append(match.group(0))

        return {
            "degrees_found": degrees,
            "has_education": len(degrees) > 0,
            "raw": edu_text[:500] if edu_text else "",
        }

    def _analyze_experience(self, raw: str, sections: dict) -> dict:
        exp_text = sections.get("experience", "") or sections.get("work experience", "") or sections.get("professional experience", "")

        year_matches = re.findall(r"(20\d{2}|19\d{2})", raw)
        years = sorted(set(int(y) for y in year_matches))

        return {
            "year_range": f"{years[0]}-{years[-1]}" if len(years) >= 2 else "Not detected",
            "estimated_years": years[-1] - years[0] if len(years) >= 2 else 0,
            "has_experience_section": bool(exp_text),
            "raw": exp_text[:500] if exp_text else "",
        }

    def _find_action_verbs(self, text: str) -> list[str]:
        return [v for v in ACTION_VERBS if v in text]

    def _find_metrics(self, text: str) -> list[str]:
        patterns = [
            r"\d+%",
            r"\$[\d,]+[kKmMbB]?",
            r"\d+x\b",
            r"\d+\+?\s*(users|customers|clients|projects|applications|teams|members)",
        ]
        results = []
        for p in patterns:
            matches = re.findall(p, text, re.IGNORECASE)
            results.extend(matches[:5])
        return results[:15]
