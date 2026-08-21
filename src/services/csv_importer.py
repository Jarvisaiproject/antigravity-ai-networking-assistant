import csv
import io
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from src.database.models import CandidateProfile, CandidateSource

class CSVImporterService:
    """
    CSV Import Engine.
    Workflow: Upload -> Validate -> Preview -> Detect Duplicates -> Show Errors -> Confirm -> Import.
    Supports official LinkedIn exported Connections.csv files and custom CSV formats.
    """

    REQUIRED_HEADERS_STANDARD = ["name", "role", "company", "location", "skills", "field"]
    REQUIRED_HEADERS_LINKEDIN = ["first name", "last name", "company", "position"]

    @classmethod
    def validate_and_preview(cls, db: Session, csv_content: str) -> Dict[str, Any]:
        reader = csv.DictReader(io.StringIO(csv_content))
        headers = [h.strip().lower() for h in (reader.fieldnames or [])]

        is_linkedin_export = "first name" in headers and "last name" in headers
        
        if not is_linkedin_export:
            missing_headers = [h for h in cls.REQUIRED_HEADERS_STANDARD if h not in headers]
            if missing_headers:
                return {
                    "valid": False,
                    "error": f"Missing CSV column headers: {', '.join(missing_headers)}. Standard columns required: {', '.join(cls.REQUIRED_HEADERS_STANDARD)}, or LinkedIn export columns: 'First Name', 'Last Name', 'Company', 'Position'.",
                    "rows": [],
                    "duplicates": [],
                    "invalid_rows": []
                }

        valid_rows = []
        invalid_rows = []
        duplicates = []

        existing_names = set(
            name.lower() for (name,) in db.query(CandidateProfile.name).all()
        )

        for idx, row in enumerate(reader, start=2):
            clean_row = {k.strip().lower(): v.strip() for k, v in row.items() if k}
            
            if is_linkedin_export:
                first_name = clean_row.get("first name", "")
                last_name = clean_row.get("last name", "")
                name = f"{first_name} {last_name}".strip()
                role = clean_row.get("position", "Professional")
                company = clean_row.get("company", "LinkedIn Network")
                linkedin_url = clean_row.get("url", f"https://www.linkedin.com/search/results/people/?keywords={name.replace(' ', '%20')}")
                location = clean_row.get("location", "Global")
                skills_list = ["Professional Networking", "Industry Expert"]
                field = clean_row.get("field", "Technology")
            else:
                name = clean_row.get("name", "")
                role = clean_row.get("role", "")
                company = clean_row.get("company", "Unknown")
                location = clean_row.get("location", "Global")
                linkedin_url = clean_row.get("url", clean_row.get("linkedin_url", f"https://www.linkedin.com/search/results/people/?keywords={name.replace(' ', '%20')}"))
                skills_raw = clean_row.get("skills", "")
                skills_list = [s.strip() for s in skills_raw.split(";") if s.strip()] if ";" in skills_raw else [s.strip() for s in skills_raw.split(",") if s.strip()]
                field = clean_row.get("field", "Software Engineering")

            if not name or not role:
                invalid_rows.append({
                    "line": idx,
                    "row_data": clean_row,
                    "error": "Missing candidate name or role"
                })
                continue

            parsed_candidate = {
                "name": name,
                "role": role,
                "company": company,
                "location": location,
                "country": clean_row.get("country", "Germany"),
                "city": clean_row.get("city", "Berlin"),
                "linkedin_url": linkedin_url,
                "skills": skills_list,
                "experience": clean_row.get("experience", "3–5 years"),
                "seniority": clean_row.get("seniority", "Mid-Senior"),
                "field": field,
                "industry": clean_row.get("industry", "Technology"),
                "source": "LinkedIn Connections Export" if is_linkedin_export else "CSV Import"
            }

            if name.lower() in existing_names:
                duplicates.append({
                    "line": idx,
                    "candidate": parsed_candidate,
                    "reason": f"Candidate '{name}' already exists in database."
                })
            else:
                valid_rows.append(parsed_candidate)

        return {
            "valid": True,
            "total_rows_parsed": len(valid_rows) + len(invalid_rows) + len(duplicates),
            "valid_count": len(valid_rows),
            "duplicate_count": len(duplicates),
            "invalid_count": len(invalid_rows),
            "preview_valid_rows": valid_rows[:10],
            "valid_rows": valid_rows,
            "duplicates": duplicates,
            "invalid_rows": invalid_rows
        }

    @classmethod
    def confirm_import(cls, db: Session, candidates_to_import: List[Dict[str, Any]]) -> Dict[str, Any]:
        imported_count = 0
        for c in candidates_to_import:
            profile = CandidateProfile(
                name=c["name"],
                role=c["role"],
                company=c["company"],
                location=c["location"],
                country=c.get("country", "Germany"),
                city=c.get("city", "Berlin"),
                linkedin_url=c.get("linkedin_url"),
                skills=c.get("skills", []),
                experience=c.get("experience", "3–5 years"),
                seniority=c.get("seniority", "Mid-Senior"),
                field=c.get("field", "Technology"),
                industry=c.get("industry", "Technology"),
                source=c.get("source", "CSV Import"),
                raw_data=c
            )
            db.add(profile)
            imported_count += 1

        source = db.query(CandidateSource).filter(CandidateSource.type == "csv").first()
        if source:
            source.records_count += imported_count

        db.commit()
        return {"status": "SUCCESS", "imported_count": imported_count}
