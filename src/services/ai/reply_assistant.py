from typing import Optional
from src.database.models import Conversation, CandidateProfile, UserPreference

class AIReplyAssistant:
    """
    Generates suggested replies when user provides received messages.
    AI only suggests the reply. The user decides whether and where to send it.
    """

    @staticmethod
    def suggest_reply(
        last_received_message: str,
        candidate: CandidateProfile,
        preferences: Optional[UserPreference] = None,
        tone: str = "Professional"
    ) -> str:
        first_name = candidate.name.split()[0] if candidate.name else "there"
        user_skills = ", ".join(preferences.skills[:2]) if preferences and preferences.skills else "AI and backend development"

        if "what are you currently working on" in last_received_message.lower() or "focusing on" in last_received_message.lower():
            return (
                f"Thanks {first_name}! I'm currently focusing on {user_skills}, particularly building scalable microservices and AI workflows. "
                f"Would love to hear more about what your team at {candidate.company} is working on."
            )
        elif "time to chat" in last_received_message.lower() or "call" in last_received_message.lower():
            return (
                f"That sounds great, {first_name}! I'd be glad to connect for a quick 15-minute chat. "
                f"Let me know what days next week work best for you."
            )
        else:
            return (
                f"Thanks for reaching back out, {first_name}! I appreciate your perspective on {candidate.field}. "
                f"I'd love to stay in touch and exchange notes as we continue developing in this space."
            )
