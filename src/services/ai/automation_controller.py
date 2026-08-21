from typing import Dict, Any, List
from sqlalchemy.orm import Session
from src.database.models import (
    CandidateProfile, CandidateScore, SavedCandidate, MessageDraft,
    FollowUp, Activity, AutomationSession, UserPreference
)
from src.services.ai.analyzer import AIProfileAnalyzer
from src.services.ai.matcher import AIMatchEngine
from src.services.ai.generator import AIMessageGenerator
from src.services.ai.followup_assistant import AIFollowUpAssistant

class AIAutomationController:
    """
    Coordinates autonomous AI workflow execution for individual tasks during AUTOMATE mode sessions.
    Executes profile analysis, match scoring, criteria filtering, candidate saving, draft generation,
    and follow-up recommendation without requiring user manual intervention.
    """

    @staticmethod
    def process_candidate_autonomously(
        db: Session,
        candidate: CandidateProfile,
        session: AutomationSession,
        preferences: UserPreference
    ) -> Dict[str, Any]:
        results = {}

        # 1. Analyze profile
        analysis = AIProfileAnalyzer.analyze_profile(candidate)
        results["analysis"] = analysis

        # 2. Calculate AI Match Score
        score_data = AIMatchEngine.calculate_match(candidate, preferences)
        results["score"] = score_data

        existing_score = db.query(CandidateScore).filter(CandidateScore.candidate_id == candidate.id).first()
        if not existing_score:
            db_score = CandidateScore(
                candidate_id=candidate.id,
                total_score=score_data["total_score"],
                field_match=score_data["field_match"],
                role_match=score_data["role_match"],
                skills_match=score_data["skills_match"],
                industry_match=score_data["industry_match"],
                experience_match=score_data["experience_match"],
                company_match=score_data["company_match"],
                location_match=score_data["location_match"],
                explanation=score_data["explanation"],
                breakdown_json=score_data["breakdown_json"]
            )
            db.add(db_score)
            db.commit()

        min_score = session.criteria_json.get("min_match_score", 80.0)
        is_relevant = score_data["total_score"] >= min_score
        results["is_relevant"] = is_relevant

        if is_relevant:
            # 3. Save Candidate
            saved = db.query(SavedCandidate).filter(
                SavedCandidate.user_id == preferences.user_id,
                SavedCandidate.candidate_id == candidate.id
            ).first()

            if not saved:
                saved = SavedCandidate(
                    user_id=preferences.user_id,
                    candidate_id=candidate.id,
                    status="SAVED",
                    note=f"Autonomously processed in Session #{session.id}"
                )
                db.add(saved)
                db.commit()
                session.candidates_saved += 1

            # 4. Generate Personalized Message
            msg_text = AIMessageGenerator.generate_message(candidate, preferences, tone="Professional")
            draft = db.query(MessageDraft).filter(
                MessageDraft.candidate_id == candidate.id,
                MessageDraft.status == "DRAFT"
            ).first()
            if not draft:
                draft = MessageDraft(
                    candidate_id=candidate.id,
                    text=msg_text,
                    tone="Professional",
                    status="DRAFT"
                )
                db.add(draft)
                db.commit()
                session.messages_generated += 1
            results["message"] = draft.text

            # 5. Create Follow-up Recommendation
            followup_rec = AIFollowUpAssistant.create_followup_recommendation(candidate, preferences=preferences)
            existing_fup = db.query(FollowUp).filter(FollowUp.candidate_id == candidate.id).first()
            if not existing_fup:
                fup = FollowUp(
                    candidate_id=candidate.id,
                    last_contact_date=followup_rec["last_contact_date"],
                    followup_date=followup_rec["followup_date"],
                    reason=followup_rec["reason"],
                    suggested_message=followup_rec["suggested_message"],
                    status=followup_rec["status"]
                )
                db.add(fup)
                db.commit()

            # 6. Log Activity Stream Item
            act = Activity(
                session_id=session.id,
                icon="⭐",
                action_type="CANDIDATE_MATCHED",
                message=f"Autonomous processing complete: {candidate.name} ({score_data['total_score']}% Match) - Draft message & follow-up recommendation saved.",
                metadata_json={
                    "candidate_id": candidate.id,
                    "candidate_name": candidate.name,
                    "score": score_data["total_score"]
                }
            )
            db.add(act)
            db.commit()

        session.candidates_processed += 1
        if score_data["total_score"] >= min_score:
            session.high_matches += 1

        db.commit()
        return results
