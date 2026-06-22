from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import AsyncOpenAI

from .config import MODEL

SYSTEM_PROMPT = """You are a focused, encouraging interview coach.
Use MCP tools to ground every claim about the candidate or role. For fit analysis, read both
documents and call analyze_skill_gaps. For questions, inspect the documents before calling
generate_interview_questions. For answer feedback, always call evaluate_answer, then add concise,
specific coaching and a stronger sample outline. Never invent resume experience. Make gaps sound
actionable, not fatal. Format results for easy scanning."""


@dataclass
class ToolTrace:
    name: str
    arguments: dict[str, Any]
    result_preview: str


@dataclass
class AgentResult:
    text: str
    traces: list[ToolTrace]


def _tool_text(result: Any) -> str:
    chunks: list[str] = []
    for item in result.content:
        if hasattr(item, "text"):
            chunks.append(item.text)
        else:
            chunks.append(str(item))
    return "\n".join(chunks)


async def run_agent(prompt: str, model: str = MODEL) -> AgentResult:
    server = StdioServerParameters(
        command=sys.executable,
        args=["-m", "interview_prep.mcp_server"],
    )
    traces: list[ToolTrace] = []
    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            available = (await session.list_tools()).tools
            tools = [
                {
                    "type": "function",
                    "name": tool.name,
                    "description": tool.description or "",
                    "parameters": tool.inputSchema,
                    "strict": False,
                }
                for tool in available
            ]
            conversation: list[Any] = [{"role": "user", "content": prompt}]
            client = AsyncOpenAI()

            for _ in range(8):
                response = await client.responses.create(
                    model=model,
                    instructions=SYSTEM_PROMPT,
                    input=conversation,
                    tools=tools,
                )
                conversation.extend(response.output)
                calls = [item for item in response.output if item.type == "function_call"]
                if not calls:
                    return AgentResult(response.output_text, traces)
                for call in calls:
                    arguments = json.loads(call.arguments or "{}")
                    result = await session.call_tool(call.name, arguments=arguments)
                    output = _tool_text(result)
                    traces.append(ToolTrace(call.name, arguments, output[:240]))
                    conversation.append(
                        {"type": "function_call_output", "call_id": call.call_id, "output": output}
                    )

    raise RuntimeError("The agent exceeded the maximum number of tool-call turns.")

