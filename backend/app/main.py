"""FastAPI application main file."""
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import os
import uuid
import asyncio
import json
from datetime import datetime

from app.config import settings
from app.agents import get_orchestrator
from app.memory import memory_manager, MemoryType
from app.memory.session_manager import ScreeningSessionManager
from app.memory.chroma_store import get_vector_store
from app.memory.embeddings import get_embedder, embed_text, embed_texts
from app.utils import ResumeParser
from app.models import MemoryRecord
from app.session_storage import session_storage


# Global state
class AppState:
    """Application state."""
    orchestrator = None
    session_manager = None
    vector_store = None
    embedder = None


app_state = AppState()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context."""
    # Startup
    app_state.orchestrator = get_orchestrator()
    app_state.session_manager = ScreeningSessionManager()
    app_state.embedder = get_embedder()
    print("[+] Orchestrator initialized")
    print("[+] Session Manager initialized")
    if app_state.embedder:
        print("[+] Vector Embedder initialized")
    else:
        print("[!] Vector Embedder not available")
    print(f"[+] LLM Provider: {settings.llm_provider}")
    print(f"[+] Model: {settings.openai_model}")
    
    yield
    
    # Shutdown
    print("[+] Application shutting down")


# Create FastAPI app
app = FastAPI(
    title="Agentic AI Resume Screening Platform",
    description="Multi-agent orchestration for resume screening",
    version="1.0.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "llm_provider": settings.llm_provider,
        "model": settings.openai_model,
        "api_running": True,
    }


# Screening endpoints

async def _run_screening_workflow(
    session_id: str,
    job_id: str,
    resume_text: str,
    job_description: str,
    resume_name: str,
):
    """Background task to run screening workflow."""
    try:
        session_manager = app_state.session_manager
        orchestrator = app_state.orchestrator
        
        # Create session
        session = session_manager.create_session(
            session_id=session_id,
            candidate_name="Processing...",
            resume_name=resume_name,
            job_description=job_description,
        )
        
        # Capture memory state BEFORE screening
        memory_before = {
            "episodic_ids": set(e.id for e in memory_manager.episodic.entries),
            "semantic_ids": set(e.id for e in memory_manager.semantic.entries),
            "taxonomic_ids": set(e.id for e in memory_manager.taxonomic.entries),
            "procedural_ids": set(e.id for e in memory_manager.procedural.entries),
            "short_term_ids": set(e.id for e in memory_manager.short_term.entries),
        }
        
        # Update session storage with stage 1
        await session_storage.update_stage(session_id, "Resume Parsing", {"status": "in_progress"})
        
        # Run screening workflow
        result = await orchestrator._run(
            resume_text=resume_text,
            job_description=job_description,
        )
        
        # Update session storage with workflow completion
        await session_storage.update_stage(session_id, "Screening Complete", {"status": "completed"})
        
        # Link memory entries created during this screening to the session
        new_episodic = set(e.id for e in memory_manager.episodic.entries) - memory_before["episodic_ids"]
        for entry_id in new_episodic:
            session.episodic_entries.append(entry_id)
        
        new_semantic = set(e.id for e in memory_manager.semantic.entries) - memory_before["semantic_ids"]
        for entry_id in new_semantic:
            session.semantic_entries.append(entry_id)
        
        new_taxonomic = set(e.id for e in memory_manager.taxonomic.entries) - memory_before["taxonomic_ids"]
        for entry_id in new_taxonomic:
            session.taxonomic_entries.append(entry_id)
        
        new_procedural = set(e.id for e in memory_manager.procedural.entries) - memory_before["procedural_ids"]
        for entry_id in new_procedural:
            session.procedural_entries.append(entry_id)
        
        new_short_term = set(e.id for e in memory_manager.short_term.entries) - memory_before["short_term_ids"]
        for entry_id in new_short_term:
            session.short_term_entries.append(entry_id)
        
        # Update session with candidate name from result
        if result.get("candidate_name"):
            session.candidate_name = result["candidate_name"]
        
        # Add score and recommendation to session
        if result.get("screening"):
            screening_result = result["screening"]
            if isinstance(screening_result, dict):
                session.score = screening_result.get("match_percentage", screening_result.get("score"))
                session.recommendation = screening_result.get("recommendation")
        
        # Mark session as completed in storage
        await session_storage.complete_session(session_id, result)
        
        # Mark session as completed
        session.status = "completed"
        session.completed_at = datetime.now()
        
        # Save with complete memory content
        session_manager._save_session_with_memory(session, memory_manager)
        
        # Export memory and save to vector store (SQLite-based)
        try:
            # Get complete memory export
            memory_export = {
                "session_id": session_id,
                "export_timestamp": datetime.utcnow().isoformat(),
                "session_info": {
                    "candidate_name": session.candidate_name,
                    "resume_name": session.resume_name,
                    "job_description": session.job_description,
                    "status": session.status,
                    "created_at": session.created_at.isoformat() if session.created_at else None,
                    "completed_at": session.completed_at.isoformat() if session.completed_at else None,
                },
                "memory_by_type": {
                    "short_term": memory_manager.get_memory(MemoryType.SHORT_TERM),
                    "semantic": memory_manager.get_memory(MemoryType.SEMANTIC),
                    "episodic": memory_manager.get_memory(MemoryType.EPISODIC),
                    "taxonomic": memory_manager.get_memory(MemoryType.TAXONOMIC),
                    "procedural": memory_manager.get_memory(MemoryType.PROCEDURAL),
                },
            }
            
            # Create embeddings for resume and job description
            embeddings_data = {}
            if app_state.embedder:
                try:
                    candidate_summary = f"{session.candidate_name or ''} {resume_text[:500]}"
                    job_summary = job_description[:500] if job_description else ""
                    
                    candidate_emb = embed_text(candidate_summary)
                    job_emb = embed_text(job_summary)
                    
                    if candidate_emb:
                        embeddings_data["candidate_embedding"] = candidate_emb
                    if job_emb:
                        embeddings_data["job_embedding"] = job_emb
                except Exception as e:
                    print(f"[-] Error creating embeddings: {str(e)}")
            
            # Save to vector store (SQLite-based, no external dependencies)
            vector_store = get_vector_store()
            if vector_store.save_screening(session_id, memory_export):
                print(f"[+] Screening data saved to vector store for session {session_id}")
                
                # Save embeddings if available
                if embeddings_data:
                    if vector_store.save_embeddings(session_id, embeddings_data):
                        print(f"[+] Embeddings saved for session {session_id}")
            else:
                print(f"[-] Failed to save screening data to vector store for session {session_id}")
        except Exception as e:
            print(f"[-] Error saving to vector store: {str(e)}")
        
        print(f"[+] Screening completed for session {session_id}")
        
    except Exception as e:
        print(f"[-] Error in screening workflow for {session_id}: {str(e)}")
        await session_storage.update_stage(session_id, "Error", {"status": "error", "error": str(e)})


# Screening endpoints
@app.post("/api/screen/single")
async def screen_single_resume(
    resume_file: UploadFile = File(...),
    job_description: str = Form(...),
):
    """Screen a single resume against a job description."""
    try:
        # Create a new screening session
        session_id = str(uuid.uuid4())
        job_id = str(uuid.uuid4())
        
        # Create session in storage for live tracking
        await session_storage.create_session(session_id, job_id)
        
        # Read and parse resume immediately
        resume_content = await resume_file.read()
        parser = ResumeParser()
        
        if resume_file.filename.lower().endswith('.pdf'):
            resume_text = parser.extract_text_from_pdf(resume_content)
        elif resume_file.filename.lower().endswith('.txt'):
            resume_text = parser.extract_text_from_txt(resume_content)
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file format. Please upload PDF or TXT files.",
            )
        
        # Return immediately with session ID
        # Start background task to run screening workflow
        asyncio.create_task(
            _run_screening_workflow(
                session_id=session_id,
                job_id=job_id,
                resume_text=resume_text,
                job_description=job_description,
                resume_name=resume_file.filename,
            )
        )
        
        # Return session ID immediately so client can start polling
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "session_id": session_id,
                "job_id": job_id,
                "data": {
                    "status": "processing",
                    "message": "Screening in progress, check status endpoint for updates"
                },
            },
        )
        
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


async def _run_batch_screening_workflow(
    batch_id: str,
    session_configs: list,
):
    """Background task to run batch screening workflow."""
    try:
        session_manager = app_state.session_manager
        orchestrator = app_state.orchestrator
        
        for config in session_configs:
            session_id = config["session_id"]
            resume_text = config["resume_text"]
            job_description = config["job_description"]
            resume_name = config["resume_name"]
            
            # Create session
            session = session_manager.create_session(
                session_id=session_id,
                candidate_name="Processing...",
                resume_name=resume_name,
                job_description=job_description,
            )
            
            # Capture memory state BEFORE screening
            memory_before = {
                "episodic_ids": set(e.id for e in memory_manager.episodic.entries),
                "semantic_ids": set(e.id for e in memory_manager.semantic.entries),
                "taxonomic_ids": set(e.id for e in memory_manager.taxonomic.entries),
                "procedural_ids": set(e.id for e in memory_manager.procedural.entries),
                "short_term_ids": set(e.id for e in memory_manager.short_term.entries),
            }
            
            try:
                # Run screening
                result = await orchestrator._run(
                    resume_text=resume_text,
                    job_description=job_description,
                )
                
                # Link memory entries
                new_episodic = set(e.id for e in memory_manager.episodic.entries) - memory_before["episodic_ids"]
                for entry_id in new_episodic:
                    session.episodic_entries.append(entry_id)
                
                new_semantic = set(e.id for e in memory_manager.semantic.entries) - memory_before["semantic_ids"]
                for entry_id in new_semantic:
                    session.semantic_entries.append(entry_id)
                
                new_taxonomic = set(e.id for e in memory_manager.taxonomic.entries) - memory_before["taxonomic_ids"]
                for entry_id in new_taxonomic:
                    session.taxonomic_entries.append(entry_id)
                
                new_procedural = set(e.id for e in memory_manager.procedural.entries) - memory_before["procedural_ids"]
                for entry_id in new_procedural:
                    session.procedural_entries.append(entry_id)
                
                new_short_term = set(e.id for e in memory_manager.short_term.entries) - memory_before["short_term_ids"]
                for entry_id in new_short_term:
                    session.short_term_entries.append(entry_id)
                
                # Update session
                if result.get("candidate_name"):
                    session.candidate_name = result["candidate_name"]
                
                if result.get("screening"):
                    screening_result = result["screening"]
                    if isinstance(screening_result, dict):
                        session.score = screening_result.get("match_percentage", screening_result.get("score"))
                        session.recommendation = screening_result.get("recommendation")
                
                session.status = "completed"
                session.completed_at = datetime.now()
                
            except Exception as e:
                session.status = "failed"
                session.completed_at = datetime.now()
                print(f"[-] Error screening {session_id}: {str(e)}")
            
            session_manager._save_session(session)
        
        print(f"[+] Batch screening completed for batch {batch_id}")
        
    except Exception as e:
        print(f"[-] Error in batch screening workflow for {batch_id}: {str(e)}")



@app.post("/api/screen/batch")
async def screen_batch_resumes(
    resume_files: list[UploadFile] = File(...),
    job_description: str = Form(...),
):
    """Screen multiple resumes against a job description."""
    try:
        parser = ResumeParser()
        batch_id = str(uuid.uuid4())
        session_configs = []
        session_data = []
        
        # Extract text from all resumes
        for resume_file in resume_files:
            content = await resume_file.read()
            
            if resume_file.filename.lower().endswith('.pdf'):
                text = parser.extract_text_from_pdf(content)
            elif resume_file.filename.lower().endswith('.txt'):
                text = parser.extract_text_from_txt(content)
            else:
                raise HTTPException(
                    status_code=400,
                    detail=f"Unsupported file format: {resume_file.filename}",
                )
            
            session_id = str(uuid.uuid4())
            session_configs.append({
                "session_id": session_id,
                "resume_text": text,
                "job_description": job_description,
                "resume_name": resume_file.filename,
            })
            
            session_data.append({
                "session_id": session_id,
                "resume_name": resume_file.filename,
            })
        
        # Start background task to run batch screening
        asyncio.create_task(
            _run_batch_screening_workflow(
                batch_id=batch_id,
                session_configs=session_configs,
            )
        )
        
        # Return immediately with session IDs
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "batch_id": batch_id,
                "total_resumes": len(resume_files),
                "sessions": session_data,
                "data": {
                    "status": "processing",
                    "message": "Batch screening in progress, check status endpoint for updates"
                },
            },
        )
        
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


# Memory endpoints

@app.get("/api/memory/activity/logs")
async def get_memory_activity_logs(limit: int = 100):
    """Get memory activity logs."""
    try:
        logs = memory_manager.get_activity_log(limit)
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "total_logs": len(logs),
                "data": logs,
            },
        )
        
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.get("/api/memory/entries/by-ids")
async def get_memory_entries_by_ids(memory_type: str, entry_ids: str):
    """Get specific memory entries by their IDs."""
    try:
        # Validate memory type
        try:
            mem_type = MemoryType(memory_type)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid memory type. Must be one of: {', '.join([t.value for t in MemoryType])}",
            )
        
        # Parse entry IDs (comma-separated)
        ids = [id.strip() for id in entry_ids.split(',') if id.strip()]
        
        if not ids:
            return JSONResponse(
                status_code=200,
                content={
                    "success": True,
                    "memory_type": memory_type,
                    "total_entries": 0,
                    "data": [],
                },
            )
        
        # Get all entries of this type
        all_entries = memory_manager.get_memory(mem_type)
        
        # Filter to only requested IDs
        requested_entries = [e for e in all_entries if e.get('id') in ids]
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "memory_type": memory_type,
                "total_entries": len(requested_entries),
                "data": requested_entries,
            },
        )
        
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.get("/api/memory/entry/{entry_id}")
async def get_memory_entry(entry_id: str):
    """Get a specific memory entry by ID from any memory type."""
    try:
        # Search in all memory types
        all_entries = []
        for mem_type in MemoryType:
            all_entries.extend(memory_manager.get_memory(mem_type))
        
        # Find the entry
        for entry in all_entries:
            if entry.get('id') == entry_id:
                return JSONResponse(
                    status_code=200,
                    content={
                        "success": True,
                        "entry": entry,
                    },
                )
        
        # Not found
        raise HTTPException(
            status_code=404,
            detail=f"Memory entry '{entry_id}' not found",
        )
        
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.get("/api/screening/complete/{session_id}")
async def get_complete_screening(session_id: str):
    """Get complete screening data with all memory entries expanded."""
    try:
        # Get the session
        session = app_state.session_manager.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail=f"Session '{session_id}' not found")
        
        # Get all memory entries
        all_entries = {}
        for mem_type in MemoryType:
            all_entries[mem_type.value] = {entry['id']: entry for entry in memory_manager.get_memory(mem_type)}
        
        # Build complete response with expanded entries
        response_data = {
            "session_id": session.session_id,
            "candidate_name": session.candidate_name,
            "resume_name": session.resume_name,
            "job_description": session.job_description,
            "status": session.status,
            "score": session.score,
            "recommendation": session.recommendation,
            "created_at": session.created_at.isoformat() if session.created_at else None,
            "completed_at": session.completed_at.isoformat() if session.completed_at else None,
            "evaluation_details": session.evaluation_details,
            "memory_entries": {
                "episodic": [],
                "semantic": [],
                "taxonomic": [],
                "procedural": [],
                "short_term": [],
            }
        }
        
        # Expand each memory type
        for entry_type in ["episodic", "semantic", "taxonomic", "procedural", "short_term"]:
            entry_ids = getattr(session, f"{entry_type}_entries", [])
            for entry_id in entry_ids:
                if entry_id in all_entries.get(entry_type, {}):
                    response_data["memory_entries"][entry_type].append(
                        all_entries[entry_type][entry_id]
                    )
                else:
                    # Entry not in memory, add placeholder
                    response_data["memory_entries"][entry_type].append({
                        "id": entry_id,
                        "note": "Entry not found in memory (may have been cleared)"
                    })
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "data": response_data,
            },
        )
        
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )



@app.get("/api/memory/{memory_type}/search")
async def search_memory(memory_type: str, query: str):
    """Search within a memory type."""
    try:
        # Validate memory type
        try:
            mem_type = MemoryType(memory_type)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid memory type. Must be one of: {', '.join([t.value for t in MemoryType])}",
            )
        
        results = memory_manager.search(mem_type, query)
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "memory_type": memory_type,
                "query": query,
                "total_results": len(results),
                "data": results,
            },
        )
        
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.get("/api/memory/{memory_type}")
async def get_memory(memory_type: str):
    """Get all entries from a specific memory type."""
    try:
        # Validate memory type
        try:
            mem_type = MemoryType(memory_type)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid memory type. Must be one of: {', '.join([t.value for t in MemoryType])}",
            )
        
        entries = memory_manager.get_memory(mem_type)
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "memory_type": memory_type,
                "total_entries": len(entries),
                "data": entries,
            },
        )
        
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.get("/api/memory/exports/list")
async def list_memory_exports():
    """List all exported memory files."""
    try:
        export_dir = "memory_exports"
        if not os.path.exists(export_dir):
            return JSONResponse(
                status_code=200,
                content={
                    "success": True,
                    "exports": [],
                },
            )
        
        exports = []
        for filename in os.listdir(export_dir):
            if filename.endswith("_memory_export.json"):
                filepath = os.path.join(export_dir, filename)
                file_size = os.path.getsize(filepath)
                created_time = os.path.getctime(filepath)
                
                exports.append({
                    "filename": filename,
                    "session_id": filename.replace("_memory_export.json", ""),
                    "size": file_size,
                    "created_at": datetime.fromtimestamp(created_time).isoformat(),
                })
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "total_exports": len(exports),
                "exports": sorted(exports, key=lambda x: x["created_at"], reverse=True),
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.get("/api/memory/export")
async def export_all_memory():
    """Export complete memory state (all types with all entries)."""
    try:
        complete_memory = {
            "export_timestamp": datetime.utcnow().isoformat(),
            "memory_snapshot": {
                "short_term": memory_manager.get_memory(MemoryType.SHORT_TERM),
                "semantic": memory_manager.get_memory(MemoryType.SEMANTIC),
                "episodic": memory_manager.get_memory(MemoryType.EPISODIC),
                "taxonomic": memory_manager.get_memory(MemoryType.TAXONOMIC),
                "procedural": memory_manager.get_memory(MemoryType.PROCEDURAL),
            },
            "activity_log": memory_manager.get_activity_log(limit=1000),
            "memory_counts": {
                "short_term": len(memory_manager.short_term.entries),
                "semantic": len(memory_manager.semantic.entries),
                "episodic": len(memory_manager.episodic.entries),
                "taxonomic": len(memory_manager.taxonomic.entries),
                "procedural": len(memory_manager.procedural.entries),
            },
            "memory_limits": {
                "short_term": memory_manager.short_term.max_entries,
                "semantic": memory_manager.semantic.max_entries,
                "episodic": memory_manager.episodic.max_entries,
                "taxonomic": memory_manager.taxonomic.max_entries,
                "procedural": memory_manager.procedural.max_entries,
            },
        }
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "data": complete_memory,
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.get("/api/sessions/{session_id}/memory-export")
async def export_session_memory(session_id: str):
    """Export memory entries for a specific session."""
    try:
        session = app_state.session_manager.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
        
        # Get all memory entries for this session
        session_memory = {
            "session_id": session_id,
            "export_timestamp": datetime.utcnow().isoformat(),
            "session_info": {
                "candidate_name": session.candidate_name,
                "resume_name": session.resume_name,
                "job_description": session.job_description,
                "status": session.status,
                "created_at": session.created_at.isoformat() if session.created_at else None,
                "completed_at": session.completed_at.isoformat() if session.completed_at else None,
            },
            "memory_by_type": {
                "short_term": [],
                "semantic": [],
                "episodic": [],
                "taxonomic": [],
                "procedural": [],
            },
        }
        
        # Fetch entries for each memory type
        if session.short_term_entries:
            all_short_term = memory_manager.get_memory(MemoryType.SHORT_TERM)
            session_memory["memory_by_type"]["short_term"] = [
                e for e in all_short_term if e.get("id") in session.short_term_entries
            ]
        
        if session.semantic_entries:
            all_semantic = memory_manager.get_memory(MemoryType.SEMANTIC)
            session_memory["memory_by_type"]["semantic"] = [
                e for e in all_semantic if e.get("id") in session.semantic_entries
            ]
        
        if session.episodic_entries:
            all_episodic = memory_manager.get_memory(MemoryType.EPISODIC)
            session_memory["memory_by_type"]["episodic"] = [
                e for e in all_episodic if e.get("id") in session.episodic_entries
            ]
        
        if session.taxonomic_entries:
            all_taxonomic = memory_manager.get_memory(MemoryType.TAXONOMIC)
            session_memory["memory_by_type"]["taxonomic"] = [
                e for e in all_taxonomic if e.get("id") in session.taxonomic_entries
            ]
        
        if session.procedural_entries:
            all_procedural = memory_manager.get_memory(MemoryType.PROCEDURAL)
            session_memory["memory_by_type"]["procedural"] = [
                e for e in all_procedural if e.get("id") in session.procedural_entries
            ]
        
        # Save to file
        export_dir = "memory_exports"
        os.makedirs(export_dir, exist_ok=True)
        export_file = os.path.join(export_dir, f"{session_id}_memory_export.json")
        
        with open(export_file, 'w') as f:
            import json
            json.dump(session_memory, f, indent=2)
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "message": f"Memory exported successfully",
                "export_file": export_file,
                "data": session_memory,
            },
        )
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.delete("/api/memory/clear")
async def clear_all_memory():
    """Clear all memory, sessions, and activity logs."""
    try:
        # Clear all memory types
        memory_manager.clear_all()
        
        # Clear all sessions
        if app_state.session_manager:
            app_state.session_manager.clear_all()
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "message": "All memory, sessions, and activity logs cleared",
            },
        )
        
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


# Vector database storage endpoints (SQLite-based, lightweight)

@app.get("/api/vector-store/screenings/list")
async def list_vector_store_screenings():
    """List all screening sessions stored in vector database."""
    try:
        vector_store = get_vector_store()
        screenings = vector_store.list_screenings()
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "total_screenings": len(screenings),
                "screenings": screenings,
                "storage_location": os.path.abspath("./screening_data/screenings.db"),
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.get("/api/vector-store/screenings/{session_id}")
async def get_vector_store_screening(session_id: str):
    """Retrieve complete screening data from vector database."""
    try:
        vector_store = get_vector_store()
        screening_data = vector_store.get_screening_data(session_id)
        
        if not screening_data:
            return JSONResponse(
                status_code=404,
                content={
                    "success": False,
                    "error": f"Screening {session_id} not found in vector store",
                },
            )
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "data": screening_data,
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.post("/api/vector-store/search")
async def search_vector_store(query: str, session_id: str = None, n_results: int = 10):
    """Search across screenings in vector database.
    
    Query parameters:
        query: Search string (e.g., "Python", "5 years experience", "machine learning")
        session_id: Optional - search within specific session
        n_results: Number of results to return (default: 10, max: 100)
    """
    try:
        if not query or len(query.strip()) == 0:
            return JSONResponse(
                status_code=400,
                content={
                    "success": False,
                    "error": "Query parameter cannot be empty",
                },
            )
        
        vector_store = get_vector_store()
        results = vector_store.search_screenings(
            query=query,
            n_results=min(n_results, 100),
            session_id=session_id
        )
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "query": query,
                "session_id": session_id,
                "total_results": len(results),
                "results": results,
                "search_tips": {
                    "example_queries": [
                        "Python developer",
                        "5 years Java experience",
                        "machine learning expertise",
                        "database design",
                        "cloud architecture",
                    ]
                },
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.delete("/api/vector-store/screenings/{session_id}")
async def delete_vector_store_screening(session_id: str):
    """Delete a screening from vector database."""
    try:
        vector_store = get_vector_store()
        success = vector_store.delete_screening(session_id)
        
        if not success:
            return JSONResponse(
                status_code=404,
                content={
                    "success": False,
                    "error": f"Screening {session_id} not found in vector store",
                },
            )
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "message": f"Screening {session_id} deleted from vector store",
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.delete("/api/vector-store/clear-all")
async def clear_vector_store():
    """Clear all data from vector database."""
    try:
        vector_store = get_vector_store()
        success = vector_store.clear_all()
        
        if not success:
            return JSONResponse(
                status_code=500,
                content={
                    "success": False,
                    "error": "Failed to clear vector store",
                },
            )
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "message": "All vector store data cleared",
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.get("/api/vector-store/status")
async def vector_store_status():
    """Get vector database status and information."""
    try:
        vector_store = get_vector_store()
        stats = vector_store.get_stats()
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "vector_store_status": {
                    "initialized": True,
                    "type": "SQLite-based Vector Store (lightweight, no external dependencies)",
                    **stats,
                },
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


# Chroma vector database endpoints (DEPRECATED - use vector-store instead)

@app.get("/api/chroma/screenings/list")
async def list_chroma_screenings():
    """List all screening sessions stored in Chroma."""
    try:
        vector_store = get_vector_store()
        screenings = vector_store.list_screenings()
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "total_screenings": len(screenings),
                "screenings": screenings,
                "chroma_data_location": os.path.abspath("./screening_data/screenings.db"),
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.get("/api/chroma/screenings/{session_id}")
async def get_chroma_screening(session_id: str):
    """Retrieve complete screening data from Chroma."""
    try:
        vector_store = get_vector_store()
        screening_data = vector_store.get_screening_data(session_id)
        
        if not screening_data:
            return JSONResponse(
                status_code=404,
                content={
                    "success": False,
                    "error": f"Screening {session_id} not found in Chroma",
                },
            )
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "data": screening_data,
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.post("/api/chroma/search")
async def search_chroma(query: str, session_id: str = None, n_results: int = 10):
    """Search across screenings in Chroma.
    
    Query parameters:
        query: Search string (e.g., "Python", "5 years experience", "machine learning")
        session_id: Optional - search within specific session
        n_results: Number of results to return (default: 10, max: 100)
    """
    try:
        if not query or len(query.strip()) == 0:
            return JSONResponse(
                status_code=400,
                content={
                    "success": False,
                    "error": "Query parameter cannot be empty",
                },
            )
        
        vector_store = get_vector_store()
        results = vector_store.search_screenings(
            query=query,
            n_results=min(n_results, 100),
            session_id=session_id
        )
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "query": query,
                "session_id": session_id,
                "total_results": len(results),
                "results": results,
                "search_tips": {
                    "example_queries": [
                        "Python developer",
                        "5 years Java experience",
                        "machine learning expertise",
                        "database design",
                        "cloud architecture",
                    ]
                },
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.delete("/api/chroma/screenings/{session_id}")
async def delete_chroma_screening(session_id: str):
    """Delete a screening from Chroma."""
    try:
        vector_store = get_vector_store()
        success = vector_store.delete_screening(session_id)
        
        if not success:
            return JSONResponse(
                status_code=404,
                content={
                    "success": False,
                    "error": f"Screening {session_id} not found in Chroma",
                },
            )
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "message": f"Screening {session_id} deleted from Chroma",
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.delete("/api/chroma/clear-all")
async def clear_chroma():
    """Clear all data from Chroma."""
    try:
        vector_store = get_vector_store()
        success = vector_store.clear_all()
        
        if not success:
            return JSONResponse(
                status_code=500,
                content={
                    "success": False,
                    "error": "Failed to clear Chroma",
                },
            )
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "message": "All Chroma data cleared",
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.get("/api/chroma/status")
async def chroma_status():
    """Get Chroma database status and information."""
    try:
        vector_store = get_vector_store()
        stats = vector_store.get_stats()
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "chroma_status": {
                    "initialized": True,
                    "type": "SQLite-based Vector Store",
                    **stats,
                },
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


# Screening Session endpoints
@app.get("/api/sessions")
async def get_all_screening_sessions(limit: int = 50):
    """Get all screening sessions with summaries."""
    try:
        session_manager = app_state.session_manager
        summaries = session_manager.get_sessions_summary(limit)
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "total_sessions": len(summaries),
                "data": [s.to_dict() for s in summaries],
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.get("/api/sessions/{session_id}")
async def get_screening_session(session_id: str):
    """Get a specific screening session."""
    try:
        session_manager = app_state.session_manager
        session = session_manager.get_session(session_id)
        
        if not session:
            raise HTTPException(
                status_code=404,
                detail=f"Session {session_id} not found",
            )
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "data": session.to_dict(),
            },
        )
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.get("/api/sessions/candidate/{candidate_name}")
async def get_candidate_screening_history(candidate_name: str):
    """Get all screening sessions for a specific candidate."""
    try:
        session_manager = app_state.session_manager
        sessions = session_manager.get_candidate_history(candidate_name)
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "candidate": candidate_name,
                "total_screenings": len(sessions),
                "data": [s.to_dict() for s in sessions],
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.get("/api/sessions/statistics")
async def get_screening_statistics():
    """Get screening statistics."""
    try:
        session_manager = app_state.session_manager
        stats = session_manager.get_statistics()
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "data": stats,
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


# Agent information endpoints
@app.get("/api/agents")
async def get_agents_info():
    """Get information about all agents."""
    try:
        agents = [
            {
                "id": "orchestrator-agent",
                "name": "Orchestrator Agent",
                "description": "Coordinates all agents in the screening workflow",
                "role": "Orchestrate multi-agent workflow",
            },
            {
                "id": "job-analysis-agent",
                "name": "Job Analysis Agent",
                "description": "Analyzes job descriptions and extracts key requirements",
                "role": "Analyze job descriptions",
            },
            {
                "id": "resume-parsing-agent",
                "name": "Resume Parsing Agent",
                "description": "Extracts structured information from resumes",
                "role": "Parse and extract resume data",
            },
            {
                "id": "screening-agent",
                "name": "Screening Agent",
                "description": "Screens resumes against job requirements",
                "role": "Screen and match candidates",
            },
            {
                "id": "evaluation-agent",
                "name": "Evaluation Agent",
                "description": "Provides detailed candidate evaluation and final scoring",
                "role": "Evaluate and score candidates",
            },
        ]
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "total_agents": len(agents),
                "data": agents,
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


# Semantic Search Endpoints (Vector Embedding based)

@app.post("/api/semantic-search/text-to-vector")
async def text_to_vector(text: str):
    """Convert text to vector embedding.
    
    Returns the embedding vector for the given text.
    Can be used to embed job descriptions or candidate profiles for semantic search.
    """
    try:
        if not text or len(text.strip()) == 0:
            return JSONResponse(
                status_code=400,
                content={
                    "success": False,
                    "error": "Text cannot be empty",
                },
            )
        
        embedder = app_state.embedder
        if not embedder:
            return JSONResponse(
                status_code=503,
                content={
                    "success": False,
                    "error": "Vector embedder not available",
                },
            )
        
        embedding = embed_text(text)
        
        if not embedding:
            return JSONResponse(
                status_code=500,
                content={
                    "success": False,
                    "error": "Failed to create embedding",
                },
            )
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "text_length": len(text),
                "text_preview": text[:100] + "..." if len(text) > 100 else text,
                "embedding_dimensions": len(embedding),
                "embedding": embedding,
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.post("/api/semantic-search/find-similar-candidates")
async def find_similar_candidates(
    candidate_text: str,
    threshold: float = 0.6,
    limit: int = 10
):
    """Find candidates with similar profiles using semantic search.
    
    Args:
        candidate_text: Text describing a candidate (resume, profile, skills)
        threshold: Minimum similarity score (0.0-1.0, default 0.6)
        limit: Maximum results to return (default 10)
    
    Returns:
        List of similar screenings sorted by similarity score
    """
    try:
        if not candidate_text or len(candidate_text.strip()) == 0:
            return JSONResponse(
                status_code=400,
                content={
                    "success": False,
                    "error": "Candidate text cannot be empty",
                },
            )
        
        embedder = app_state.embedder
        if not embedder:
            return JSONResponse(
                status_code=503,
                content={
                    "success": False,
                    "error": "Vector embedder not available",
                },
            )
        
        # Create embedding for query
        query_embedding = embed_text(candidate_text)
        if not query_embedding:
            return JSONResponse(
                status_code=500,
                content={
                    "success": False,
                    "error": "Failed to create query embedding",
                },
            )
        
        # Search for similar candidates
        vector_store = get_vector_store()
        results = vector_store.find_similar_screenings(
            query_embedding=query_embedding,
            threshold=max(0.0, min(1.0, threshold)),
            limit=min(limit, 100)
        )
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "query_text_preview": candidate_text[:100] + "..." if len(candidate_text) > 100 else candidate_text,
                "threshold": threshold,
                "total_results": len(results),
                "results": results,
                "search_tips": {
                    "example_queries": [
                        "Senior Python developer with 5+ years experience in cloud architecture",
                        "Full-stack JavaScript engineer experienced in React and Node.js",
                        "Data scientist with machine learning and statistical analysis background",
                    ]
                },
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.post("/api/semantic-search/find-similar-entries")
async def find_similar_entries(
    query_text: str,
    session_id: str = None,
    memory_type: str = None,
    threshold: float = 0.6,
    limit: int = 10
):
    """Find memory entries similar to query text using semantic search.
    
    Args:
        query_text: Text to search for
        session_id: Optional - search within specific session
        memory_type: Optional - search within specific memory type (SHORT_TERM, SEMANTIC, EPISODIC, etc.)
        threshold: Minimum similarity score (0.0-1.0)
        limit: Maximum results
    
    Returns:
        List of similar memory entries with content and similarity scores
    """
    try:
        if not query_text or len(query_text.strip()) == 0:
            return JSONResponse(
                status_code=400,
                content={
                    "success": False,
                    "error": "Query text cannot be empty",
                },
            )
        
        embedder = app_state.embedder
        if not embedder:
            return JSONResponse(
                status_code=503,
                content={
                    "success": False,
                    "error": "Vector embedder not available",
                },
            )
        
        # Create embedding for query
        query_embedding = embed_text(query_text)
        if not query_embedding:
            return JSONResponse(
                status_code=500,
                content={
                    "success": False,
                    "error": "Failed to create query embedding",
                },
            )
        
        # Search for similar entries
        vector_store = get_vector_store()
        results = vector_store.find_similar_entries(
            query_embedding=query_embedding,
            session_id=session_id,
            memory_type=memory_type,
            threshold=max(0.0, min(1.0, threshold)),
            limit=min(limit, 100)
        )
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "query_text": query_text,
                "filters": {
                    "session_id": session_id,
                    "memory_type": memory_type,
                    "threshold": threshold,
                },
                "total_results": len(results),
                "results": results,
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


@app.post("/api/semantic-search/compare-candidates")
async def compare_candidates_semantic(
    candidate_1_text: str,
    candidate_2_text: str
):
    """Compare two candidates using semantic similarity.
    
    Returns how similar their profiles/experiences are (0.0 to 1.0).
    1.0 = identical, 0.0 = completely different
    """
    try:
        if not candidate_1_text or not candidate_2_text:
            return JSONResponse(
                status_code=400,
                content={
                    "success": False,
                    "error": "Both candidate texts are required",
                },
            )
        
        embedder = app_state.embedder
        if not embedder:
            return JSONResponse(
                status_code=503,
                content={
                    "success": False,
                    "error": "Vector embedder not available",
                },
            )
        
        # Create embeddings
        emb1 = embed_text(candidate_1_text)
        emb2 = embed_text(candidate_2_text)
        
        if not emb1 or not emb2:
            return JSONResponse(
                status_code=500,
                content={
                    "success": False,
                    "error": "Failed to create embeddings",
                },
            )
        
        # Calculate similarity
        from app.memory.embeddings import VectorSearch
        similarity = VectorSearch.cosine_similarity(emb1, emb2)
        
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "candidate_1_preview": candidate_1_text[:100] + "..." if len(candidate_1_text) > 100 else candidate_1_text,
                "candidate_2_preview": candidate_2_text[:100] + "..." if len(candidate_2_text) > 100 else candidate_2_text,
                "similarity_score": round(similarity, 4),
                "interpretation": {
                    "0.0-0.2": "Very different profiles",
                    "0.2-0.4": "Somewhat different",
                    "0.4-0.6": "Similar to some degree",
                    "0.6-0.8": "Very similar profiles",
                    "0.8-1.0": "Nearly identical profiles",
                }[
                    "0.0-0.2" if similarity < 0.2 else
                    "0.2-0.4" if similarity < 0.4 else
                    "0.4-0.6" if similarity < 0.6 else
                    "0.6-0.8" if similarity < 0.8 else
                    "0.8-1.0"
                ]
            },
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e),
            },
        )


# Status and tracking endpoints

@app.get("/api/screening/status/{session_id}")
async def get_screening_status(session_id: str):
    """Get the status of a screening session."""
    try:
        session = await session_storage.get_session(session_id)
    
        if not session:
            return JSONResponse(
                status_code=404,
                content={
                    "success": False,
                    "error": f"Session {session_id} not found"
                }
            )
        
        session_dict = session.to_dict()
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "completed": session.status == "completed",
                "status": session.status,
                **session_dict
            }
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e)
            }
        )


@app.get("/api/screening/active-sessions")
async def list_active_sessions():
    """List all active screening sessions."""
    try:
        sessions = await session_storage.list_sessions()
    
        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "total_sessions": len(sessions),
                "data": {sid: s.to_dict() for sid, s in sessions.items()}
            }
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e)
            }
        )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
    )
