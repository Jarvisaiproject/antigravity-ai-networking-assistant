from sqlalchemy.orm import Session
from src.database.models import User, UserPreference, Integration, IntegrationPermission
from src.database.session import SessionLocal, Base, engine

def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == 'user@antigravity.ai').first()
        if not user:
            user = User(email='user@antigravity.ai', password_hash='hashed_secret_pass_2026')
            db.add(user)
            db.commit()
            db.refresh(user)

        pref = db.query(UserPreference).filter(UserPreference.user_id == user.id).first()
        if not pref:
            pref = UserPreference(
                user_id=user.id,
                name='Aryan Gupta',
                current_role='AI Software Engineer',
                experience_level='3–5 years',
                skills=['Python', 'AI', 'FastAPI', 'LLMs'],
                industry='Artificial Intelligence',
                country='India',
                city='New Delhi',
                user_linkedin_url='https://www.linkedin.com/in/aryan-gupta-90b294330/',
                career_interests='Building scalable AI networking systems',
                preferred_communication_style='Professional & Direct',
                target_roles=[],
                target_companies=[]
            )
            db.add(pref)
            db.commit()

        if db.query(Integration).count() == 0:
            int1 = Integration(
                name='LinkedIn Connections.csv Importer',
                provider='Official LinkedIn Data Export',
                is_connected=True,
                capabilities_json=['LinkedIn Connections Import', 'Deep-Link Profile Sync'],
                last_sync=None
            )
            int2 = Integration(
                name='Official LinkedIn Developer API (OAuth 2.0)',
                provider='Official LinkedIn Developer API (OAuth 2.0)',
                is_connected=True,
                capabilities_json=['Official Profile Ingestion', 'OIDC Authentication', 'Post Management'],
                last_sync=None
            )
            db.add_all([int1, int2])
            db.commit()
    finally:
        db.close()

if __name__ == '__main__':
    seed_database()
