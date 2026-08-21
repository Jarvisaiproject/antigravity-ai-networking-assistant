from sqlalchemy.orm import Session
from src.database.models import (
    User, UserPreference, NetworkingGoal, CandidateProfile, CandidateScore,
    SavedCandidate, CandidateSource, Integration, IntegrationPermission, LinkedInPost
)
from src.database.session import SessionLocal, Base, engine

def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # 1. Create / Update Primary User: Aryan Gupta
        user = db.query(User).filter(User.email == "user@antigravity.ai").first()
        if not user:
            user = User(email="user@antigravity.ai", password_hash="hashed_secret_pass_2026")
            db.add(user)
            db.commit()
            db.refresh(user)

        pref = db.query(UserPreference).filter(UserPreference.user_id == user.id).first()
        if not pref:
            pref = UserPreference(user_id=user.id)

        pref.name = "Aryan Gupta"
        pref.current_role = "AI Software Engineer"
        pref.experience_level = "3–5 years"
        pref.skills = ["Python", "AI", "FastAPI", "LLMs", "PyTorch", "Software Development"]
        pref.industry = "Artificial Intelligence"
        pref.country = "India"
        pref.city = "New Delhi"
        pref.user_linkedin_url = "https://www.linkedin.com/in/aryan-gupta-90b294330/"
        pref.career_interests = "Building scalable AI networking systems, LLM agents, and full-stack software development"
        pref.preferred_communication_style = "Professional & Direct"
        pref.target_roles = ["Senior AI Engineer", "Tech Lead", "Co-Founder", "Lead Backend Developer"]
        pref.target_companies = ["XYZ Tech", "Aleph Alpha", "DeepMind", "Celonis", "SAP"]

        db.add(pref)

        # 2. Seed Goals
        existing_goals = db.query(NetworkingGoal).filter(NetworkingGoal.user_id == user.id).count()
        if existing_goals == 0:
            goals = [
                "Find mentors",
                "Find collaborators",
                "Meet developers",
                "Meet founders",
                "Build industry connections"
            ]
            for g in goals:
                db.add(NetworkingGoal(user_id=user.id, goal_name=g))

        db.commit()

        # 3. Seed Sample LinkedIn Post History for Aryan Gupta
        if db.query(LinkedInPost).count() == 0:
            p1 = LinkedInPost(
                user_id=user.id,
                topic="Building Autonomous AI Agents with FastAPI & Python",
                content=(
                    "⚡ Technical Insight: Building Autonomous AI Agents with FastAPI & Python\n\n"
                    "As an AI Software Engineer, one topic I've been deeply exploring recently is agentic system design.\n\n"
                    "Here are 3 actionable engineering principles I follow:\n"
                    "1. Strictly isolate MANUAL user-controlled workflows from AUTOMATE autonomous task queues.\n"
                    "2. Enforce Pydantic schema validation at every API boundary.\n"
                    "3. Always provide 1-click deep-links to official platform workflows.\n\n"
                    "What architecture pattern do you use for your AI microservices?\n\n"
                    "#AI #Python #FastAPI #SoftwareEngineering #AgenticAI #MachineLearning"
                ),
                post_type="Tech Insight",
                tone="Insightful",
                hashtags=["#AI", "#Python", "#FastAPI", "#SoftwareEngineering"],
                status="PUBLISHED"
            )
            p2 = LinkedInPost(
                user_id=user.id,
                topic="Launching ANTIGRAVITY AI Networking Assistant",
                content=(
                    "🚀 Excited to announce my latest project: ANTIGRAVITY AI Networking Assistant!\n\n"
                    "It's a production-ready web application built with FastAPI, SQLite, and Tailwind CSS designed to solve professional candidate discovery, AI match scoring, and automated networking workflows.\n\n"
                    "💡 Highlights:\n"
                    "• 👤 MANUAL Mode: 100% user-controlled candidate review and direct LinkedIn profile deep-linking.\n"
                    "• 🤖 AUTOMATE Mode: Autonomous background task engine with PAUSE, RESUME & CANCEL state safety.\n"
                    "• 📥 Native LinkedIn Connections.csv data import engine.\n\n"
                    "Open-source and built for performance! Check it out on GitHub.\n\n"
                    "#OpenSource #Python #FastAPI #AI #BuildInPublic #Productivity"
                ),
                post_type="Project Showcase",
                tone="Storytelling",
                hashtags=["#OpenSource", "#Python", "#FastAPI", "#AI"],
                status="PUBLISHED"
            )
            p3 = LinkedInPost(
                user_id=user.id,
                topic="Lessons Learned from Scaling Microservices",
                content=(
                    "💡 A quick lesson I learned while scaling backend microservices:\n\n"
                    "Never guess system behavior without observing clean logs and schema definitions. "
                    "Refactoring code with strict Pydantic models saved our team hours of debugging.\n\n"
                    "What's your #1 rule for backend reliability?\n\n"
                    "#SoftwareEngineering #BackendDevelopment #Python #CleanCode"
                ),
                post_type="Tech Insight",
                tone="Punchy",
                hashtags=["#SoftwareEngineering", "#BackendDevelopment", "#Python"],
                status="PUBLISHED"
            )
            db.add_all([p1, p2, p3])
            db.commit()

        # 4. Seed Candidate Sources
        if db.query(CandidateSource).count() == 0:
            db.add(CandidateSource(name="Manual Web Entry", type="manual", status="ACTIVE", records_count=12))
            db.add(CandidateSource(name="LinkedIn Connections CSV", type="csv", status="ACTIVE", records_count=45))
            db.add(CandidateSource(name="Official GitHub & Tech Partner API", type="official_api", status="ACTIVE", records_count=30))
            db.commit()

        # 5. Seed Candidate Profiles & Pre-calculated Match Scores
        if db.query(CandidateProfile).count() == 0:
            candidates_data = [
                {
                    "name": "Rahul Sharma",
                    "role": "Software Engineer @ XYZ",
                    "company": "XYZ Tech",
                    "location": "Berlin, Germany",
                    "country": "Germany",
                    "city": "Berlin",
                    "linkedin_url": "https://www.linkedin.com/in/rahulsharma-ai",
                    "skills": ["Python", "AI", "FastAPI", "LLMs"],
                    "experience": "3–5 years",
                    "seniority": "Senior",
                    "field": "AI / Machine Learning",
                    "industry": "Artificial Intelligence",
                    "source": "LinkedIn Connections Export",
                    "score": 92.0,
                    "field_match": 95.0,
                    "role_match": 90.0,
                    "skills_match": 94.0,
                    "industry_match": 88.0,
                    "experience_match": 91.0,
                    "company_match": 92.0,
                    "location_match": 100.0,
                    "explanation": "Strong overlap with Aryan Gupta's AI and backend networking goals. Rahul leads FastAPI microservices development at XYZ Tech."
                },
                {
                    "name": "Elena Rostova",
                    "role": "Senior AI Architect",
                    "company": "Aleph Alpha",
                    "location": "Munich, Germany",
                    "country": "Germany",
                    "city": "Munich",
                    "linkedin_url": "https://www.linkedin.com/in/elenarostova-ai",
                    "skills": ["Python", "PyTorch", "LLMs", "Distributed Systems"],
                    "experience": "5–10 years",
                    "seniority": "Lead",
                    "field": "AI / Machine Learning",
                    "industry": "Artificial Intelligence",
                    "source": "LinkedIn Connections Export",
                    "score": 96.0,
                    "field_match": 98.0,
                    "role_match": 95.0,
                    "skills_match": 96.0,
                    "industry_match": 95.0,
                    "experience_match": 94.0,
                    "company_match": 95.0,
                    "location_match": 90.0,
                    "explanation": "Outstanding domain fit for Aryan! Elena specializes in high-throughput LLM serving infrastructure and foundation models."
                },
                {
                    "name": "Marcus Vance",
                    "role": "Co-founder & CTO",
                    "company": "Cognitive Scale",
                    "location": "Berlin, Germany",
                    "country": "Germany",
                    "city": "Berlin",
                    "linkedin_url": "https://www.linkedin.com/in/marcusvance-cto",
                    "skills": ["AI", "Python", "FastAPI", "Startup Scaling"],
                    "experience": "5–10 years",
                    "seniority": "Executive / Founder",
                    "field": "AI / Machine Learning",
                    "industry": "Artificial Intelligence",
                    "source": "LinkedIn Connections Export",
                    "score": 89.0,
                    "field_match": 92.0,
                    "role_match": 85.0,
                    "skills_match": 90.0,
                    "industry_match": 90.0,
                    "experience_match": 88.0,
                    "company_match": 85.0,
                    "location_match": 100.0,
                    "explanation": "High alignment with Aryan's founder & mentorship goals. Marcus scales early-stage AI ventures."
                },
                {
                    "name": "Sophia Chen",
                    "role": "Lead Backend Engineer",
                    "company": "Celonis",
                    "location": "Munich, Germany",
                    "country": "Germany",
                    "city": "Munich",
                    "linkedin_url": "https://www.linkedin.com/in/sophiachen-backend",
                    "skills": ["Python", "FastAPI", "Docker", "Kubernetes"],
                    "experience": "3–5 years",
                    "seniority": "Senior",
                    "field": "Software Development",
                    "industry": "Enterprise Software",
                    "source": "Manual Entry",
                    "score": 85.0,
                    "field_match": 85.0,
                    "role_match": 92.0,
                    "skills_match": 88.0,
                    "industry_match": 80.0,
                    "experience_match": 90.0,
                    "company_match": 85.0,
                    "location_match": 90.0,
                    "explanation": "Solid backend alignment! Sophia designs scalable microservices architectures using Python and FastAPI."
                },
                {
                    "name": "David Lindqvist",
                    "role": "Principal ML Engineer",
                    "company": "SAP AI Labs",
                    "location": "Hamburg, Germany",
                    "country": "Germany",
                    "city": "Hamburg",
                    "linkedin_url": "https://www.linkedin.com/in/davidlindqvist-ml",
                    "skills": ["Python", "PyTorch", "MLOps", "FastAPI"],
                    "experience": "10+ years",
                    "seniority": "Principal",
                    "field": "AI / Machine Learning",
                    "industry": "Artificial Intelligence",
                    "source": "Official API",
                    "score": 91.0,
                    "field_match": 95.0,
                    "role_match": 90.0,
                    "skills_match": 92.0,
                    "industry_match": 90.0,
                    "experience_match": 88.0,
                    "company_match": 90.0,
                    "location_match": 85.0,
                    "explanation": "Excellent match for learning from experts. David has over a decade of production ML deployment experience."
                },
                {
                    "name": "Amina Al-Mansoor",
                    "role": "Talent Acquisition Specialist - AI",
                    "company": "DeepMind",
                    "location": "Berlin, Germany",
                    "country": "Germany",
                    "city": "Berlin",
                    "linkedin_url": "https://www.linkedin.com/in/aminaalmansoor-recruiter",
                    "skills": ["AI Recruiting", "Talent Sourcing", "Tech Hiring"],
                    "experience": "5–10 years",
                    "seniority": "Lead",
                    "field": "AI / Machine Learning",
                    "industry": "Artificial Intelligence",
                    "source": "Official API",
                    "score": 87.0,
                    "field_match": 90.0,
                    "role_match": 80.0,
                    "skills_match": 75.0,
                    "industry_match": 95.0,
                    "experience_match": 90.0,
                    "company_match": 98.0,
                    "location_match": 100.0,
                    "explanation": "Direct match for Aryan's recruiter networking goals at target company DeepMind."
                }
            ]

            for c in candidates_data:
                profile = CandidateProfile(
                    name=c["name"],
                    role=c["role"],
                    company=c["company"],
                    location=c["location"],
                    country=c["country"],
                    city=c["city"],
                    linkedin_url=c["linkedin_url"],
                    skills=c["skills"],
                    experience=c["experience"],
                    seniority=c["seniority"],
                    field=c["field"],
                    industry=c["industry"],
                    source=c["source"],
                    raw_data=c
                )
                db.add(profile)
                db.commit()
                db.refresh(profile)

                score = CandidateScore(
                    candidate_id=profile.id,
                    total_score=c["score"],
                    field_match=c["field_match"],
                    role_match=c["role_match"],
                    skills_match=c["skills_match"],
                    industry_match=c["industry_match"],
                    experience_match=c["experience_match"],
                    company_match=c["company_match"],
                    location_match=c["location_match"],
                    explanation=c["explanation"],
                    breakdown_json={
                        "Field": c["field_match"],
                        "Skills": c["skills_match"],
                        "Role": c["role_match"],
                        "Industry": c["industry_match"],
                        "Experience": c["experience_match"],
                        "Company": c["company_match"],
                        "Location": c["location_match"]
                    }
                )
                db.add(score)
                db.commit()

        # 6. Seed Integrations
        if db.query(Integration).count() == 0:
            int1 = Integration(
                name="LinkedIn Connections.csv Importer",
                provider="Official LinkedIn Data Export",
                is_connected=True,
                capabilities_json=["LinkedIn Connections Import", "Deep-Link Profile Sync", "Duplicate Resolution"],
                last_sync=None
            )
            int2 = Integration(
                name="Official Webhook & Partner API",
                provider="REST Endpoint",
                is_connected=True,
                capabilities_json=["Real-time Candidate Ingestion", "Read Public Profiles"],
                last_sync=None
            )
            int3 = Integration(
                name="Email Notification & Webhook Dispatcher",
                provider="SMTP / Webhook",
                is_connected=True,
                capabilities_json=["Draft Export", "Action Notifications"],
                last_sync=None
            )
            db.add_all([int1, int2, int3])
            db.commit()

            p1 = IntegrationPermission(integration_id=int1.id, permission_name="Read File System CSV", granted=True)
            p2 = IntegrationPermission(integration_id=int2.id, permission_name="Ingest Candidate Streams", granted=True)
            p3 = IntegrationPermission(integration_id=int3.id, permission_name="Send Webhook Alerts", granted=True)
            db.add_all([p1, p2, p3])
            db.commit()

    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
    print("Database successfully seeded for Aryan Gupta.")
