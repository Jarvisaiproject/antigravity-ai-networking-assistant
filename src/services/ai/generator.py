from typing import Optional
from src.database.models import CandidateProfile, UserPreference

class AIMessageGenerator:
    """
    Generates short, natural, professional, personalized networking outreach messages.
    No spam, no fabricated facts, no fake shared experiences, no exaggerated compliments.
    """

    @staticmethod
    def generate_message(
        candidate: CandidateProfile,
        preferences: Optional[UserPreference] = None,
        tone: str = "Professional",
        custom_instruction: Optional[str] = None
    ) -> str:
        first_name = candidate.name.split()[0] if candidate.name else "there"
        primary_skill = candidate.skills[0] if candidate.skills else candidate.field
        user_name = preferences.name if preferences else "Alex"

        if tone.lower() == "shorter":
            return (
                f"Hi {first_name}, I came across your work in {candidate.field} at {candidate.company}. "
                f"I'm focusing on {primary_skill} as well and would be glad to connect!"
            )
        elif tone.lower() == "casual" or tone.lower() == "more casual":
            return (
                f"Hi {first_name}, noticed your background in {candidate.field} and experience with {primary_skill}. "
                f"I'm also building in this space and would love to connect and exchange thoughts!"
            )
        elif tone.lower() == "professional" or tone.lower() == "more professional":
            return (
                f"Hi {first_name}, I came across your profile and noticed your engineering work with {primary_skill} at {candidate.company}. "
                f"I am currently developing my skills in similar areas and would be glad to connect and learn from your experience."
            )
        else: # Default / Natural
            return (
                f"Hi {first_name}, I came across your work in {candidate.field} and noticed your experience with {primary_skill}. "
                f"I'm currently developing my skills in similar areas and would be glad to connect and learn from your experience."
            )
