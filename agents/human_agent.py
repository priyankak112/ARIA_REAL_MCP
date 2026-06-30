from datetime import datetime
from dotenv import load_dotenv
from schemas.state import AgentState
from mcp_clients.real_mcp_client import (
    call_create_escalation,
    call_gmail_send_email,
)
import os
import uuid

load_dotenv()

HUMAN_SUPPORT_EMAIL = os.getenv("HUMAN_SUPPORT_EMAIL")
SENDER_EMAIL = os.getenv("SENDER_EMAIL")


async def human_agent(state: AgentState) -> AgentState:
       
    print("🚨 Executing Human Agent for escalation")
     # ✅ Guard check: Prevent execution if query is empty
    user_query = state.user_query or ""
    
    if not user_query or user_query.strip() == "":
        print("⚠️ WARNING: Empty user query detected. Skipping escalation.")
        state.response = "⚠️ No query to escalate. Please provide a valid complaint."
        state.escalation_sent = False
        state.last_agent = "human_agent"
        return state
    #if not empty
    user_query = state.user_query
    user_id = state.user_id or "anonymous"
    escalation_id = f"ESC-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
    timestamp = datetime.now().isoformat()
    
    # Create email body
    email_body = f"""
🚨 HUMAN ESCALATION REQUIRED
ca
Escalation ID: {escalation_id}
User ID: {user_id}
Timestamp: {timestamp}

User Message:
{user_query}
Please address this escalation and update the system with resolution.
"""
    
    # Step 1: Send email to human support
    email_result = await call_gmail_send_email(
        to=HUMAN_SUPPORT_EMAIL,
        subject=f"[{escalation_id}] Human Escalation Required",
        body=email_body,
    )

    # Step 2: Create escalation record in the database
    db_result = await call_create_escalation(
        escalation_id=escalation_id,
        user_id=user_id,
        user_query=user_query,
        created_at=timestamp,
    )
    
    # Step 3: Update state with both email and DB results
    state.response = (
        f"🚨 Escalation created successfully: {escalation_id}\n"
        f"⚠️ Your request has been escalated to a human support team.\n"
        f"📩 A human representative will contact you shortly.\n"
    )
    state.escalation_sent = bool(email_result.get("success", False))
    state.escalation_id = escalation_id
    state.escalation_details = {
        "email": email_result,
        "database": db_result,
        "escalation_id": escalation_id,
        "timestamp": timestamp
    }
    state.last_agent = "human_agent"
    
    # Log success/failure
    if email_result["success"] and db_result["success"]:
        print(f"✅ Escalation {escalation_id} created: Email sent + DB recorded")
    else:
        print(f"⚠️ Escalation {escalation_id}: Email={email_result['success']}, DB={db_result['success']}")
    
    return state