"""Memory system for storing and retrieving agent context."""
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Any, Optional
from enum import Enum
from uuid import uuid4
import json


class MemoryType(str, Enum):
    """Types of memory in the system."""
    SHORT_TERM = "short_term"
    SEMANTIC = "semantic"
    EPISODIC = "episodic"
    TAXONOMIC = "taxonomic"
    PROCEDURAL = "procedural"


@dataclass
class MemoryEntry:
    """A single memory entry in the system."""
    id: str = field(default_factory=lambda: str(uuid4()))
    memory_type: MemoryType = MemoryType.SHORT_TERM
    agent_id: str = ""
    content: dict = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    keywords: list[str] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        data = asdict(self)
        data["memory_type"] = self.memory_type.value
        data["created_at"] = self.created_at.isoformat()
        data["updated_at"] = self.updated_at.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: dict) -> "MemoryEntry":
        """Create from dictionary."""
        data = data.copy()
        if isinstance(data.get("memory_type"), str):
            data["memory_type"] = MemoryType(data["memory_type"])
        if isinstance(data.get("created_at"), str):
            data["created_at"] = datetime.fromisoformat(data["created_at"])
        if isinstance(data.get("updated_at"), str):
            data["updated_at"] = datetime.fromisoformat(data["updated_at"])
        return cls(**data)


class ShortTermMemory:
    """Short-term memory for immediate context (current session)."""
    
    def __init__(self, max_entries: int = 100):
        """Initialize short-term memory."""
        self.max_entries = max_entries
        self.entries: list[MemoryEntry] = []
    
    def add(
        self,
        content: dict,
        agent_id: str = "",
        keywords: Optional[list[str]] = None,
        metadata: Optional[dict] = None,
    ) -> MemoryEntry:
        """Add a new entry to short-term memory."""
        entry = MemoryEntry(
            memory_type=MemoryType.SHORT_TERM,
            agent_id=agent_id,
            content=content,
            keywords=keywords or [],
            metadata=metadata or {},
        )
        
        self.entries.append(entry)
        
        # Keep only the most recent entries
        if len(self.entries) > self.max_entries:
            self.entries = self.entries[-self.max_entries:]
        
        return entry
    
    def get_all(self) -> list[MemoryEntry]:
        """Get all entries, most recent first."""
        return list(reversed(self.entries))
    
    def search(self, keyword: str) -> list[MemoryEntry]:
        """Search for entries by keyword."""
        return [
            e for e in self.entries
            if keyword.lower() in " ".join(e.keywords).lower()
            or keyword.lower() in str(e.content).lower()
        ]
    
    def clear(self):
        """Clear all entries."""
        self.entries.clear()


class SemanticMemory:
    """Semantic memory for factual knowledge and concepts."""
    
    def __init__(self, max_entries: int = 500):
        """Initialize semantic memory."""
        self.max_entries = max_entries
        self.entries: list[MemoryEntry] = []
    
    def add(
        self,
        content: dict,
        keywords: Optional[list[str]] = None,
        metadata: Optional[dict] = None,
    ) -> MemoryEntry:
        """Add a semantic fact or concept."""
        entry = MemoryEntry(
            memory_type=MemoryType.SEMANTIC,
            content=content,
            keywords=keywords or [],
            metadata=metadata or {},
        )
        
        self.entries.append(entry)
        if len(self.entries) > self.max_entries:
            self.entries = self.entries[-self.max_entries:]
        
        return entry
    
    def get_all(self) -> list[MemoryEntry]:
        """Get all semantic knowledge."""
        return self.entries.copy()
    
    def search_by_keywords(self, keywords: list[str]) -> list[MemoryEntry]:
        """Search for entries by multiple keywords."""
        results = []
        for entry in self.entries:
            if any(kw.lower() in " ".join(entry.keywords).lower() for kw in keywords):
                results.append(entry)
        return results


class EpisodicMemory:
    """Episodic memory for specific events and experiences."""
    
    def __init__(self, max_entries: int = 1000):
        """Initialize episodic memory."""
        self.max_entries = max_entries
        self.entries: list[MemoryEntry] = []
    
    def add(
        self,
        content: dict,
        agent_id: str = "",
        keywords: Optional[list[str]] = None,
        metadata: Optional[dict] = None,
    ) -> MemoryEntry:
        """Record an episode or event."""
        entry = MemoryEntry(
            memory_type=MemoryType.EPISODIC,
            agent_id=agent_id,
            content=content,
            keywords=keywords or [],
            metadata=metadata or {},
        )
        
        self.entries.append(entry)
        if len(self.entries) > self.max_entries:
            self.entries = self.entries[-self.max_entries:]
        
        return entry
    
    def get_all(self) -> list[MemoryEntry]:
        """Get all episodes, chronologically."""
        return self.entries.copy()
    
    def get_by_agent(self, agent_id: str) -> list[MemoryEntry]:
        """Get episodes for a specific agent."""
        return [e for e in self.entries if e.agent_id == agent_id]


class TaxonomicMemory:
    """Taxonomic memory for classification and hierarchies."""
    
    def __init__(self, max_entries: int = 300):
        """Initialize taxonomic memory."""
        self.max_entries = max_entries
        self.entries: list[MemoryEntry] = []
    
    def add(
        self,
        content: dict,
        keywords: Optional[list[str]] = None,
        metadata: Optional[dict] = None,
    ) -> MemoryEntry:
        """Add a taxonomic entry (category, classification)."""
        entry = MemoryEntry(
            memory_type=MemoryType.TAXONOMIC,
            content=content,
            keywords=keywords or [],
            metadata=metadata or {},
        )
        
        self.entries.append(entry)
        if len(self.entries) > self.max_entries:
            self.entries = self.entries[-self.max_entries:]
        
        return entry
    
    def get_all(self) -> list[MemoryEntry]:
        """Get all taxonomic entries."""
        return self.entries.copy()
    
    def get_category(self, category: str) -> list[MemoryEntry]:
        """Get entries in a specific category."""
        return [e for e in self.entries if e.metadata.get("category") == category]


