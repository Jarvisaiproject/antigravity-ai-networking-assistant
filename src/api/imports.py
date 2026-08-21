from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Body
from sqlalchemy.orm import Session
from src.database.session import get_db
from src.services.csv_importer import CSVImporterService

router = APIRouter(prefix="/api/imports", tags=["Imports"])

@router.post("/csv/preview")
async def preview_csv_upload(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Invalid file type. Only CSV files are supported.")

    contents = await file.read()
    csv_str = contents.decode('utf-8-sig', errors='replace')

    result = CSVImporterService.validate_and_preview(db, csv_str)
    return result

@router.post("/csv/confirm")
def confirm_csv_import(payload: List[Dict[str, Any]] = Body(...), db: Session = Depends(get_db)):
    if not payload:
        raise HTTPException(status_code=400, detail="No candidate data provided for import.")

    res = CSVImporterService.confirm_import(db, payload)
    return res
