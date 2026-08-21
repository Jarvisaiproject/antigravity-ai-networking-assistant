import datetime
from typing import Dict, Any, Optional
from src.database.models import CandidateProfile, UserPreference

class AIFollowUpAssistant:
    """
    Generates follow-up timing, reasons, and suggested touchpoint messages.
    """

    @staticmethod
    def create_followup_recommendation(
        candidate: CandidateProfile,
        last_contact_date: Optional[datetime.datetime] = None,
        preferences: Optional[UserPreference] = None
    ) -> Dict[str, Any]:
        contact_dt = last_contact_date or datetime.datetime.utcnow()
        followup_dt = contact_dt + datetime.timedelta(days=7)
        first_name = candidate.name.split()[0] if candidate.name else "there"
        primary_skill = candidate.skills[0] if candidate.skills else candidate.field

        reason = f"7-day touchpoint check-in regarding {primary_skill} networking outreach."
        suggested_message = (
            f"Hi {first_name}, hope your week is going well! Just following up on my previous note regarding "
            f"{primary_skill}—would still love to connect and exchange thoughts whenever you have a moment."
        )

        return {
            "candidate_id": candidate.id,
            "last_contact_date": contact_dt,
            "followup_date": followup_dt,
            "reason": reason,
            "suggested_message": suggested_message,
            "status": "Waiting for response"
        }