class ProceduralMemory:
    """Procedural memory for skills, processes, and procedures."""
    
    def __init__(self, max_entries: int = 200):
        """Initialize procedural memory."""
        self.max_entries = max_entries
        self.entries: list[MemoryEntry] = []
    
    def add(
        self,
        content: dict,
        keywords: Optional[list[str]] = None,
        metadata: Optional[dict] = None,
    ) -> MemoryEntry:
        """Add a procedure or skill."""
        entry = MemoryEntry(
            memory_type=MemoryType.PROCEDURAL,
            content=content,
            keywords=keywords or [],
            metadata=metadata or {},
        )
        
        self.entries.append(entry)
        if len(self.entries) > self.max_entries:
            self.entries = self.entries[-self.max_entries:]
        
        return entry
    
    def get_all(self) -> list[MemoryEntry]:
        """Get all procedures."""
        return self.entries.copy()


class CentralMemoryManager:
    """Central manager for all memory types."""
    
    def __init__(self, config: Optional[dict] = None):
        """Initialize the central memory manager."""
        cfg = config or {}
        
        self.short_term = ShortTermMemory(cfg.get("max_short_term_memory", 100))
        self.semantic = SemanticMemory(cfg.get("max_semantic_memory", 500))
        self.episodic = EpisodicMemory(cfg.get("max_episodic_memory", 1000))
        self.taxonomic = TaxonomicMemory(cfg.get("max_taxonomic_memory", 300))
        self.procedural = ProceduralMemory(cfg.get("max_procedural_memory", 200))
        
        self.activity_log: list[dict] = []
    
    def add_to_memory(
        self,
        memory_type: MemoryType,
        content: dict,
        agent_id: str = "",
        keywords: Optional[list[str]] = None,
        metadata: Optional[dict] = None,
    ) -> MemoryEntry:
        """Add an entry to the specified memory type."""
        if memory_type == MemoryType.SHORT_TERM:
            entry = self.short_term.add(content, agent_id, keywords, metadata)
        elif memory_type == MemoryType.SEMANTIC:
            entry = self.semantic.add(content, keywords, metadata)
        elif memory_type == MemoryType.EPISODIC:
            entry = self.episodic.add(content, agent_id, keywords, metadata)
        elif memory_type == MemoryType.TAXONOMIC:
            entry = self.taxonomic.add(content, keywords, metadata)
        elif memory_type == MemoryType.PROCEDURAL:
            entry = self.procedural.add(content, keywords, metadata)
        else:
            raise ValueError(f"Unknown memory type: {memory_type}")
        
        # Log the activity
        self._log_activity("add", memory_type, entry.id, agent_id)
        
        return entry
    
    def get_memory(self, memory_type: MemoryType) -> list[dict]:
        """Get all entries from a specific memory type."""
        if memory_type == MemoryType.SHORT_TERM:
            entries = self.short_term.get_all()
        elif memory_type == MemoryType.SEMANTIC:
            entries = self.semantic.get_all()
        elif memory_type == MemoryType.EPISODIC:
            entries = self.episodic.get_all()
        elif memory_type == MemoryType.TAXONOMIC:
            entries = self.taxonomic.get_all()
        elif memory_type == MemoryType.PROCEDURAL:
            entries = self.procedural.get_all()
        else:
            raise ValueError(f"Unknown memory type: {memory_type}")
        
        return [e.to_dict() for e in entries]
    
    def search(self, memory_type: MemoryType, query: str) -> list[dict]:
        """Search within a memory type."""
        if memory_type == MemoryType.SHORT_TERM:
            results = self.short_term.search(query)
        elif memory_type == MemoryType.SEMANTIC:
            results = self.semantic.search_by_keywords([query])
        elif memory_type == MemoryType.EPISODIC:
            results = [e for e in self.episodic.get_all() if query.lower() in str(e.content).lower()]
        elif memory_type == MemoryType.TAXONOMIC:
            results = [e for e in self.taxonomic.get_all() if query.lower() in str(e.content).lower()]
        elif memory_type == MemoryType.PROCEDURAL:
            results = [e for e in self.procedural.get_all() if query.lower() in str(e.content).lower()]
        else:
            raise ValueError(f"Unknown memory type: {memory_type}")
        
        return [e.to_dict() for e in results]
    
    def _log_activity(self, action: str, memory_type: MemoryType, entry_id: str, agent_id: str = ""):
        """Log memory activity."""
        self.activity_log.append({
            "timestamp": datetime.utcnow().isoformat(),
            "action": action,
            "memory_type": memory_type.value,
            "entry_id": entry_id,
            "agent_id": agent_id,
        })
    
    def get_activity_log(self, limit: int = 100) -> list[dict]:
        """Get the memory activity log."""
        return list(reversed(self.activity_log[-limit:]))
    
    def clear_all(self):
        """Clear all memory."""
        self.short_term.clear()
        self.semantic.entries.clear()
        self.episodic.entries.clear()
        self.taxonomic.entries.clear()
        self.procedural.entries.clear()
        self.activity_log.clear()


# Global memory manager instance
memory_manager = CentralMemoryManager()
