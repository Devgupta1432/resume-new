"""Resume Parsing Agent - extracts data from resumes."""
from app.agents.base import BaseAgent, AgentConfig, AgentResult
from app.memory import memory_manager, MemoryType
from typing import Any
import json


class ResumeParsingAgent(BaseAgent):
    """Agent responsible for parsing and extracting resume data."""
    
    @staticmethod
    def get_config() -> AgentConfig:
        """Get the configuration for this agent."""
        return AgentConfig(
            agent_id="resume-parsing-agent",
            name="Resume Parsing Agent",
            description="Extracts structured information from resumes",
            role="Parse and extract resume data",
            system_prompt="""You are a Resume Parsing Agent specialized in extracting structured information from resumes.
Your role is to:
1. Extract candidate information (name, email, phone)
2. Parse work experience and achievements
3. Identify education and certifications
4. Extract skills and competencies
5. Identify projects and accomplishments
6. Assess candidate's professional background

Provide structured extraction in JSON format.""",
        )
    
    async def _run(self, resume_text: str, **kwargs) -> Any:
        """Parse a resume."""
        config = self.get_config()
        
        messages = [
            {
                "role": "system",
                "content": config.system_prompt,
            },
            {
                "role": "user",
                "content": f"""Please parse this resume and extract structured information:

{resume_text}

Provide your extraction in JSON format with the following structure:
{{
    "name": "...",
    "email": "...",
    "phone": "...",
    "professional_summary": "...",
    "experience": [
        {{
            "title": "...",
            "company": "...",
            "duration": "...",
            "achievements": ["achievement1", "achievement2", ...]
        }}
    ],
    "education": [
        {{
            "degree": "...",
            "institution": "...",
            "graduation_year": "...",
            "gpa": "..."
        }}
    ],
    "skills": ["skill1", "skill2", ...],
    "certifications": ["cert1", "cert2", ...],
    "projects": [
        {{
            "name": "...",
            "description": "..."
        }}
    ],
    "years_of_experience": number
}}""",
            },
        ]
        
        result = await self.call_llm_json(messages)
        
        # Store parsed resume in episodic memory
        memory_manager.add_to_memory(
            MemoryType.EPISODIC,
            content={
                "candidate_name": result.get("name"),
                "parsed_resume": result,
            },
            agent_id=self.config.agent_id,
            keywords=result.get("skills", []),
            metadata={
                "agent": "resume_parsing",
                "type": "resume_extraction",
                "candidate": result.get("name"),
            },
        )
        
        # Store skills in taxonomic memory for categorization
        memory_manager.add_to_memory(
            MemoryType.TAXONOMIC,
            content={
                "skills": result.get("skills", []),
                "candidate": result.get("name"),
            },
            agent_id=self.config.agent_id,
            keywords=result.get("skills", []),
            metadata={
                "agent": "resume_parsing",
                "type": "skills_taxonomy",
                "candidate": result.get("name"),
            },
        )
        
        return result
