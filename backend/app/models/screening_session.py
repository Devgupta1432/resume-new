"""Screening session model for tracking candidate screenings."""
from datetime import datetime
from typing import Optional, List, Dict, Any, Union
from dataclasses import dataclass, asdict


@dataclass
class ScreeningSession:
    """Represents a single candidate screening session."""
    
    session_id: str
    candidate_name: str
    resume_name: str
    job_description: Optional[str] = None
    status: str = "in_progress"  # in_progress, completed, failed
    score: Optional[float] = None
    recommendation: Optional[str] = None
    created_at: datetime = None
    completed_at: Optional[datetime] = None
    
    # Related memory entry IDs or full entries
    episodic_entries: Union[List[str], List[Dict[str, Any]]] = None
    semantic_entries: Union[List[str], List[Dict[str, Any]]] = None
    taxonomic_entries: Union[List[str], List[Dict[str, Any]]] = None
    procedural_entries: Union[List[str], List[Dict[str, Any]]] = None
    short_term_entries: Union[List[str], List[Dict[str, Any]]] = None
    
    # Additional metadata
    evaluation_details: Optional[Dict[str, Any]] = None
    
    # Flag to indicate whether entries are full objects or just IDs
    entries_are_full_objects: bool = False
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.episodic_entries is None:
            self.episodic_entries = []
        if self.semantic_entries is None:
            self.semantic_entries = []
        if self.taxonomic_entries is None:
            self.taxonomic_entries = []
        if self.procedural_entries is None:
            self.procedural_entries = []
        if self.short_term_entries is None:
            self.short_term_entries = []
    
    def to_dict(self):
        """Convert to dictionary."""
        data = asdict(self)
        data['created_at'] = self.created_at.isoformat() if self.created_at else None
        data['completed_at'] = self.completed_at.isoformat() if self.completed_at else None
        return data
    
    def mark_completed(self, score: float, recommendation: str, evaluation_details: Dict[str, Any]):
        """Mark screening as completed."""
        self.status = "completed"
        self.completed_at = datetime.now()
        self.score = score
        self.recommendation = recommendation
        self.evaluation_details = evaluation_details
    
    def add_memory_entry(self, memory_type: str, entry_id: str):
        """Add a memory entry to this session."""
        if memory_type == "episodic":
            self.episodic_entries.append(entry_id)
        elif memory_type == "semantic":
            self.semantic_entries.append(entry_id)
        elif memory_type == "taxonomic":
            self.taxonomic_entries.append(entry_id)
        elif memory_type == "procedural":
            self.procedural_entries.append(entry_id)
        elif memory_type == "short_term":
            self.short_term_entries.append(entry_id)


@dataclass
class ScreeningSessionSummary:
    """Summary of a screening session for display."""
    
    session_id: str
    candidate_name: str
    resume_name: str
    job_description: Optional[str]
    score: Optional[float]
    recommendation: Optional[str]
    created_at: str
    status: str
    memory_count: int
    episodic_entries: List[str] = None
    semantic_entries: List[str] = None
    taxonomic_entries: List[str] = None
    procedural_entries: List[str] = None
    short_term_entries: List[str] = None
    evaluation_details: Optional[Dict[str, Any]] = None
    
    def __post_init__(self):
        if self.episodic_entries is None:
            self.episodic_entries = []
        if self.semantic_entries is None:
            self.semantic_entries = []
        if self.taxonomic_entries is None:
            self.taxonomic_entries = []
        if self.procedural_entries is None:
            self.procedural_entries = []
        if self.short_term_entries is None:
            self.short_term_entries = []
    
    def to_dict(self):
        return asdict(self)
