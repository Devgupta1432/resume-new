"""Screening Agent - matches candidates against job requirements."""
from app.agents.base import BaseAgent, AgentConfig
from app.memory import memory_manager, MemoryType
from typing import Any
import json


class ScreeningAgent(BaseAgent):
    """Agent responsible for screening candidates against job requirements."""
    
    @staticmethod
    def get_config() -> AgentConfig:
        """Get the configuration for this agent."""
        return AgentConfig(
            agent_id="screening-agent",
            name="Screening Agent",
            description="Screens resumes against job requirements",
            role="Screen and match candidates",
            system_prompt="""You are a Screening Agent specialized in matching candidates against job requirements.
Your role is to:
1. Compare candidate skills with required skills
2. Identify skill gaps and mismatches
3. Assess experience level alignment
4. Calculate preliminary match score
5. Flag critical requirements
6. Provide screening recommendations

Provide screening results in JSON format.""",
        )
    
    async def _run(
        self,
        resume_data: dict,
        job_analysis: dict,
        semantic_similarity: float = None,
        similarity_interpretation: str = "",
        **kwargs
    ) -> Any:
        """Screen a candidate against job requirements."""
        config = self.get_config()
        
        # Build similarity context if available
        similarity_context = ""
        if semantic_similarity is not None:
            similarity_context = f"""

SEMANTIC ALIGNMENT:
Semantic Similarity Score: {semantic_similarity:.2%}
Interpretation: {similarity_interpretation}
(This measures how semantically similar the resume text is to the job description text)
Use this as additional evidence of alignment - high scores indicate good thematic fit."""
        
        messages = [
            {
                "role": "system",
                "content": config.system_prompt,
            },
            {
                "role": "user",
                "content": f"""Please screen this candidate against the job requirements:

CANDIDATE RESUME:
{json.dumps(resume_data, indent=2)}

JOB REQUIREMENTS:
{json.dumps(job_analysis, indent=2)}{similarity_context}

Provide your screening in JSON format with:
{{
    "matched_skills": ["skill1", "skill2", ...],
    "missing_skills": ["skill1", "skill2", ...],
    "experience_match": "junior/mid-level/senior/not_applicable",
    "years_experience_match": {{
        "candidate_years": number,
        "required_years": number,
        "meets_requirement": boolean
    }},
    "skill_match_percentage": number (0-100),
    "experience_alignment_score": number (0-100),
    "preliminary_score": number (0-100),
    "critical_gaps": ["gap1", "gap2", ...],
    "strengths": ["strength1", "strength2", ...],
    "recommendation": "strong_match/good_match/weak_match/no_match",
    "reasoning": "..."
}}""",
            },
        ]
        
        result = await self.call_llm_json(messages)
        
        # Store screening result in episodic memory
        memory_manager.add_to_memory(
            MemoryType.EPISODIC,
            content={
                "candidate": resume_data.get("name"),
                "screening_result": result,
                "semantic_similarity": semantic_similarity,
                "semantic_interpretation": similarity_interpretation,
            },
            agent_id=self.config.agent_id,
            keywords=["screening", resume_data.get("name", ""), "semantic"],
            metadata={
                "agent": "screening",
                "type": "screening_result",
                "preliminary_score": result.get("preliminary_score", 0),
                "semantic_similarity": semantic_similarity,
            },
        )
        
        return result
