
import os
import json
from pathlib import Path
from dotenv import load_dotenv
from google import genai

# Load environment variables from the project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env", override=True)

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY was not found in the .env file.")

client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"


def extract_commitment(conversation: str) -> dict:
    """
    Extract actionable commitments assigned to ME from a conversation.
    """

    prompt = f"""
You are the extraction engine for Promise Tracker.

Analyze the conversation and identify commitments or tasks
that belong to ME (the user), not OTHER.

The conversation may be in Arabic, English, or a mixture.

Return exactly one JSON object with these five fields:

{{
    "category": "",
    "owner": "",
    "action": "",
    "deadline": null,
    "condition": null
}}

Allowed categories:
- clear_commitment
- commitment_no_deadline
- request_to_me_pending
- conditional
- shared_task
- other_person_only
- no_commitment
- ambiguous

Rules:
1. ME means the user. OTHER means the other participant.
2. Never assign OTHER's commitments to ME.
3. For shared tasks, extract only ME's responsibility.
3.1. If the conversation explicitly divides tasks or
     responsibilities between ME and OTHER, classify it
     as shared_task, even if ME clearly accepts their part.
     Extract only ME's assigned portion.
4. A request directed to ME is not proof that ME accepted or completed it.
5. Do not invent an action, deadline, condition, or owner.
10. A request directed to ME remains request_to_me_pending
    if ME has not clearly accepted the requested task.
11. Do not treat hesitation, checking availability, or
    considering a request as a condition.
12. A condition must be an explicit dependency for
    performing an accepted action.
13. For pending requests, action describes the requested
    task, not ME's preliminary reply.
6. Use null when no explicit deadline or condition exists.
7. Preserve the original language of the action, deadline, and condition.
8. If the meaning or responsibility is unclear, use ambiguous.
9. Return valid JSON only. Do not include Markdown or explanations.
14. If ME responds with uncertainty, hesitation, or asks
    for time to decide, classify as ambiguous.
15. Examples include: "Maybe", "Let me think",
    "I'll consider it", and "Not sure".
16. Do not classify a hesitant response as
    request_to_me_pending unless ME clearly accepts
    responsibility or the request remains explicitly pending.
17. When category is ambiguous because ME has not
    decided whether to accept a request:
    owner must be UNCERTAIN and action must be null.
18. A request directed to ME remains request_to_me_pending
    when ME indicates the task is not yet completed or
    is checking information needed to respond.

19. Responses such as "I haven't had a chance yet",
    "Let me check", and "I'll check my calendar"
    indicate a pending request, not an ambiguous commitment.

20. Simple agreement, appreciation, or opinion such as
    "I agree", "That sounds good", or "The plan is suitable"
    must be classified as no_commitment when no action is stated.

21. For no_commitment, owner must be NONE and action must be null.

Conversation:
{conversation}
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "temperature": 0
        }
    )

    result = json.loads(response.text)

    required_fields = {
        "category",
        "owner",
        "action",
        "deadline",
        "condition"
    }

    if set(result.keys()) != required_fields:
        raise ValueError("Gemini returned an invalid JSON structure.")

    return result
