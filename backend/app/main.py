"""FastAPI application main file."""
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import os
import uuid
import asyncio
from datetime import datetime

from app.config import settings
from app.agents import get_orchestrator
from app.memory import memory_manager, MemoryType
from app.memory.session_manager import ScreeningSessionManager
from app.utils import ResumeParser
from app.models import MemoryRecord
from app.session_storage import session_storage


# Global state
class AppState:
    """Application state."""
    orchestrator = None
    session_manager = None


app_state = AppState()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context."""
    # Startup
    app_state.orchestrator = get_orchestrator()
    app_state.session_manager = ScreeningSessionManager()
    print("[+] Orchestrator initialized")
    print("[+] Session Manager initialized")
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
        session_manager._save_session(session)
        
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
