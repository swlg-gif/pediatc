from fastapi import APIRouter, Depends, HTTPException, Form
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import PatientTag, PatientTagAssociation, Patient

router = APIRouter()

# Теги
@router.post("/api/tags")
async def create_tag(
    name: str = Form(...),
    color: str = Form("#3b82f6"),
    db: Session = Depends(get_db)
):
    tag = PatientTag(
        name=name,
        color=color
    )
    
    db.add(tag)
    db.commit()
    db.refresh(tag)
    
    return {"status": "success", "tag_id": tag.id}

@router.get("/api/tags")
async def get_tags(db: Session = Depends(get_db)):
    tags = db.query(PatientTag).all()
    
    return [{
        "id": tag.id,
        "name": tag.name,
        "color": tag.color
    } for tag in tags]

@router.post("/api/patients/{patient_id}/tags/{tag_id}")
async def add_tag_to_patient(
    patient_id: int,
    tag_id: int,
    db: Session = Depends(get_db)
):
    # Проверяем существование пациента и тега
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    tag = db.query(PatientTag).filter(PatientTag.id == tag_id).first()
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    
    # Проверяем, не привязан ли уже тег
    existing_association = db.query(PatientTagAssociation).filter(
        PatientTagAssociation.patient_id == patient_id,
        PatientTagAssociation.tag_id == tag_id
    ).first()
    
    if existing_association:
        raise HTTPException(status_code=400, detail="Tag already assigned to patient")
    
    association = PatientTagAssociation(
        patient_id=patient_id,
        tag_id=tag_id
    )
    
    db.add(association)
    db.commit()
    
    return {"status": "success"}

@router.get("/api/patients/{patient_id}/tags")
async def get_patient_tags(patient_id: int, db: Session = Depends(get_db)):
    associations = db.query(PatientTagAssociation).filter(PatientTagAssociation.patient_id == patient_id).all()
    
    tags = []
    for association in associations:
        tag = db.query(PatientTag).filter(PatientTag.id == association.tag_id).first()
        if tag:
            tags.append({
                "id": tag.id,
                "name": tag.name,
                "color": tag.color
            })
    
    return tags

@router.delete("/api/patients/{patient_id}/tags/{tag_id}")
async def remove_tag_from_patient(
    patient_id: int,
    tag_id: int,
    db: Session = Depends(get_db)
):
    association = db.query(PatientTagAssociation).filter(
        PatientTagAssociation.patient_id == patient_id,
        PatientTagAssociation.tag_id == tag_id
    ).first()
    
    if not association:
        raise HTTPException(status_code=404, detail="Tag association not found")
    
    db.delete(association)
    db.commit()
    
    return {"status": "success"}