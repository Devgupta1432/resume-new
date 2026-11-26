"""Evaluation Agent - provides detailed evaluation and scoring."""
from app.agents.base import BaseAgent, AgentConfig
from app.memory import memory_manager, MemoryType
from typing import Any
import json


class EvaluationAgent(BaseAgent):
    """Agent responsible for detailed candidate evaluation."""
    
    @staticmethod
    def get_config() -> AgentConfig:
        """Get the configuration for this agent."""
        return AgentConfig(
            agent_id="evaluation-agent",
            name="Evaluation Agent",
            description="Provides detailed candidate evaluation and final scoring",
            role="Evaluate and score candidates",
            system_prompt="""You are an Evaluation Agent specialized in providing detailed candidate assessments.
Your role is to:
1. Synthesize all screening data
2. Provide detailed strength and weakness analysis
3. Identify growth potential
4. Consider cultural fit factors
5. Calculate final evaluation score
6. Generate comprehensive recommendations

Provide evaluation results in JSON format.""",
        )
    
    async def _run(
        self,
        resume_data: dict,
        job_analysis: dict,
        screening_result: dict,
        semantic_similarity: float = None,
        **kwargs
    ) -> Any:
        """Evaluate a candidate comprehensively."""
        config = self.get_config()
        
        # Build similarity context if available
        similarity_context = ""
        if semantic_similarity is not None:
            similarity_context = f"""

SEMANTIC ALIGNMENT SCORE:
Semantic Similarity: {semantic_similarity:.2%}
(Resume and job description have {semantic_similarity:.2%} semantic alignment)"""
        
        messages = [
            {
                "role": "system",
                "content": config.system_prompt,
            },
            {
                "role": "user",
                "content": f"""Please provide a detailed evaluation of this candidate:

CANDIDATE RESUME:
{json.dumps(resume_data, indent=2)}

JOB REQUIREMENTS:
{json.dumps(job_analysis, indent=2)}

SCREENING RESULTS:
{json.dumps(screening_result, indent=2)}{similarity_context}

Provide your detailed evaluation in JSON format with:
{{
    "technical_skills_score": number (0-100),
    "experience_score": number (0-100),
    "education_score": number (0-100),
    "cultural_fit_potential": "high/medium/low",
    "growth_potential": "high/medium/low",
    "risk_factors": ["risk1", "risk2", ...],
    "strengths": ["strength1", "strength2", ...],
    "weaknesses": ["weakness1", "weakness2", ...],
    "missing_skills": ["skill1", "skill2", ...],
    "gaps_to_address": ["gap1", "gap2", ...],
    "final_score": number (0-100),
    "recommendation": "strong_match/good_match/weak_match/no_match",
    "summary": "...",
    "follow_up_questions": ["question1", "question2", ...],
    "interview_focus_areas": ["area1", "area2", ...]
}}""",
            },
        ]
        
        result = await self.call_llm_json(messages)
        
        # Store evaluation in semantic memory (factual evaluation)
        memory_manager.add_to_memory(
            MemoryType.SEMANTIC,
            content={
                "candidate": resume_data.get("name"),
                "evaluation": result,
                "semantic_similarity": semantic_similarity,
            },
            agent_id=self.config.agent_id,
            keywords=["evaluation", resume_data.get("name", ""), "semantic"],
            metadata={
                "agent": "evaluation",
                "type": "candidate_evaluation",
                "final_score": result.get("final_score", 0),
                "semantic_similarity": semantic_similarity,
            },
        )
        
        # Store procedural memory for future reference
        memory_manager.add_to_memory(
            MemoryType.PROCEDURAL,
            content={
                "evaluation_process": "comprehensive_evaluation",
                "methodology": "multi_factor_assessment",
                "components": [
                    "technical_skills",
                    "experience",
                    "education",
                    "cultural_fit",
                    "growth_potential",
                ],
            },
            agent_id=self.config.agent_id,
            keywords=["evaluation", "process", "methodology"],
            metadata={
                "agent": "evaluation",
                "type": "evaluation_methodology",
            },
        )
        
        return result
