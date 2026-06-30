import os
import sqlite3
import uuid
from datetime import datetime
from typing import Dict, Any

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()

DB_PATH = os.getenv("DB_CONNECTION_STRING", "corai_database.db")
print("SQLite MCP DB_PATH:", DB_PATH, flush=True)
# This creates a real MCP server.
mcp = FastMCP("ARIA SQLite MCP Server", json_response=True)


def get_connection():
    """Create a SQLite connection."""
    return sqlite3.connect(DB_PATH)


def create_tables():
    """Create required tables if they do not already exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS escalations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            escalation_id TEXT UNIQUE NOT NULL,
            user_id TEXT NOT NULL,
            user_query TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_id TEXT UNIQUE NOT NULL,
            user_id TEXT NOT NULL,
            user_query TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


create_tables()


@mcp.tool()
def create_escalation(user_id: str, user_query: str) -> Dict[str, Any]:
    """
    MCP tool to create an escalation record in SQLite.
    Use this when a user issue needs human escalation.
    """
    escalation_id = f"ESC-{uuid.uuid4().hex[:8].upper()}"
    created_at = datetime.utcnow().isoformat()

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO escalations
            (escalation_id, user_id, user_query, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (escalation_id, user_id, user_query, created_at)
        )

        conn.commit()
        record_id = cursor.lastrowid
        conn.close()

        return {
            "success": True,
            "record_id": record_id,
            "escalation_id": escalation_id,
            "message": "Escalation created successfully"
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@mcp.tool()
def create_complaint(user_id: str, user_query: str) -> Dict[str, Any]:
    """
    MCP tool to create a complaint record in SQLite.
    Use this when the user wants to register a complaint.
    """
    complaint_id = f"CMP-{uuid.uuid4().hex[:8].upper()}"
    created_at = datetime.utcnow().isoformat()

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO complaints
            (complaint_id, user_id, user_query, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (complaint_id, user_id, user_query, created_at)
        )

        conn.commit()
        record_id = cursor.lastrowid
        conn.close()

        return {
            "success": True,
            "record_id": record_id,
            "complaint_id": complaint_id,
            "message": "Complaint created successfully"
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@mcp.tool()
def get_escalation(escalation_id: str) -> Dict[str, Any]:
    """
    MCP tool to fetch escalation details by escalation_id.
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT escalation_id, user_id, user_query, created_at
            FROM escalations
            WHERE escalation_id = ?
            """,
            (escalation_id,)
        )

        row = cursor.fetchone()
        conn.close()

        if not row:
            return {
                "success": False,
                "message": "Escalation not found"
            }

        return {
            "success": True,
            "data": {
                "escalation_id": row[0],
                "user_id": row[1],
                "user_query": row[2],
                "created_at": row[3]
            }
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@mcp.tool()
def get_complaint(complaint_id: str) -> Dict[str, Any]:
    """
    MCP tool to fetch complaint details by complaint_id.
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT complaint_id, user_id, user_query, created_at
            FROM complaints
            WHERE complaint_id = ?
            """,
            (complaint_id,)
        )

        row = cursor.fetchone()
        conn.close()

        if not row:
            return {
                "success": False,
                "message": "Complaint not found"
            }

        return {
            "success": True,
            "data": {
                "complaint_id": row[0],
                "user_id": row[1],
                "user_query": row[2],
                "created_at": row[3]
            }
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


if __name__ == "__main__":
    # STDIO means the MCP client talks to this MCP server through standard input/output.
    # This is best for local development and single-machine deployment.
    mcp.run(transport="stdio")
