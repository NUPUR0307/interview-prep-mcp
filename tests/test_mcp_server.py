import sys

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


@pytest.mark.anyio
async def test_mcp_server_exposes_expected_tools() -> None:
    server = StdioServerParameters(
        command=sys.executable,
        args=["-m", "interview_prep.mcp_server"],
    )
    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()

    assert {tool.name for tool in tools.tools} == {
        "get_resume",
        "get_job_description",
        "analyze_skill_gaps",
        "generate_interview_questions",
        "evaluate_answer",
    }
