from typing import Dict, Any, List, Optional
from src.database.models import UserPreference

class AIPostGenerator:
    """
    Generates high-engagement professional LinkedIn posts tailored for Aryan Gupta (AI Software Engineer).
    Provides structured post copies with hooks, insights, call-to-actions, and hashtags.
    """

    @staticmethod
    def generate_post(
        topic: str,
        user_pref: Optional[UserPreference] = None,
        post_type: str = "Tech Insight",
        tone: str = "Insightful"
    ) -> Dict[str, Any]:
        user_name = user_pref.name if user_pref else "Aryan Gupta"
        role = user_pref.current_role if user_pref else "AI Software Engineer"

        hashtags = ["#AI", "#Python", "#FastAPI", "#SoftwareEngineering", "#TechCommunity", "#MachineLearning"]

        if post_type.lower() == "project showcase" or "project" in topic.lower():
            content = (
                f"🚀 Excited to share what I've been building!\n\n"
                f"I just launched a new project focusing on: {topic}.\n\n"
                f"💡 Key Highlights & Engineering Choices:\n"
                f"• Built with Python, FastAPI, and modular AI agent architecture.\n"
                f"• Designed for high reliability, clean separation of concerns, and instant performance.\n"
                f"• Solves real-world developer productivity bottlenecks without extra overhead.\n\n"
                f"Building in public is one of the best ways to learn and level up. Would love to hear your thoughts and feedback!\n\n"
                f"What tech stack are you building with right now?\n\n"
                f"{' '.join(hashtags)}"
            )
        elif tone.lower() == "storytelling" or "milestone" in post_type.lower():
            content = (
                f"💡 A quick lesson I learned recently while building AI systems...\n\n"
                f"When working on {topic}, I realized that complexity isn't always the answer. "
                f"Simplifying your system boundaries and focusing on clean execution makes all the difference.\n\n"
                f"Key Takeaways:\n"
                f"1. Focus on core problem-solving over flashy features.\n"
                f"2. Build modular code that other engineers can easily understand and extend.\n"
                f"3. Continuously iterate based on real feedback.\n\n"
                f"Agree or disagree? Let's connect and discuss in the comments below!\n\n"
                f"{' '.join(hashtags)}"
            )
        else: # Default Tech Insight
            content = (
                f"⚡ Technical Insight: {topic}\n\n"
                f"As an {role}, one topic I've been deeply exploring recently is {topic}.\n\n"
                f"Here are 3 actionable insights every engineer should know:\n"
                f"1. Modular architecture beats monolithic scripts every single time.\n"
                f"2. Strict schema validation (Pydantic / FastAPI) prevents 90% of runtime errors.\n"
                f"3. Autonomous workflows work best when paired with explicit user control boundaries.\n\n"
                f"How are you approaching {topic} in your engineering workflow?\n\n"
                f"{' '.join(hashtags)}"
            )

        return {
            "topic": topic,
            "content": content,
            "post_type": post_type,
            "tone": tone,
            "hashtags": hashtags,
            "composer_url": "https://www.linkedin.com/feed/?shareActive=true"
        }
