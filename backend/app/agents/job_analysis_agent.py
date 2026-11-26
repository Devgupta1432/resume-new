"""Job Analysis Agent - analyzes job descriptions."""
from app.agents.base import BaseAgent, AgentConfig, AgentResult
from app.memory import memory_manager, MemoryType
from typing import Any
import json


class JobAnalysisAgent(BaseAgent):
    """Agent responsible for analyzing job descriptions."""
    
    @staticmethod
    def get_config() -> AgentConfig:
        """Get the configuration for this agent."""
        return AgentConfig(
            agent_id="job-analysis-agent",
            name="Job Analysis Agent",
            description="Analyzes job descriptions and extracts key requirements",
            role="Analyze job descriptions",
            system_prompt="""You are a Job Analysis Agent specialized in analyzing job descriptions.
Your role is to:
1. Extract key job requirements
2. Identify required and preferred skills
3. Determine experience level and years needed
4. Categorize responsibilities
5. Identify qualifications and education requirements

Provide structured analysis in JSON format.""",
        )
    
    async def _run(self, job_description: str, **kwargs) -> Any:
        """Analyze a job description."""
        config = self.get_config()
        
        messages = [
            {
                "role": "system",
                "content": config.system_prompt,
            },
            {
                "role": "user",
                "content": f"""Please analyze this job description and extract structured information:

{job_description}

Provide your analysis in JSON format with the following structure:
{{
    "job_title": "...",
    "required_skills": ["skill1", "skill2", ...],
    "preferred_skills": ["skill1", "skill2", ...],
    "experience_level": "junior/mid-level/senior",
    "years_experience_required": number,
    "key_responsibilities": ["resp1", "resp2", ...],
    "education_requirements": ["req1", "req2", ...],
    "salary_range": "...",
    "job_summary": "..."
}}""",
            },
        ]
        
        result = await self.call_llm_json(messages)
        
        # Store analysis in semantic memory
        memory_manager.add_to_memory(
            MemoryType.SEMANTIC,
            content={
                "job_title": result.get("job_title"),
                "analysis": result,
            },
            agent_id=self.config.agent_id,
            keywords=result.get("required_skills", []),
            metadata={"agent": "job_analysis", "type": "job_analysis"},
        )
        
        return result
