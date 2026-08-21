import csv
import io
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from src.database.models import CandidateProfile, CandidateSource

class CSVImporterService:
    """
    CSV Import Engine.
    Workflow: Upload -> Validate -> Preview -> Detect Duplicates -> Show Errors -> Confirm -> Import.
    Never silently discards invalid data.
    """

    REQUIRED_HEADERS = ["name", "role", "company", "location", "skills", "field"]

    @classmethod
    def validate_and_preview(cls, db: Session, csv_content: str) -> Dict[str, Any]:
        reader = csv.DictReader(io.StringIO(csv_content))
        headers = [h.strip().lower() for h in (reader.fieldnames or [])]

        missing_headers = [h for h in cls.REQUIRED_HEADERS if h not in headers]
        if missing_headers:
            return {
                "valid": False,
                "error": f"Missing required CSV column headers: {', '.join(missing_headers)}. Required columns are: {', '.join(cls.REQUIRED_HEADERS)}.",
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

        for idx, row in enumerate(reader, start=2): # 1-indexed row line
            clean_row = {k.strip().lower(): v.strip() for k, v in row.items() if k}
            
            # Validation
            if not clean_row.get("name") or not clean_row.get("role"):
                invalid_rows.append({
                    "line": idx,
                    "row_data": clean_row,
                    "error": "Missing candidate name or role"
                })
                continue

            skills_raw = clean_row.get("skills", "")
            skills_list = [s.strip() for s in skills_raw.split(";") if s.strip()] if ";" in skills_raw else [s.strip() for s in skills_raw.split(",") if s.strip()]

            parsed_candidate = {
                "name": clean_row.get("name"),
                "role": clean_row.get("role"),
                "company": clean_row.get("company", "Unknown"),
                "location": clean_row.get("location", "Global"),
                "country": clean_row.get("country", "Germany"),
                "city": clean_row.get("city", "Berlin"),
                "skills": skills_list,
                "experience": clean_row.get("experience", "3–5 years"),
                "seniority": clean_row.get("seniority", "Mid-Senior"),
                "field": clean_row.get("field", "Software Engineering"),
                "industry": clean_row.get("industry", "Technology"),
                "source": "CSV Import"
            }

            # Duplicate Check
            if clean_row.get("name").lower() in existing_names:
                duplicates.append({
                    "line": idx,
                    "candidate": parsed_candidate,
                    "reason": f"Candidate '{clean_row.get('name')}' already exists in database."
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
                skills=c.get("skills", []),
                experience=c.get("experience", "3–5 years"),
                seniority=c.get("seniority", "Mid-Senior"),
                field=c.get("field", "Technology"),
                industry=c.get("industry", "Technology"),
                source="CSV Import",
                raw_data=c
            )
            db.add(profile)
            imported_count += 1

        source = db.query(CandidateSource).filter(CandidateSource.type == "csv").first()
        if source:
            source.records_count += imported_count

        db.commit()
        return {"status": "SUCCESS", "imported_count": imported_count}
