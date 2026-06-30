import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from langchain_mcp_adapters.client import MultiServerMCPClient


def _get_server_config() -> Dict[str, Dict[str, Any]]:
    project_root = Path(__file__).resolve().parents[1]
    return {
        "gmail": {
            "command": sys.executable,
            "args": [str(project_root / "mcp_servers" / "gmail_mcp_server.py")],
            "transport": "stdio",
            "cwd": str(project_root),
        },
        "sqlite": {
            "command": sys.executable,
            "args": [str(project_root / "mcp_servers" / "sqlite_mcp_server.py")],
            "transport": "stdio",
            "cwd": str(project_root),
        },
    }


async def _invoke_tool(
    preferred_names: List[str],
    payload: Dict[str, Any],
    fallback_payloads: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Connect to the MCP servers over stdio and invoke the requested tool."""
    client = MultiServerMCPClient(_get_server_config())

    try:
        tools = await client.get_tools()
    except Exception as exc:
        return {"success": False, "error": f"Unable to connect to MCP server: {exc}"}

    candidates = [payload]
    if fallback_payloads:
        candidates.extend(fallback_payloads)

    for tool in tools:
        tool_name = getattr(tool, "name", None)
        if tool_name in preferred_names:
            for candidate_payload in candidates:
                try:
                    result = await tool.ainvoke(candidate_payload)
                    if isinstance(result, dict):
                        return result
                    return {"success": True, "result": result}
                except TypeError:
                    continue
                except Exception as exc:
                    return {"success": False, "error": str(exc)}

    return {
        "success": False,
        "error": f"Unable to find MCP tool. Tried: {preferred_names}",
    }


async def call_gmail_send_email(to: str, subject: str, body: str) -> Dict[str, Any]:
    """Send an email through the local Gmail MCP server."""
    return await _invoke_tool(["send_email", "send_escalation_email"], {
        "to": to,
        "subject": subject,
        "body": body,
    })


async def call_create_complaint(
    complaint_id: str,
    user_id: str,
    user_query: str,
    created_at: str,
) -> Dict[str, Any]:
    """Create a complaint record through the local SQLite MCP server."""
    return await _invoke_tool(
        ["create_complaint"],
        {
            "complaint_id": complaint_id,
            "user_id": user_id,
            "user_query": user_query,
            "created_at": created_at,
        },
        [
            {"user_id": user_id, "user_query": user_query},
        ],
    )


async def call_create_escalation(
    escalation_id: str,
    user_id: str,
    user_query: str,
    created_at: str,
) -> Dict[str, Any]:
    """Create an escalation record through the local SQLite MCP server."""
    return await _invoke_tool(
        ["create_escalation"],
        {
            "escalation_id": escalation_id,
            "user_id": user_id,
            "user_query": user_query,
            "created_at": created_at,
        },
        [
            {"user_id": user_id, "user_query": user_query},
        ],
    )
