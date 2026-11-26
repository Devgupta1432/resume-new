"""Screening session management."""
import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Any
from app.models.screening_session import ScreeningSession, ScreeningSessionSummary


class ScreeningSessionManager:
    """Manages screening sessions and organizes memory entries by session."""
    
    def __init__(self, storage_dir: str = "screening_sessions"):
        """Initialize screening session manager."""
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)
        self.sessions: Dict[str, ScreeningSession] = {}
        self._load_sessions()
    
    def _load_sessions(self):
        """Load all sessions from disk."""
        self.sessions = {}
        if os.path.exists(self.storage_dir):
            for filename in os.listdir(self.storage_dir):
                if filename.endswith('.json'):
                    filepath = os.path.join(self.storage_dir, filename)
                    try:
                        with open(filepath, 'r') as f:
                            data = json.load(f)
                            session = self._dict_to_session(data)
                            self.sessions[session.session_id] = session
                    except Exception as e:
                        print(f"Error loading session {filename}: {e}")
    
    def _dict_to_session(self, data: Dict[str, Any]) -> ScreeningSession:
        """Convert dictionary to ScreeningSession object."""
        session = ScreeningSession(
            session_id=data['session_id'],
            candidate_name=data['candidate_name'],
            resume_name=data['resume_name'],
            job_description=data.get('job_description'),
            status=data.get('status', 'in_progress'),
            score=data.get('score'),
            recommendation=data.get('recommendation'),
            created_at=datetime.fromisoformat(data['created_at']) if data.get('created_at') else datetime.now(),
            completed_at=datetime.fromisoformat(data['completed_at']) if data.get('completed_at') else None,
            episodic_entries=data.get('episodic_entries', []),
            semantic_entries=data.get('semantic_entries', []),
            taxonomic_entries=data.get('taxonomic_entries', []),
            procedural_entries=data.get('procedural_entries', []),
            short_term_entries=data.get('short_term_entries', []),
            evaluation_details=data.get('evaluation_details'),
        )
        return session
    
    def _save_session(self, session: ScreeningSession):
        """Save session to disk."""
        filepath = os.path.join(self.storage_dir, f"{session.session_id}.json")
        with open(filepath, 'w') as f:
            json.dump(session.to_dict(), f, indent=2)
    
    def create_session(
        self,
        session_id: str,
        candidate_name: str,
        resume_name: str,
        job_description: Optional[str] = None
    ) -> ScreeningSession:
        """Create a new screening session."""
        session = ScreeningSession(
            session_id=session_id,
            candidate_name=candidate_name,
            resume_name=resume_name,
            job_description=job_description,
            status="in_progress"
        )
        self.sessions[session_id] = session
        self._save_session(session)
        return session
    
    def get_session(self, session_id: str) -> Optional[ScreeningSession]:
        """Get a screening session by ID."""
        return self.sessions.get(session_id)
    
    def add_memory_entry(self, session_id: str, memory_type: str, entry_id: str):
        """Add a memory entry to a session."""
        session = self.get_session(session_id)
        if session:
            session.add_memory_entry(memory_type, entry_id)
            self._save_session(session)
    
    def complete_session(
        self,
        session_id: str,
        score: float,
        recommendation: str,
        evaluation_details: Dict[str, Any]
    ):
        """Mark a session as completed."""
        session = self.get_session(session_id)
        if session:
            session.mark_completed(score, recommendation, evaluation_details)
            self._save_session(session)
    
    def get_candidate_history(self, candidate_name: str) -> List[ScreeningSession]:
        """Get all screening sessions for a candidate."""
        return [
            session for session in self.sessions.values()
            if session.candidate_name == candidate_name
        ]
    
    def get_all_sessions(self, limit: int = None) -> List[ScreeningSession]:
        """Get all screening sessions, ordered by most recent first."""
        sessions = sorted(
            self.sessions.values(),
            key=lambda s: s.created_at,
            reverse=True
        )
        if limit:
            sessions = sessions[:limit]
        return sessions
    
    def get_sessions_summary(self, limit: int = None) -> List[ScreeningSessionSummary]:
        """Get summary of all screening sessions."""
        sessions = self.get_all_sessions(limit)
        summaries = []
        for session in sessions:
            memory_count = (
                len(session.episodic_entries) +
                len(session.semantic_entries) +
                len(session.taxonomic_entries) +
                len(session.procedural_entries) +
                len(session.short_term_entries)
            )
            summary = ScreeningSessionSummary(
                session_id=session.session_id,
                candidate_name=session.candidate_name,
                resume_name=session.resume_name,
                job_description=session.job_description,
                score=session.score,
                recommendation=session.recommendation,
                created_at=session.created_at.isoformat(),
                status=session.status,
                memory_count=memory_count,
                episodic_entries=session.episodic_entries,
                semantic_entries=session.semantic_entries,
                taxonomic_entries=session.taxonomic_entries,
                procedural_entries=session.procedural_entries,
                short_term_entries=session.short_term_entries,
                evaluation_details=session.evaluation_details
            )
            summaries.append(summary)
        return summaries
    
    def clear_all(self):
        """Clear all sessions."""
        self.sessions = {}
        import shutil
        try:
            if os.path.exists(self.storage_dir):
                # Close any open file handles before deleting
                for session_id in list(self.sessions.keys()):
                    del self.sessions[session_id]
                
                # Try to remove directory
                try:
                    shutil.rmtree(self.storage_dir)
                except (PermissionError, OSError):
                    # If we can't delete, just clear the files inside
                    for filename in os.listdir(self.storage_dir):
                        try:
                            filepath = os.path.join(self.storage_dir, filename)
                            if os.path.isfile(filepath):
                                os.remove(filepath)
                        except (PermissionError, OSError):
                            pass
                
                # Recreate the directory
                os.makedirs(self.storage_dir, exist_ok=True)
        except Exception as e:
            print(f"Warning: Could not fully clear sessions: {e}")
            # Still clear the in-memory sessions
            self.sessions = {}
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get screening statistics."""
        total_sessions = len(self.sessions)
        completed_sessions = sum(1 for s in self.sessions.values() if s.status == "completed")
        in_progress = sum(1 for s in self.sessions.values() if s.status == "in_progress")
        
        scores = [s.score for s in self.sessions.values() if s.score is not None]
        avg_score = sum(scores) / len(scores) if scores else 0
        
        # Count by recommendation
        recommendations = {}
        for session in self.sessions.values():
            if session.recommendation:
                recommendations[session.recommendation] = recommendations.get(session.recommendation, 0) + 1
        
        return {
            "total_sessions": total_sessions,
            "completed_sessions": completed_sessions,
            "in_progress_sessions": in_progress,
            "average_score": round(avg_score, 2),
            "recommendations": recommendations,
            "unique_candidates": len(set(s.candidate_name for s in self.sessions.values()))
        }
