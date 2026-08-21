import asyncio
from typing import Optional
from src.database.models import CandidateProfile, UserPreference
from src.services.ai.llm_client import LLMClient
from src.services.ai.prompts.message_generation import MESSAGE_GENERATION_PROMPT

class AIMessageGenerator:
    """
    Generates dynamic, authentic, personalized networking outreach messages using
    real LLMs (Gemini / OpenAI) with fallback to rich context-aware generation.
    """

    @classmethod
    def generate_message(
        cls,
        candidate: CandidateProfile,
        preferences: Optional[UserPreference] = None,
        tone: str = "Professional",
        custom_instruction: Optional[str] = None
    ) -> str:
        # Try real LLM completion first if an event loop is running or synchronously
        first_name = candidate.name.split()[0] if candidate.name else "there"
        primary_skill = candidate.skills[0] if candidate.skills and len(candidate.skills) > 0 else (candidate.field or "software engineering")
        user_name = preferences.name if preferences else "Aryan Gupta"
        user_role = preferences.current_role if preferences else "AI Software Engineer"
        user_skills = ", ".join(preferences.skills) if preferences and preferences.skills else "Python, AI, LLMs"
        networking_goal = preferences.career_interests if preferences else "Building industry connections"

        prompt = MESSAGE_GENERATION_PROMPT.format(
            user_name=user_name,
            user_role=user_role,
            user_skills=user_skills,
            networking_goal=networking_goal,
            candidate_name=candidate.name,
            candidate_first_name=first_name,
            candidate_role=candidate.role or "Engineer",
            candidate_company=candidate.company or "Tech",
            candidate_location=candidate.location or "Global",
            candidate_skills=", ".join(candidate.skills) if candidate.skills else primary_skill,
            candidate_field=candidate.field or "Technology",
            primary_skill=primary_skill,
            tone=f"{tone} {custom_instruction or ''}".strip()
        )

        try:
            # Check if there is an active loop or run in thread
            loop = None
            try:
                loop = asyncio.get_event_loop()
            except RuntimeError:
                pass

            if loop and loop.is_running():
                # We are inside an async event loop, run executor or schedule
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(asyncio.run, LLMClient.generate_completion(prompt, temperature=0.7))
                    llm_result = future.result(timeout=10.0)
                    if llm_result:
                        return llm_result.strip().strip('"')
            else:
                llm_result = asyncio.run(LLMClient.generate_completion(prompt, temperature=0.7))
                if llm_result:
                    return llm_result.strip().strip('"')
        except Exception:
            pass

        # Dynamic high-converting fallback based on specific tone and real profile attributes
        tone_lower = tone.lower()
        if "short" in tone_lower:
            return (
                f"Hi {first_name}, came across your work in {candidate.field} at {candidate.company}. "
                f"I'm also working with {primary_skill} as an {user_role} and would love to connect!"
            )
        elif "casual" in tone_lower:
            return (
                f"Hi {first_name}, saw your profile and loved your work on {primary_skill} at {candidate.company}. "
                f"I'm also building in {candidate.field} — would be great to connect and follow your journey!"
            )
        elif "collaborat" in tone_lower or "partner" in tone_lower:
            return (
                f"Hi {first_name}, I'm an {user_role} building in the {candidate.field} space. "
                f"Your background with {primary_skill} at {candidate.company} caught my eye, and I'd love to connect to discuss potential synergy."
            )
        elif "mentor" in tone_lower:
            return (
                f"Hi {first_name}, I've been following the impactful work {candidate.company} is doing in {candidate.field}. "
                f"As someone developing my expertise in {primary_skill}, I'd be very grateful to connect and learn from your experience."
            )
        else: # Professional
            return (
                f"Hi {first_name}, I came across your profile and noticed your strong background with {primary_skill} at {candidate.company}. "
                f"As an {user_role} focused on {candidate.field}, I'd be glad to connect and exchange insights with fellow professionals in our domain."
            )

