# MIT License
#
# Copyright (c) 2025 Murat Eken
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
import os

import google.auth.transport.requests
import google.oauth2.id_token

from google.adk import Agent
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool import StreamableHTTPConnectionParams

import resource_cleaner_agent.tools as tools

MCP_SERVER_CLOUD_RUN_URL=os.getenv("MCP_SERVER_CLOUD_RUN_URL", "http://localhost:8888")


def get_auth_headers(readonly_context=None) -> dict[str, str]:
    """Returns http headers for authenticating against MCP toolset servers."""
    request = google.auth.transport.requests.Request()
    token = google.oauth2.id_token.fetch_id_token(request, MCP_SERVER_CLOUD_RUN_URL)
    return {"Authorization": f"Bearer {token}"}


mcp_tool_set = McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url=f"{MCP_SERVER_CLOUD_RUN_URL}/",
    ),
    header_provider=get_auth_headers
)


root_agent = Agent(
    model=tools.GEMINI_MODEL,
    name="resource_cleaner_agent",
    instruction=f"""
    Stop *all* vm instances that have the label "janitor-scheduled" set to a date that
    is less than or equal to the current date. And remove the label.
    """,
    tools=[mcp_tool_set, tools.get_current_date, tools.stop_vms]
)
