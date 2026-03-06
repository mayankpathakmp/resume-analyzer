import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class ResumeScorer:
    """Scores a resume analysis and generates improvement suggestions."""

    def score(self, analysis: dict, job_description: str = "") -> dict:
        scores = {
            "skills_score": self._score_skills(analysis["skills"]),
            "experience_score": self._score_experience(analysis["experience"]),
            "education_score": self._score_education(analysis["education"]),
            "formatting_score": self._score_formatting(analysis),
            "impact_score": self._score_impact(analysis),
        }

        keyword_match = {}
        if job_description.strip():
            keyword_match = self._match_job_description(
                analysis["raw_text"], job_description
            )
            scores["relevance_score"] = keyword_match.get("similarity_pct", 0)

        overall = round(
            sum(scores.values()) / len(scores),
            1,
        )

        suggestions = self._generate_suggestions(analysis, scores, keyword_match)

        return {
            "score": overall,
            "summary": scores,
            "skills": analysis["skills"],
            "experience": {
                "year_range": analysis["experience"]["year_range"],
                "estimated_years": analysis["experience"]["estimated_years"],
                "has_section": analysis["experience"]["has_experience_section"],
            },
            "education": {
                "degrees": analysis["education"]["degrees_found"],
                "has_section": analysis["education"]["has_education"],
            },
            "suggestions": suggestions,
            "keyword_match": keyword_match,
        }

    def _score_skills(self, skills: dict) -> float:
        total = sum(len(v) for v in skills.values())
        if total >= 15:
            return 95.0
        if total >= 10:
            return 80.0
        if total >= 5:
            return 60.0
        if total >= 2:
            return 40.0
        return 20.0

    def _score_experience(self, exp: dict) -> float:
        years = exp.get("estimated_years", 0)
        has_section = exp.get("has_experience_section", False)
        score = 20.0
        if has_section:
            score += 30.0
        score += min(years * 8, 50.0)
        return min(score, 100.0)

    def _score_education(self, edu: dict) -> float:
        if not edu["has_education"]:
            return 30.0
        degrees = " ".join(edu["degrees_found"]).lower()
        if "ph" in degrees or "doctor" in degrees:
            return 100.0
        if "master" in degrees or "m.s" in degrees or "mba" in degrees:
            return 85.0
        if "bachelor" in degrees or "b.s" in degrees or "b.tech" in degrees:
            return 70.0
        return 50.0

    def _score_formatting(self, analysis: dict) -> float:
        score = 40.0
        sections = analysis["sections_found"]

        important = ["education", "experience", "skills", "summary"]
        found_important = sum(1 for s in important if s in sections)
        score += found_important * 10

        wc = analysis["word_count"]
        if 300 <= wc <= 800:
            score += 15
        elif 200 <= wc <= 1000:
            score += 8

        contact = analysis["contact"]
        if contact.get("email"):
            score += 5
        if contact.get("linkedin") or contact.get("github"):
            score += 5

        return min(score, 100.0)

    def _score_impact(self, analysis: dict) -> float:
        verbs = len(analysis["action_verbs_used"])
        metrics = len(analysis["metrics_used"])

        score = 20.0
        score += min(verbs * 5, 40.0)
        score += min(metrics * 8, 40.0)
        return min(score, 100.0)

    def _match_job_description(self, resume_text: str, jd_text: str) -> dict:
        vectorizer = TfidfVectorizer(stop_words="english", max_features=200)
        tfidf = vectorizer.fit_transform([resume_text.lower(), jd_text.lower()])
        similarity = cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]

        jd_words = set(re.findall(r"\b[a-z]{3,}\b", jd_text.lower()))
        resume_words = set(re.findall(r"\b[a-z]{3,}\b", resume_text.lower()))
        stop = {"the", "and", "for", "are", "with", "this", "that", "from", "have",
                "will", "been", "they", "your", "you", "our", "not", "but", "all"}
        jd_keywords = jd_words - stop
        matched = jd_keywords & resume_words
        missing = jd_keywords - resume_words

        top_missing = sorted(missing)[:20]

        return {
            "similarity_pct": round(similarity * 100, 1),
            "matched_keywords": sorted(matched)[:30],
            "missing_keywords": top_missing,
            "match_rate": round(len(matched) / max(len(jd_keywords), 1) * 100, 1),
        }

    def _generate_suggestions(
        self, analysis: dict, scores: dict, keyword_match: dict
    ) -> list[str]:
        suggestions = []

        if scores["skills_score"] < 60:
            suggestions.append(
                "Add more technical skills. Include specific tools, frameworks, and languages you've worked with."
            )

        if scores["experience_score"] < 50:
            suggestions.append(
                "Strengthen your experience section with detailed bullet points for each role."
            )

        if scores["impact_score"] < 50:
            if len(analysis["action_verbs_used"]) < 5:
                suggestions.append(
                    "Use more action verbs (e.g., 'developed', 'optimized', 'deployed') to describe your achievements."
                )
            if len(analysis["metrics_used"]) < 2:
                suggestions.append(
                    "Quantify your impact with numbers (e.g., 'Improved performance by 40%', 'Managed a team of 5')."
                )

        if scores["formatting_score"] < 60:
            missing = {"education", "experience", "skills", "summary"} - set(
                analysis["sections_found"]
            )
            if missing:
                suggestions.append(
                    f"Add missing sections: {', '.join(missing).title()}"
                )

        contact = analysis["contact"]
        if not contact.get("email"):
            suggestions.append("Include your email address for contact.")
        if not contact.get("linkedin") and not contact.get("github"):
            suggestions.append(
                "Add your LinkedIn profile or GitHub URL to showcase your work."
            )

        wc = analysis["word_count"]
        if wc < 200:
            suggestions.append(
                "Your resume is too short. Aim for 300-700 words for a strong one-page resume."
            )
        elif wc > 1000:
            suggestions.append(
                "Your resume may be too long. Consider trimming to keep it concise (under 800 words for 1 page)."
            )

        if keyword_match and keyword_match.get("missing_keywords"):
            top = keyword_match["missing_keywords"][:10]
            suggestions.append(
                f"Consider adding these keywords from the job description: {', '.join(top)}"
            )

        if not suggestions:
            suggestions.append("Great resume! It covers all the key areas well.")

        return suggestions
