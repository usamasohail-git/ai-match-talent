"""
Candidate profile schemas.
"""

import uuid

from pydantic import Field

from app.models.candidate import ExperienceLevel, RemotePreference
from app.schemas.common import BaseSchema, TimestampSchema


class SkillItem(BaseSchema):
    """Individual skill with proficiency level."""

    name: str
    proficiency: str | None = None  # beginner, intermediate, advanced, expert
    years: int | None = None


class EducationItem(BaseSchema):
    """Education entry."""

    institution: str
    degree: str
    field_of_study: str | None = None
    start_year: int | None = None
    end_year: int | None = None
    gpa: float | None = None


class ExperienceItem(BaseSchema):
    """Work experience entry."""

    company: str
    title: str
    description: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    is_current: bool = False
    skills_used: list[str] = []


class CandidateProfileCreate(BaseSchema):
    """Create candidate profile."""

    headline: str | None = None
    summary: str | None = None
    experience_level: ExperienceLevel | None = None
    experience_years: int | None = None
    skills: list[SkillItem] = []
    desired_role: str | None = None
    desired_salary_min: float | None = None
    desired_salary_max: float | None = None
    salary_currency: str = "USD"
    preferred_industries: list[str] = []
    location: str | None = None
    country: str | None = None
    remote_preference: RemotePreference | None = None
    willing_to_relocate: bool = False
    visa_required: bool = False
    career_goals: str | None = None
    portfolio_url: str | None = None
    linkedin_url: str | None = None
    github_url: str | None = None


class CandidateProfileUpdate(BaseSchema):
    """Update candidate profile."""

    headline: str | None = None
    summary: str | None = None
    experience_level: ExperienceLevel | None = None
    experience_years: int | None = None
    skills: list[SkillItem] | None = None
    desired_role: str | None = None
    desired_salary_min: float | None = None
    desired_salary_max: float | None = None
    salary_currency: str | None = None
    preferred_industries: list[str] | None = None
    location: str | None = None
    country: str | None = None
    remote_preference: RemotePreference | None = None
    willing_to_relocate: bool | None = None
    visa_required: bool | None = None
    education: list[EducationItem] | None = None
    experience: list[ExperienceItem] | None = None
    certifications: list[str] | None = None
    languages: list[str] | None = None
    career_goals: str | None = None
    portfolio_url: str | None = None
    linkedin_url: str | None = None
    github_url: str | None = None
    is_open_to_work: bool | None = None


class CandidateProfileResponse(TimestampSchema):
    """Candidate profile response."""

    id: uuid.UUID
    user_id: uuid.UUID
    headline: str | None = None
    summary: str | None = None
    experience_level: ExperienceLevel | None = None
    experience_years: int | None = None
    skills: list[SkillItem] = []
    desired_role: str | None = None
    desired_salary_min: float | None = None
    desired_salary_max: float | None = None
    salary_currency: str = "USD"
    preferred_industries: list[str] = []
    location: str | None = None
    country: str | None = None
    remote_preference: RemotePreference | None = None
    willing_to_relocate: bool = False
    visa_required: bool = False
    education: list[EducationItem] = []
    experience: list[ExperienceItem] = []
    certifications: list[str] = []
    languages: list[str] = []
    career_goals: str | None = None
    portfolio_url: str | None = None
    linkedin_url: str | None = None
    github_url: str | None = None
    is_open_to_work: bool = True
    profile_completeness: int = 0
