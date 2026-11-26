"""Session storage for active screening sessions."""
from datetime import datetime
from typing import Dict, Optional, Any
import asyncio


class ScreeningSession:
    """Represents an active screening session."""
    
    def __init__(self, session_id: str, job_id: str):
        self.session_id = session_id
        self.job_id = job_id
        self.status = "processing"  # processing, completed, error
        self.stages = []
        self.current_stage_index = -1
        self.result = None
        self.error = None
        self.start_time = datetime.now()
        self.end_time = None
        self.created_at = datetime.now()
    
    def add_stage_update(self, stage_name: str, stage_data: Dict[str, Any]):
        """Record a stage update during processing."""
        self.current_stage_index += 1
        self.stages.append({
            'index': self.current_stage_index,
            'name': stage_name,
            'data': stage_data,
            'timestamp': datetime.now().isoformat()
        })
    
    def complete(self, result: Dict[str, Any]):
        """Mark screening as completed."""
        self.status = "completed"
        self.result = result
        self.end_time = datetime.now()
    
    def set_error(self, error: str):
        """Mark screening as errored."""
        self.status = "error"
        self.error = error
        self.end_time = datetime.now()
    
    def to_dict(self):
        """Convert session to dictionary for JSON response."""
        return {
            'session_id': self.session_id,
            'job_id': self.job_id,
            'status': self.status,
            'current_stage_index': self.current_stage_index,
            'total_stages': len(self.stages),
            'stages': self.stages,
            'result': self.result,
            'error': self.error,
            'start_time': self.start_time.isoformat(),
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'created_at': self.created_at.isoformat()
        }


class SessionStorage:
    """In-memory storage for active screening sessions."""
    
    def __init__(self):
        self.sessions: Dict[str, ScreeningSession] = {}
        self.lock = asyncio.Lock()
    
    async def create_session(self, session_id: str, job_id: str) -> ScreeningSession:
        """Create a new screening session."""
        async with self.lock:
            session = ScreeningSession(session_id, job_id)
            self.sessions[session_id] = session
            return session
    
    async def get_session(self, session_id: str) -> Optional[ScreeningSession]:
        """Get a screening session by ID."""
        async with self.lock:
            return self.sessions.get(session_id)
    
    async def update_stage(self, session_id: str, stage_name: str, stage_data: Dict[str, Any]):
        """Update the current stage of a screening session."""
        async with self.lock:
            session = self.sessions.get(session_id)
            if session:
                session.add_stage_update(stage_name, stage_data)
    
    async def complete_session(self, session_id: str, result: Dict[str, Any]):
        """Mark a screening session as completed."""
        async with self.lock:
            session = self.sessions.get(session_id)
            if session:
                session.complete(result)
    
    async def error_session(self, session_id: str, error: str):
        """Mark a screening session as errored."""
        async with self.lock:
            session = self.sessions.get(session_id)
            if session:
                session.set_error(error)
    
    async def list_sessions(self) -> Dict[str, ScreeningSession]:
        """Get all active sessions."""
        async with self.lock:
            return dict(self.sessions)
    
    async def cleanup_old_sessions(self, max_age_minutes: int = 60):
        """Remove sessions older than max_age_minutes."""
        async with self.lock:
            now = datetime.now()
            expired = []
            for session_id, session in self.sessions.items():
                age_minutes = (now - session.created_at).total_seconds() / 60
                if age_minutes > max_age_minutes and session.status != "processing":
                    expired.append(session_id)
            
            for session_id in expired:
                del self.sessions[session_id]
            
            return len(expired)


# Global session storage instance
session_storage = SessionStorage()
