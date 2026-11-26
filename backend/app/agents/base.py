"""Base agent class for all agents."""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Any
from app.llm_client import LLMClient
from app.memory import memory_manager, MemoryType


@dataclass
class AgentConfig:
    """Configuration for an agent."""
    agent_id: str
    name: str
    description: str
    role: str
    system_prompt: str


@dataclass
class AgentResult:
    """Result from an agent execution."""
    agent_id: str
    agent_name: str
    success: bool
    output: Any
    error: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.utcnow)


class BaseAgent(ABC):
    """Base class for all agents."""
    
    def __init__(self, config: AgentConfig):
        """Initialize agent with configuration."""
        self.config = config
        self.llm_client = LLMClient()
        self.execution_count = 0
    
    async def execute(self, **kwargs) -> AgentResult:
        """
        Execute the agent's main task.
        
        This method should be implemented by subclasses.
        """
        self.execution_count += 1
        try:
            output = await self._run(**kwargs)
            
            # Store in episodic memory
            memory_manager.add_to_memory(
                MemoryType.EPISODIC,
                content={"output": output, "execution": self.execution_count},
                agent_id=self.config.agent_id,
                keywords=[self.config.name, "execution"],
                metadata={"execution_count": self.execution_count},
            )
            
            return AgentResult(
                agent_id=self.config.agent_id,
                agent_name=self.config.name,
                success=True,
                output=output,
            )
        except Exception as e:
            # Log error in episodic memory
            memory_manager.add_to_memory(
                MemoryType.EPISODIC,
                content={"error": str(e), "execution": self.execution_count},
                agent_id=self.config.agent_id,
                keywords=[self.config.name, "error"],
                metadata={"execution_count": self.execution_count, "error": True},
            )
            
            return AgentResult(
                agent_id=self.config.agent_id,
                agent_name=self.config.name,
                success=False,
                output=None,
                error=str(e),
            )
    
    @abstractmethod
    async def _run(self, **kwargs) -> Any:
        """
        Internal method to be implemented by subclasses.
        
        Returns the result of the agent's execution.
        """
        pass
    
    async def call_llm(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        json_mode: bool = False,
    ) -> str:
        """Call the LLM."""
        return await self.llm_client.call(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            json_mode=json_mode,
        )
    
    async def call_llm_json(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> dict:
        """Call the LLM and get JSON response."""
        return await self.llm_client.call_json(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
