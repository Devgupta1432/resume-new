"""Orchestrator Agent - coordinates all agents."""
from app.agents.base import BaseAgent, AgentConfig, AgentResult
from app.agents.job_analysis_agent import JobAnalysisAgent
from app.agents.resume_parsing_agent import ResumeParsingAgent
from app.agents.screening_agent import ScreeningAgent
from app.agents.evaluation_agent import EvaluationAgent
from app.memory import memory_manager, MemoryType
from typing import Any, Optional


class OrchestratorAgent(BaseAgent):
    """Agent responsible for orchestrating the entire screening workflow."""
    
    @staticmethod
    def get_config() -> AgentConfig:
        """Get the configuration for this agent."""
        return AgentConfig(
            agent_id="orchestrator-agent",
            name="Orchestrator Agent",
            description="Coordinates all agents in the screening workflow",
            role="Orchestrate multi-agent workflow",
            system_prompt="""You are the Orchestrator Agent responsible for coordinating the entire resume screening process.
Your role is to:
1. Coordinate all specialized agents
2. Manage workflow execution
3. Store and retrieve from memory
4. Ensure data consistency
5. Generate final screening summary""",
        )
    
    def __init__(self, config: AgentConfig):
        """Initialize orchestrator with all sub-agents."""
        super().__init__(config)
        
        # Initialize specialized agents
        self.job_analysis_agent = JobAnalysisAgent(JobAnalysisAgent.get_config())
        self.resume_parsing_agent = ResumeParsingAgent(ResumeParsingAgent.get_config())
        self.screening_agent = ScreeningAgent(ScreeningAgent.get_config())
        self.evaluation_agent = EvaluationAgent(EvaluationAgent.get_config())
    
    async def _run(
        self,
        resume_text: str,
        job_description: str,
        **kwargs
    ) -> Any:
        """Execute the complete screening workflow."""
        
        # Store workflow initiation in short-term memory
        memory_manager.add_to_memory(
            MemoryType.SHORT_TERM,
            content={"workflow": "screening_initiated"},
            agent_id=self.config.agent_id,
            keywords=["workflow", "screening"],
            metadata={"type": "workflow_start"},
        )
        
        # Step 1 & 2: Run job analysis and resume parsing in PARALLEL
        # These are independent operations, no need to wait for one to finish
        import asyncio
        job_analysis_task = self.job_analysis_agent.execute(
            job_description=job_description
        )
        resume_parsing_task = self.resume_parsing_agent.execute(
            resume_text=resume_text
        )
        
        # Wait for both to complete
        job_analysis, resume_parsing = await asyncio.gather(
            job_analysis_task,
            resume_parsing_task
        )
        
        if not job_analysis.success:
            raise Exception(f"Job analysis failed: {job_analysis.error}")
        
        if not resume_parsing.success:
            raise Exception(f"Resume parsing failed: {resume_parsing.error}")
        
        # [NEW] Step 2.5: Calculate vector similarity between resume and job
        semantic_similarity = None
        similarity_interpretation = ""
        try:
            from app.memory.embeddings import embed_text, calculate_similarity
            
            # Create embeddings
            resume_embedding = embed_text(resume_text)
            job_embedding = embed_text(job_description)
            
            if resume_embedding and job_embedding:
                # Calculate similarity (0-1 scale)
                semantic_similarity = calculate_similarity(resume_embedding, job_embedding)
                
                # Interpret similarity score
                if semantic_similarity >= 0.8:
                    similarity_interpretation = f"Excellent semantic alignment ({semantic_similarity:.1%})"
                elif semantic_similarity >= 0.6:
                    similarity_interpretation = f"Strong semantic alignment ({semantic_similarity:.1%})"
                elif semantic_similarity >= 0.4:
                    similarity_interpretation = f"Moderate semantic alignment ({semantic_similarity:.1%})"
                else:
                    similarity_interpretation = f"Weak semantic alignment ({semantic_similarity:.1%})"
                
                # Store in memory
                memory_manager.add_to_memory(
                    MemoryType.SEMANTIC,
                    content={
                        "type": "semantic_similarity",
                        "similarity_score": semantic_similarity,
                        "interpretation": similarity_interpretation,
                        "resume_embedding_dims": len(resume_embedding),
                        "job_embedding_dims": len(job_embedding),
                    },
                    agent_id=self.config.agent_id,
                    keywords=["semantic", "similarity", "alignment"],
                    metadata={"similarity_score": semantic_similarity},
                )
                
                print(f"[+] Semantic Similarity: {similarity_interpretation}")
        except Exception as e:
            print(f"[-] Error calculating semantic similarity: {str(e)}")
            semantic_similarity = None
        
        # Step 3: Screen candidate (with semantic similarity context)
        screening = await self.screening_agent.execute(
            resume_data=resume_parsing.output,
            job_analysis=job_analysis.output,
            semantic_similarity=semantic_similarity,
            similarity_interpretation=similarity_interpretation,
        )
        
        if not screening.success:
            raise Exception(f"Screening failed: {screening.error}")
        
        # Step 4: Evaluate candidate
        evaluation = await self.evaluation_agent.execute(
            resume_data=resume_parsing.output,
            job_analysis=job_analysis.output,
            screening_result=screening.output,
            semantic_similarity=semantic_similarity,
        )
        
        if not evaluation.success:
            raise Exception(f"Evaluation failed: {evaluation.error}")
        
        # Compile final result
        final_result = {
            "workflow_status": "completed",
            "candidate_name": resume_parsing.output.get("name"),
            "job_title": job_analysis.output.get("job_title"),
            "job_analysis": job_analysis.output,
            "resume_parsing": resume_parsing.output,
            "screening": screening.output,
            "evaluation": evaluation.output,
            "overall_score": evaluation.output.get("final_score", 0),
            "recommendation": evaluation.output.get("recommendation", "unknown"),
        }
        
        # Store final result in episodic memory
        memory_manager.add_to_memory(
            MemoryType.EPISODIC,
            content={
                "workflow_completion": "screening_completed",
                "candidate": resume_parsing.output.get("name"),
                "final_score": evaluation.output.get("final_score", 0),
            },
            agent_id=self.config.agent_id,
            keywords=["workflow", "screening", "completed"],
            metadata={
                "type": "workflow_completion",
                "candidate": resume_parsing.output.get("name"),
                "score": evaluation.output.get("final_score", 0),
            },
        )
        
        return final_result
    
    async def screen_candidates(
        self,
        resumes: list[str],
        job_description: str,
    ) -> list[dict]:
        """
        Screen multiple candidates.
        
        Args:
            resumes: List of resume texts
            job_description: Job description text
            
        Returns:
            List of screening results
        """
        import asyncio
        
        # Analyze job once (shared for all resumes)
        job_analysis_result = await self.job_analysis_agent.execute(
            job_description=job_description
        )
        
        if not job_analysis_result.success:
            raise Exception(f"Job analysis failed: {job_analysis_result.error}")
        
        job_analysis = job_analysis_result.output
        
        # Screen all resumes in PARALLEL (not sequentially)
        async def screen_single_resume(resume_text):
            """Screen a single resume (used for parallelization)."""
            try:
                # Parse resume
                resume_result = await self.resume_parsing_agent.execute(
                    resume_text=resume_text
                )
                
                if not resume_result.success:
                    return {
                        "status": "error",
                        "error": f"Resume parsing failed: {resume_result.error}",
                    }
                
                # Screen candidate
                screening_result = await self.screening_agent.execute(
                    resume_data=resume_result.output,
                    job_analysis=job_analysis,
                )
                
                if not screening_result.success:
                    return {
                        "status": "error",
                        "error": f"Screening failed: {screening_result.error}",
                    }
                
                # Evaluate candidate
                evaluation_result = await self.evaluation_agent.execute(
                    resume_data=resume_result.output,
                    job_analysis=job_analysis,
                    screening_result=screening_result.output,
                )
                
                if not evaluation_result.success:
                    return {
                        "status": "error",
                        "error": f"Evaluation failed: {evaluation_result.error}",
                    }
                
                # Compile result
                return {
                    "status": "success",
                    "candidate_name": resume_result.output.get("name"),
                    "overall_score": evaluation_result.output.get("final_score", 0),
                    "recommendation": evaluation_result.output.get("recommendation", "unknown"),
                    "evaluation": evaluation_result.output,
                }
                
            except Exception as e:
                return {
                    "status": "error",
                    "error": str(e),
                }
        
        # Run all resume screenings in parallel
        tasks = [screen_single_resume(resume_text) for resume_text in resumes]
        results = await asyncio.gather(*tasks)
        
        return results


# Global orchestrator instance
def get_orchestrator() -> OrchestratorAgent:
    """Get or create the global orchestrator agent."""
    return OrchestratorAgent(OrchestratorAgent.get_config())
