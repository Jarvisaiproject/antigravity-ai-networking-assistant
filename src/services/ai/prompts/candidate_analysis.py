"""
Structured Prompt Template: Candidate Profile Analysis & Multi-Factor Match Evaluation.
Enforces non-hallucination, strict criteria scoring, and factual rationale.
"""

CANDIDATE_ANALYSIS_PROMPT = """
You are an expert AI Networking Assistant analyzing professional profiles for targeted networking.

USER PROFILE & PREFERENCES:
- Name: {user_name}
- Current Role: {user_role}
- Experience Level: {user_experience}
- Core Skills: {user_skills}
- Target Industry: {user_industry}
- Location: {user_city}, {user_country}
- Networking Goals: {user_goals}
- Target Roles: {user_target_roles}
- Target Companies: {user_target_companies}

CANDIDATE PROFILE TO EVALUATE:
- Name: {candidate_name}
- Current Role: {candidate_role}
- Company: {candidate_company}
- Location: {candidate_location}
- Skills: {candidate_skills}
- Experience Level: {candidate_experience}
- Industry / Field: {candidate_field} / {candidate_industry}

EVALUATION INSTRUCTIONS:
Evaluate match compatibility across the following 7 dimensions (0 to 100%):
1. Field Match
2. Role Match
3. Skills Match
4. Industry Match
5. Experience Match
6. Company Match
7. Location Match

RULES:
- Never hallucinate candidate background or experience.
- The overall match score is an AI recommendation based on legitimate criteria alignment.
- Provide a concise 2-sentence rationale explaining "Why this person?" for the user.

OUTPUT STRUCTURE:
{{
  "total_score": float,
  "breakdown": {{
    "field_match": float,
    "role_match": float,
    "skills_match": float,
    "industry_match": float,
    "experience_match": float,
    "company_match": float,
    "location_match": float
  }},
  "explanation": "string"
}}
"""
