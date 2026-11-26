"""Pydantic models for resume screening."""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ResumeData(BaseModel):
    """Extracted resume data."""
    id: str
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    summary: Optional[str] = None
    experience: List[dict] = Field(default_factory=list)
    education: List[dict] = Field(default_factory=list)
    skills: List[str] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)
    projects: List[dict] = Field(default_factory=list)
    raw_text: Optional[str] = None
    upload_date: datetime = Field(default_factory=datetime.utcnow)


class JobDescription(BaseModel):
    """Job description data."""
    id: str
    title: str
    description: str
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    experience_level: str = "mid-level"
    years_experience: int = 3
    salary_range: Optional[str] = None
    created_date: datetime = Field(default_factory=datetime.utcnow)


class SkillMatch(BaseModel):
    """Skill matching result."""
    skill: str
    matched: bool
    importance: str = "medium"  # low, medium, high, critical


class ScreeningResult(BaseModel):
    """Resume screening result."""
    id: str
    resume_id: str
    job_id: str
    overall_score: float = 0.0
    match_percentage: float = 0.0
    matched_skills: List[SkillMatch] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)
    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    recommendation: str = "pending"  # pending, strong_match, good_match, weak_match, no_match
    evaluation_summary: Optional[str] = None
    created_date: datetime = Field(default_factory=datetime.utcnow)


class AgentState(BaseModel):
    """State of an agent during processing."""
    agent_id: str
    agent_name: str
    status: str  # idle, processing, completed, error
    current_task: Optional[str] = None
    progress: int = 0
    errors: List[str] = Field(default_factory=list)
    last_updated: datetime = Field(default_factory=datetime.utcnow)


class MemoryRecord(BaseModel):
    """Memory record response model."""
    id: str
    memory_type: str
    agent_id: Optional[str] = None
    content: dict
    created_at: str
    updated_at: str
    keywords: List[str] = Field(default_factory=list)
    metadata: dict = Field(default_factory=dict)
