"""Lightweight vector storage using SQLite (no external dependencies)."""
import sqlite3
import json
from datetime import datetime
from typing import Optional, List, Dict, Any
import os
from pathlib import Path


class ScreeningVectorStore:
    """Lightweight persistent storage using SQLite."""
    
    def __init__(self, db_path: str = "./screening_data/screenings.db"):
        """Initialize SQLite-based storage."""
        self.db_path = db_path
        
        # Create directory if needed
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Initialize database
        self._init_db()
    
    def _init_db(self):
        """Initialize SQLite database schema."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create screenings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS screenings (
                session_id TEXT PRIMARY KEY,
                candidate_name TEXT,
                resume_name TEXT,
                job_title TEXT,
                status TEXT,
                created_at TEXT,
                completed_at TEXT,
                score REAL,
                total_entries INTEGER,
                stored_at TEXT,
                candidate_embedding TEXT,
                job_embedding TEXT
            )
        ''')
        
        # Create entries table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS entries (
                id TEXT PRIMARY KEY,
                session_id TEXT,
                memory_type TEXT,
                agent_id TEXT,
                content TEXT,
                created_at TEXT,
                entry_id TEXT,
                keywords TEXT,
                metadata TEXT,
                embedding TEXT,
                FOREIGN KEY(session_id) REFERENCES screenings(session_id)
            )
        ''')
        
        # Create indices for faster search
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_session_id ON entries(session_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_memory_type ON entries(memory_type)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_agent_id ON entries(agent_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_content ON entries(content)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_screening_id ON screenings(session_id)')
        
        conn.commit()
        conn.close()
    
    def save_screening(self, session_id: str, memory_export: dict) -> bool:
        """Save complete screening data to database.
        
        Args:
            session_id: Unique screening session ID
            memory_export: Complete memory export from the screening
            
        Returns:
            True if successful, False otherwise
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            session_info = memory_export.get("session_info", {})
            memory_by_type = memory_export.get("memory_by_type", {})
            
            # Count total entries
            total_entries = sum(len(memory_by_type.get(key, [])) for key in memory_by_type)
            
            # Insert screening record
            cursor.execute('''
                INSERT OR REPLACE INTO screenings 
                (session_id, candidate_name, resume_name, job_title, status, 
                 created_at, completed_at, total_entries, stored_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                session_id,
                session_info.get("candidate_name", ""),
                session_info.get("resume_name", ""),
                "",  # job_title
                session_info.get("status", ""),
                session_info.get("created_at", ""),
                session_info.get("completed_at", ""),
                total_entries,
                datetime.utcnow().isoformat()
            ))
            
            # Insert all memory entries
            entry_counter = 0
            for memory_type, entries in memory_by_type.items():
                for idx, entry in enumerate(entries):
                    doc_id = f"{session_id}_{memory_type}_{idx}"
                    content = entry.get("content", {})
                    
                    if isinstance(content, dict):
                        content_str = json.dumps(content)
                    else:
                        content_str = str(content)
                    
                    keywords = json.dumps(entry.get("keywords", []))
                    metadata = json.dumps(entry.get("metadata", {}))
                    
                    cursor.execute('''
                        INSERT OR REPLACE INTO entries
                        (id, session_id, memory_type, agent_id, content, 
                         created_at, entry_id, keywords, metadata)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        doc_id,
                        session_id,
                        memory_type,
                        entry.get("agent_id", "unknown"),
                        content_str,
                        entry.get("created_at", ""),
                        entry.get("id", ""),
                        keywords,
                        metadata
                    ))
                    
                    entry_counter += 1
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            print(f"Error saving screening to database: {e}")
            return False
    
    def search_screenings(self, query: str, n_results: int = 10, session_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Search across screening data.
        
        Args:
            query: Search query string
            n_results: Number of results to return
            session_id: Optional - search within specific session
            
        Returns:
            List of matching results with metadata
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            query_lower = query.lower()
            results = []
            
            if session_id:
                # Search within specific session
                cursor.execute('''
                    SELECT id, session_id, memory_type, agent_id, content, created_at, entry_id
                    FROM entries
                    WHERE session_id = ? AND (
                        LOWER(content) LIKE ? OR 
                        LOWER(agent_id) LIKE ? OR
                        LOWER(memory_type) LIKE ?
                    )
                    LIMIT ?
                ''', (session_id, f'%{query_lower}%', f'%{query_lower}%', f'%{query_lower}%', n_results))
            else:
                # Search across all screenings
                cursor.execute('''
                    SELECT id, session_id, memory_type, agent_id, content, created_at, entry_id
                    FROM entries
                    WHERE (
                        LOWER(content) LIKE ? OR 
                        LOWER(agent_id) LIKE ? OR
                        LOWER(memory_type) LIKE ?
                    )
                    ORDER BY created_at DESC
                    LIMIT ?
                ''', (f'%{query_lower}%', f'%{query_lower}%', f'%{query_lower}%', n_results))
            
            rows = cursor.fetchall()
            
            for row in rows:
                result = {
                    "id": row[0],
                    "session_id": row[1],
                    "memory_type": row[2],
                    "agent_id": row[3],
                    "document": row[4][:200] + "..." if len(row[4]) > 200 else row[4],
                    "full_content": row[4],
                    "created_at": row[5],
                    "entry_id": row[6],
                    "relevance_score": 0.95  # Simplified scoring
                }
                results.append(result)
            
            conn.close()
            return results
            
        except Exception as e:
            print(f"Error searching screenings: {e}")
            return []
    
    def get_screening_data(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve all data for a specific screening session.
        
        Args:
            session_id: The session ID to retrieve
            
        Returns:
            Dictionary with all screening data or None if not found
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get screening info
            cursor.execute('SELECT * FROM screenings WHERE session_id = ?', (session_id,))
            screening_row = cursor.fetchone()
            
            if not screening_row:
                conn.close()
                return None
            
            # Get all entries for this screening
            cursor.execute('''
                SELECT id, session_id, memory_type, agent_id, content, created_at, entry_id, keywords, metadata
                FROM entries
                WHERE session_id = ?
                ORDER BY memory_type, created_at
            ''', (session_id,))
            
            entries_rows = cursor.fetchall()
            
            # Organize by memory type
            organized = {
                "session_id": session_id,
                "retrieved_at": datetime.utcnow().isoformat(),
                "entries_by_type": {
                    "semantic": [],
                    "episodic": [],
                    "taxonomic": [],
                    "procedural": [],
                    "short_term": []
                },
                "metadata": {
                    "candidate_name": screening_row[1],
                    "resume_name": screening_row[2],
                    "status": screening_row[4],
                    "created_at": screening_row[5],
                    "completed_at": screening_row[6],
                    "total_entries": screening_row[8]
                }
            }
            
            for row in entries_rows:
                memory_type = row[2]
                entry_data = {
                    "id": row[0],
                    "document": row[4],
                    "agent_id": row[3],
                    "created_at": row[5],
                    "keywords": json.loads(row[7]) if row[7] else [],
                    "metadata": json.loads(row[8]) if row[8] else {}
                }
                
                if memory_type in organized["entries_by_type"]:
                    organized["entries_by_type"][memory_type].append(entry_data)
            
            conn.close()
            return organized
            
        except Exception as e:
            print(f"Error retrieving screening data: {e}")
            return None
    
    def list_screenings(self) -> List[Dict[str, Any]]:
        """List all stored screening sessions.
        
        Returns:
            List of screening session info
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT session_id, candidate_name, resume_name, status, 
                       created_at, completed_at, total_entries, stored_at
                FROM screenings
                ORDER BY created_at DESC
            ''')
            
            rows = cursor.fetchall()
            screenings = []
            
            for row in rows:
                screening_info = {
                    "session_id": row[0],
                    "candidate_name": row[1],
                    "resume_name": row[2],
                    "status": row[3],
                    "created_at": row[4],
                    "completed_at": row[5],
                    "total_entries": row[6],
                    "stored_at": row[7]
                }
                screenings.append(screening_info)
            
            conn.close()
            return screenings
            
        except Exception as e:
            print(f"Error listing screenings: {e}")
            return []
    
    def save_embeddings(self, session_id: str, embeddings_data: dict) -> bool:
        """Save embeddings for a screening session.
        
        Args:
            session_id: Session ID
            embeddings_data: Dict with candidate_embedding and job_embedding
            
        Returns:
            True if successful
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            candidate_emb = json.dumps(embeddings_data.get("candidate_embedding")) if embeddings_data.get("candidate_embedding") else None
            job_emb = json.dumps(embeddings_data.get("job_embedding")) if embeddings_data.get("job_embedding") else None
            
            cursor.execute('''
                UPDATE screenings
                SET candidate_embedding = ?, job_embedding = ?
                WHERE session_id = ?
            ''', (candidate_emb, job_emb, session_id))
            
            conn.commit()
            conn.close()
            
            return cursor.rowcount > 0
            
        except Exception as e:
            print(f"Error saving embeddings: {e}")
            return False
    
    def save_entry_embedding(self, entry_id: str, embedding: List[float]) -> bool:
        """Save embedding for a specific entry.
        
        Args:
            entry_id: Entry ID
            embedding: Embedding vector
            
        Returns:
            True if successful
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            emb_json = json.dumps(embedding) if embedding else None
            
            cursor.execute('''
                UPDATE entries
                SET embedding = ?
                WHERE id = ?
            ''', (emb_json, entry_id))
            
            conn.commit()
            conn.close()
            
            return cursor.rowcount > 0
            
        except Exception as e:
            print(f"Error saving entry embedding: {e}")
            return False
    
    def find_similar_entries(
        self,
        query_embedding: List[float],
        session_id: Optional[str] = None,
        memory_type: Optional[str] = None,
        threshold: float = 0.6,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Find entries similar to query embedding.
        
        Args:
            query_embedding: Query vector
            session_id: Optional - search within session
            memory_type: Optional - search within memory type
            threshold: Minimum similarity (0-1)
            limit: Max results
            
        Returns:
            Sorted list of similar entries
        """
        try:
            from app.memory.embeddings import VectorSearch
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Build query
            query = '''
                SELECT id, session_id, memory_type, agent_id, content, embedding
                FROM entries
                WHERE embedding IS NOT NULL
            '''
            params = []
            
            if session_id:
                query += ' AND session_id = ?'
                params.append(session_id)
            
            if memory_type:
                query += ' AND memory_type = ?'
                params.append(memory_type)
            
            query += ' LIMIT ?'
            params.append(limit * 10)  # Get extra for filtering
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            conn.close()
            
            # Calculate similarities
            results = []
            for row in rows:
                try:
                    stored_embedding = json.loads(row[5])
                    similarity = VectorSearch.cosine_similarity(query_embedding, stored_embedding)
                    
                    if similarity >= threshold:
                        results.append({
                            "id": row[0],
                            "session_id": row[1],
                            "memory_type": row[2],
                            "agent_id": row[3],
                            "content": row[4][:200] + "..." if len(row[4]) > 200 else row[4],
                            "full_content": row[4],
                            "similarity_score": round(similarity, 4)
                        })
                except:
                    continue
            
            # Sort by similarity
            results.sort(key=lambda x: x["similarity_score"], reverse=True)
            return results[:limit]
            
        except Exception as e:
            print(f"Error finding similar entries: {e}")
            return []
    
    def find_similar_screenings(
        self,
        query_embedding: List[float],
        threshold: float = 0.6,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Find screenings with similar candidate embeddings.
        
        Args:
            query_embedding: Query vector
            threshold: Minimum similarity (0-1)
            limit: Max results
            
        Returns:
            Sorted list of similar screenings
        """
        try:
            from app.memory.embeddings import VectorSearch
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT session_id, candidate_name, resume_name, status, 
                       created_at, candidate_embedding, score
                FROM screenings
                WHERE candidate_embedding IS NOT NULL
                LIMIT ?
            ''', (limit * 10,))
            
            rows = cursor.fetchall()
            conn.close()
            
            # Calculate similarities
            results = []
            for row in rows:
                try:
                    stored_embedding = json.loads(row[5])
                    similarity = VectorSearch.cosine_similarity(query_embedding, stored_embedding)
                    
                    if similarity >= threshold:
                        results.append({
                            "session_id": row[0],
                            "candidate_name": row[1],
                            "resume_name": row[2],
                            "status": row[3],
                            "created_at": row[4],
                            "score": row[6],
                            "similarity_score": round(similarity, 4)
                        })
                except:
                    continue
            
            # Sort by similarity
            results.sort(key=lambda x: x["similarity_score"], reverse=True)
            return results[:limit]
            
        except Exception as e:
            print(f"Error finding similar screenings: {e}")
            return []
    
    def clear_all(self) -> bool:
        """Clear all data from database.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('DELETE FROM entries')
            cursor.execute('DELETE FROM screenings')
            
            conn.commit()
            conn.close()
            
            return True
        except Exception as e:
            print(f"Error clearing database: {e}")
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get database statistics."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT COUNT(*) FROM screenings')
            total_screenings = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM entries')
            total_entries = cursor.fetchone()[0]
            
            cursor.execute('''
                SELECT memory_type, COUNT(*) FROM entries GROUP BY memory_type
            ''')
            entries_by_type = {row[0]: row[1] for row in cursor.fetchall()}
            
            conn.close()
            
            # Get database file size
            db_size = os.path.getsize(self.db_path) if os.path.exists(self.db_path) else 0
            
            return {
                "total_screenings": total_screenings,
                "total_entries": total_entries,
                "entries_by_type": entries_by_type,
                "database_size_mb": round(db_size / (1024 * 1024), 2),
                "database_path": os.path.abspath(self.db_path)
            }
        except Exception as e:
            print(f"Error getting stats: {e}")
            return {}


# Global instance
vector_store: Optional[ScreeningVectorStore] = None


def get_vector_store() -> ScreeningVectorStore:
    """Get or create global vector store instance."""
    global vector_store
    if vector_store is None:
        vector_store = ScreeningVectorStore()
    return vector_store

