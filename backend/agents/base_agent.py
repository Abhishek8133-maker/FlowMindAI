"""
Base agent class for workflow agents.
"""

from typing import Any, Dict, Optional

from langchain_core.messages import HumanMessage, SystemMessage

from ..utils.gemini_client import create_llm


class BaseAgent:
    """Base class for all agents in workflows."""

    def __init__(self, model_name: str = "gpt-4", temperature: float = 0.7):
        """
        Initialize the base agent.

        Args:
            model_name: Gemini model name to use
            temperature: Temperature for LLM responses
        """
        self.llm = create_llm(model_name=model_name, temperature=temperature)
        self.model_name = model_name

    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process input data and return result.

        Args:
            input_data: Input data dictionary

        Returns:
            Result dictionary
        """
        raise NotImplementedError("Subclasses must implement process method")

    def _call_llm(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Call the LLM with a prompt.

        Args:
            prompt: The prompt to send
            system_prompt: Optional system prompt

        Returns:
            LLM response as string
        """
        messages = []
        if system_prompt:
            messages.append(SystemMessage(content=system_prompt))
        messages.append(HumanMessage(content=prompt))

        response = self.llm.invoke(messages)
        return response.content
