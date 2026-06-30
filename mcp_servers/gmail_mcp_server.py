import os
import smtplib
from typing import Dict, Any
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

SENDER_EMAIL = os.getenv("SENDER_EMAIL")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")

# This creates a real MCP server.
mcp = FastMCP("ARIA Gmail MCP Server", json_response=True)


@mcp.tool()
def send_escalation_email(to: str, subject: str, body: str) -> Dict[str, Any]:
    """
    MCP tool to send an escalation email using Gmail SMTP.
    Use this when a complaint or support issue needs human attention.
    """
    if not SENDER_EMAIL or not GMAIL_APP_PASSWORD:
        return {
            "success": False,
            "error": "Missing SENDER_EMAIL or GMAIL_APP_PASSWORD in .env"
        }

    try:
        msg = MIMEMultipart()
        msg["From"] = SENDER_EMAIL
        msg["To"] = to
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, GMAIL_APP_PASSWORD)
        server.send_message(msg)
        server.quit()

        return {
            "success": True,
            "message": f"Email sent successfully to {to}",
            "email_to": to
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


if __name__ == "__main__":
    # STDIO means the MCP client talks to this MCP server through standard input/output.
    mcp.run(transport="stdio")
