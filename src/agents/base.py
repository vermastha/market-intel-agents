from __future__ import annotations
import json
import time
from typing import Any, Optional
import anthropic
from src.tools.search_tools import TOOL_DEFINITIONS, execute_tool


class BaseAgent:
    """
    Core agent loop: send messages → handle tool calls → repeat until text response.
    All specialist agents inherit from here and supply their own system prompt + tool subset.
    """

    MODEL = "claude-haiku-4-5-20251001"
    MAX_ITERATIONS = 10

    def __init__(
        self,
        name: str,
        system_prompt: str,
        client: anthropic.Anthropic,
        tools: Optional[list[dict]] = None,
        model: Optional[str] = None,
        max_tokens: int = 4096,
    ):
        self.name = name
        self.system_prompt = system_prompt
        self.client = client
        self.tools = tools if tools is not None else TOOL_DEFINITIONS
        self.model = model or self.MODEL
        self.max_tokens = max_tokens
        self._call_log: list[dict] = []

    def run(self, user_message: str, context: Optional[dict] = None) -> str:
        """
        Execute the agent loop for a single task.
        Returns the final text response after all tool calls are resolved.
        """
        messages: list[dict] = []

        if context:
            context_str = json.dumps(context, indent=2)
            messages.append({
                "role": "user",
                "content": f"<context>\n{context_str}\n</context>\n\n{user_message}",
            })
        else:
            messages.append({"role": "user", "content": user_message})

        for iteration in range(self.MAX_ITERATIONS):
            response = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=self.system_prompt,
                tools=self.tools,
                messages=messages,
            )

            self._call_log.append({
                "iteration": iteration,
                "stop_reason": response.stop_reason,
                "usage": {"input": response.usage.input_tokens, "output": response.usage.output_tokens},
            })

            if response.stop_reason == "end_turn":
                return self._extract_text(response)

            if response.stop_reason == "tool_use":
                messages.append({"role": "assistant", "content": response.content})
                tool_results = self._execute_tool_calls(response.content)
                messages.append({"role": "user", "content": tool_results})
                continue

            # Unexpected stop reason — return whatever text we have
            return self._extract_text(response)

        return self._extract_text(response)

    def _execute_tool_calls(self, content_blocks: list) -> list[dict]:
        """Run all tool_use blocks in the response and collect results."""
        results = []
        for block in content_blocks:
            if block.type != "tool_use":
                continue
            tool_output = execute_tool(block.name, block.input)
            results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": tool_output,
            })
        return results

    def _extract_text(self, response) -> str:
        parts = [b.text for b in response.content if hasattr(b, "text")]
        return "\n".join(parts).strip()

    @property
    def total_tokens(self) -> int:
        return sum(c["usage"]["input"] + c["usage"]["output"] for c in self._call_log)
