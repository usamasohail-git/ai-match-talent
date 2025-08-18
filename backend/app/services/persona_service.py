"""
Persona service — generates AI personas for candidates and jobs using LLM.
"""
import json
import structlog
from typing import Any
from app.services.ai import LLMMessage, LLMConfig
from app.services.ai.provider_factory import get_llm_provider

logger = structlog.get_logger(__name__)

CANDIDATE_PERSONA_SCHEMA = {
    "technical_strengths": ["string"],
    "leadership_signals": ["string"],
    "seniority_assessment": "string",
    "industry_fit": ["string"],
    "career_goals": "string",
    "growth_trajectory": "string",
    "summary": "string",
}

JOB_PERSONA_SCHEMA = {
    "candidate_archetype": "string",
    "seniority_expectation": "string",
    "skill_expectations": ["string"],
    "team_fit_indicators": ["string"],
    "hiring_intent_summary": "string",
}

class PersonaService:
    """Generates AI-powered personas for candidates and jobs."""

    async def generate_candidate_persona(self, resume_text: str, profile_data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Generate a candidate persona from resume text and profile data."""
        provider = get_llm_provider()
        context = f"Resume:\n{resume_text[:4000]}"
        if profile_data:
            context += f"\n\nProfile Data:\n{json.dumps(profile_data, indent=2)[:2000]}"
        messages = [
            LLMMessage(role="system", content=(
                "You are an expert talent analyst. Analyze the candidate's resume and profile to generate a comprehensive persona. "
                "Identify technical strengths, leadership signals, seniority level, industry fit, career goals, growth trajectory, and provide a summary. "
                "Be specific and evidence-based in your analysis."
            )),
            LLMMessage(role="user", content=f"Analyze this candidate and generate a persona:\n\n{context}"),
        ]
        try:
            result = await provider.generate_structured(messages, CANDIDATE_PERSONA_SCHEMA, LLMConfig(temperature=0.3, max_tokens=2000))
            logger.info("candidate_persona_generated")
            return result
        except Exception as e:
            logger.error("candidate_persona_generation_failed", error=str(e))
            return {"summary": "Persona generation failed", "technical_strengths": [], "leadership_signals": [], "seniority_assessment": "unknown", "industry_fit": [], "career_goals": "", "growth_trajectory": ""}

    async def generate_job_persona(self, job_title: str, job_description: str, requirements: list[str] | None = None) -> dict[str, Any]:
        """Generate a job persona from job description."""
        provider = get_llm_provider()
        context = f"Title: {job_title}\nDescription: {job_description[:3000]}"
        if requirements:
            context += f"\nRequirements: {', '.join(requirements[:20])}"
        messages = [
            LLMMessage(role="system", content=(
                "You are an expert hiring analyst. Analyze this job posting to generate a job persona. "
                "Describe the ideal candidate archetype, expected seniority, skill expectations, team fit indicators, and hiring intent."
            )),
            LLMMessage(role="user", content=f"Analyze this job posting:\n\n{context}"),
        ]
        try:
            result = await provider.generate_structured(messages, JOB_PERSONA_SCHEMA, LLMConfig(temperature=0.3, max_tokens=1500))
            logger.info("job_persona_generated")
            return result
        except Exception as e:
            logger.error("job_persona_generation_failed", error=str(e))
            return {"candidate_archetype": "", "seniority_expectation": "unknown", "skill_expectations": [], "team_fit_indicators": [], "hiring_intent_summary": ""}

persona_service = PersonaService()
