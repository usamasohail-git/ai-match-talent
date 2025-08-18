"""
Multi-layer matching engine.

Layer 1: Hard filters (location, salary, employment type, visa)
Layer 2: Semantic similarity via embeddings
Layer 3: Weighted scoring (skills 35%, experience 20%, similarity 25%, location 10%, preference 10%)
"""
import structlog
from typing import Any
from dataclasses import dataclass, field
from app.services.embedding_service import embedding_service

logger = structlog.get_logger(__name__)

WEIGHTS = {"skills": 0.35, "experience": 0.20, "similarity": 0.25, "location": 0.10, "preference": 0.10}

@dataclass
class MatchResult:
    candidate_id: str
    job_id: str
    overall_score: float = 0.0
    skill_score: float = 0.0
    experience_score: float = 0.0
    similarity_score: float = 0.0
    location_score: float = 0.0
    preference_score: float = 0.0
    passed_hard_filters: bool = True
    match_reasons: list[str] = field(default_factory=list)
    explanation: dict[str, Any] = field(default_factory=dict)

class MatchingService:
    """Multi-layer candidate-job matching engine."""

    def calculate_match(self, candidate: dict[str, Any], job: dict[str, Any], candidate_embedding: list[float] | None = None, job_embedding: list[float] | None = None) -> MatchResult:
        """Calculate match score between a candidate and job."""
        result = MatchResult(candidate_id=str(candidate.get("id", "")), job_id=str(job.get("id", "")))

        # Layer 1: Hard filters
        if not self._check_hard_filters(candidate, job, result):
            result.passed_hard_filters = False
            result.overall_score = 0.0
            return result

        # Layer 2: Component scores
        result.skill_score = self._calculate_skill_score(candidate, job, result)
        result.experience_score = self._calculate_experience_score(candidate, job, result)
        result.location_score = self._calculate_location_score(candidate, job, result)
        result.preference_score = self._calculate_preference_score(candidate, job, result)

        # Semantic similarity
        if candidate_embedding and job_embedding:
            similarity = embedding_service.cosine_similarity(candidate_embedding, job_embedding)
            result.similarity_score = max(0, min(100, similarity * 100))
            if result.similarity_score > 70:
                result.match_reasons.append(f"Semantic similarity score: {result.similarity_score:.0f}%")

        # Layer 3: Weighted scoring
        result.overall_score = (
            result.skill_score * WEIGHTS["skills"] +
            result.experience_score * WEIGHTS["experience"] +
            result.similarity_score * WEIGHTS["similarity"] +
            result.location_score * WEIGHTS["location"] +
            result.preference_score * WEIGHTS["preference"]
        )

        result.explanation = {
            "overall_score": round(result.overall_score, 1),
            "breakdown": {
                "skills": {"score": round(result.skill_score, 1), "weight": "35%"},
                "experience": {"score": round(result.experience_score, 1), "weight": "20%"},
                "similarity": {"score": round(result.similarity_score, 1), "weight": "25%"},
                "location": {"score": round(result.location_score, 1), "weight": "10%"},
                "preference": {"score": round(result.preference_score, 1), "weight": "10%"},
            },
            "reasons": result.match_reasons,
        }
        return result

    def _check_hard_filters(self, candidate: dict, job: dict, result: MatchResult) -> bool:
        """Layer 1: Hard filter checks."""
        # Salary check
        cand_min = candidate.get("desired_salary_min")
        job_max = job.get("salary_max")
        if cand_min and job_max and cand_min > job_max * 1.2:
            result.match_reasons.append("Salary expectations misaligned")
            return False
        # Visa check
        if candidate.get("visa_required") and not job.get("visa_sponsorship"):
            result.match_reasons.append("Visa sponsorship not available")
            return False
        return True

    def _calculate_skill_score(self, candidate: dict, job: dict, result: MatchResult) -> float:
        """Calculate skills match score 0-100."""
        cand_skills = set()
        for s in candidate.get("skills", []):
            if isinstance(s, dict):
                cand_skills.add(s.get("name", "").lower())
            else:
                cand_skills.add(str(s).lower())
        job_skills = {s.lower() for s in job.get("required_skills", [])}
        if not job_skills:
            return 50.0
        matched = cand_skills & job_skills
        score = (len(matched) / len(job_skills)) * 100 if job_skills else 50
        for skill in matched:
            result.match_reasons.append(f"{skill.title()} expertise detected")
        return min(100, score)

    def _calculate_experience_score(self, candidate: dict, job: dict, result: MatchResult) -> float:
        """Calculate experience match score 0-100."""
        cand_years = candidate.get("experience_years", 0) or 0
        min_years = job.get("min_experience_years", 0) or 0
        max_years = job.get("max_experience_years", 99) or 99
        if min_years <= cand_years <= max_years:
            result.match_reasons.append(f"{cand_years} years experience matches requirement")
            return 100.0
        elif cand_years < min_years:
            gap = min_years - cand_years
            return max(0, 100 - gap * 20)
        else:
            return max(60, 100 - (cand_years - max_years) * 5)

    def _calculate_location_score(self, candidate: dict, job: dict, result: MatchResult) -> float:
        """Calculate location fit score 0-100."""
        cand_remote = candidate.get("remote_preference", "")
        job_remote = job.get("remote_preference", "")
        cand_loc = (candidate.get("location") or "").lower()
        job_loc = (job.get("location") or "").lower()
        if cand_remote == "remote" and job_remote in ("remote", "flexible"):
            result.match_reasons.append("Location preference aligned (remote)")
            return 100.0
        if cand_loc and job_loc and cand_loc == job_loc:
            result.match_reasons.append("Location preference aligned")
            return 100.0
        if candidate.get("willing_to_relocate"):
            return 70.0
        if not job_loc or job_remote == "remote":
            return 80.0
        return 40.0

    def _calculate_preference_score(self, candidate: dict, job: dict, result: MatchResult) -> float:
        """Calculate preference alignment score 0-100."""
        score = 50.0
        cand_salary_min = candidate.get("desired_salary_min")
        cand_salary_max = candidate.get("desired_salary_max")
        job_salary_min = job.get("salary_min")
        job_salary_max = job.get("salary_max")
        if cand_salary_min and job_salary_max:
            if job_salary_min and cand_salary_max:
                if job_salary_min <= cand_salary_max and cand_salary_min <= job_salary_max:
                    result.match_reasons.append("Salary expectations aligned")
                    score += 30
        cand_industries = set(i.lower() for i in candidate.get("preferred_industries", []))
        job_industry = (job.get("industry") or "").lower()
        if job_industry and job_industry in cand_industries:
            score += 20
        return min(100, score)

matching_service = MatchingService()
