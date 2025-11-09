from fastapi import APIRouter, Depends, HTTPException, Form
from sqlalchemy.orm import Session
from datetime import datetime, date, timedelta
from typing import Optional

from app.database import get_db
from app.models import PatientNote, PatientReminder, Patient

router = APIRouter()

# Заметки пациента
@router.post("/api/patients/{patient_id}/notes")
async def create_patient_note(
    patient_id: int,
    note_text: str = Form(...),
    author: str = Form("doctor"),
    db: Session = Depends(get_db)
):
    # Проверяем существование пациента
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    note = PatientNote(
        patient_id=patient_id,
        note_text=note_text,
        author=author,
        created_at=datetime.now()
    )
    
    db.add(note)
    db.commit()
    db.refresh(note)
    
    return {"status": "success", "note_id": note.id}

@router.get("/api/patients/{patient_id}/notes")
async def get_patient_notes(patient_id: int, db: Session = Depends(get_db)):
    notes = db.query(PatientNote).filter(PatientNote.patient_id == patient_id).order_by(PatientNote.created_at.desc()).all()
    
    return [{
        "id": note.id,
        "note_text": note.note_text,
        "author": note.author,
        "created_at": note.created_at.isoformat()
    } for note in notes]

@router.delete("/api/notes/{note_id}")
async def delete_patient_note(note_id: int, db: Session = Depends(get_db)):
    note = db.query(PatientNote).filter(PatientNote.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    
    db.delete(note)
    db.commit()
    
    return {"status": "success"}

# Напоминания пациента
@router.post("/api/patients/{patient_id}/reminders")
async def create_patient_reminder(
    patient_id: int,
    reminder_text: str = Form(...),
    reminder_date: str = Form(...),
    reminder_time: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    reminder_date_obj = datetime.strptime(reminder_date, "%Y-%m-%d").date()
    reminder_time_obj = None
    if reminder_time:
        reminder_time_obj = datetime.strptime(reminder_time, "%H:%M").time()
    
    reminder = PatientReminder(
        patient_id=patient_id,
        reminder_text=reminder_text,
        reminder_date=reminder_date_obj,
        reminder_time=reminder_time_obj,
        created_at=datetime.now()
    )
    
    db.add(reminder)
    db.commit()
    db.refresh(reminder)
    
    return {"status": "success", "reminder_id": reminder.id}

@router.get("/api/patients/{patient_id}/reminders")
async def get_patient_reminders(patient_id: int, db: Session = Depends(get_db)):
    reminders = db.query(PatientReminder).filter(PatientReminder.patient_id == patient_id).order_by(PatientReminder.reminder_date).all()
    
    return [{
        "id": reminder.id,
        "reminder_text": reminder.reminder_text,
        "reminder_date": reminder.reminder_date.isoformat(),
        "reminder_time": reminder.reminder_time.strftime('%H:%M') if reminder.reminder_time else None,
        "is_completed": reminder.is_completed,
        "created_at": reminder.created_at.isoformat()
    } for reminder in reminders]

@router.put("/api/reminders/{reminder_id}/complete")
async def complete_reminder(reminder_id: int, db: Session = Depends(get_db)):
    reminder = db.query(PatientReminder).filter(PatientReminder.id == reminder_id).first()
    if not reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")
    
    reminder.is_completed = True
    db.commit()
    
    return {"status": "success"}

@router.delete("/api/reminders/{reminder_id}")
async def delete_reminder(reminder_id: int, db: Session = Depends(get_db)):
    reminder = db.query(PatientReminder).filter(PatientReminder.id == reminder_id).first()
    if not reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")
    
    db.delete(reminder)
    db.commit()
    
    return {"status": "success"}