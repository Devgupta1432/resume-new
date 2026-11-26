"""LLM Client for interacting with OpenAI-compatible API."""
import os
from typing import Optional
import json
import httpx
from app.config import settings


class LLMClient:
    """Client for making requests to OpenAI-compatible LLM API."""
    
    def __init__(self):
        """Initialize the LLM client with configuration."""
        self.base_url = settings.openai_base_url
        self.model = settings.openai_model
        self.api_key = settings.openai_api_key or os.getenv("OPENAI_API_KEY", "")
        self.timeout = 60.0
    
    async def call(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        json_mode: bool = False,
    ) -> str:
        """
        Make a call to the LLM API.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Temperature for generation (0-1)
            max_tokens: Maximum tokens to generate
            json_mode: Whether to request JSON output
            
        Returns:
            The LLM response text
        """
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            payload = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
            }
            
            if max_tokens:
                payload["max_tokens"] = max_tokens
            
            if json_mode:
                payload["response_format"] = {"type": "json_object"}
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }
            
            response = await client.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                headers=headers,
            )
            
            response.raise_for_status()
            data = response.json()
            
            return data["choices"][0]["message"]["content"]
    
    async def call_json(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> dict:
        """
        Make a call to the LLM API and parse JSON response.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Temperature for generation (0-1)
            max_tokens: Maximum tokens to generate
            
        Returns:
            Parsed JSON response
        """
        response = await self.call(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            json_mode=True,
        )
        
        # Try to extract JSON from the response
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            # If the response contains JSON wrapped in markdown code blocks
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0].strip()
                return json.loads(json_str)
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0].strip()
                return json.loads(json_str)
            raise
