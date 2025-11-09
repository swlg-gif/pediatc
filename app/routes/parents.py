from fastapi import APIRouter, Depends, HTTPException, Form
from sqlalchemy.orm import Session
import random
import string

from app.database import get_db
from app.models import Parent, ParentChild, Patient

router = APIRouter()

def generate_password(length=6):
    """Генерация случайного пароля"""
    characters = string.digits
    return ''.join(random.choice(characters) for i in range(length))

@router.post("/api/parents")
async def create_parent(
    first_name: str = Form(...),
    last_name: str = Form(...),
    phone: str = Form(...),
    password: str = Form(None),
    db: Session = Depends(get_db)
):
    # Проверяем, нет ли уже родителя с таким телефоном
    existing_parent = db.query(Parent).filter(Parent.phone == phone).first()
    if existing_parent:
        raise HTTPException(status_code=400, detail="Parent with this phone already exists")
    
    # Генерируем пароль, если не предоставлен
    if not password:
        password = generate_password()
    
    parent = Parent(
        first_name=first_name,
        last_name=last_name,
        phone=phone,
        password=password
    )
    
    db.add(parent)
    db.commit()
    db.refresh(parent)
    
    return {
        "status": "success", 
        "parent_id": parent.id,
        "password": password  # Возвращаем пароль для отображения
    }

@router.post("/api/parents/{parent_id}/link-patient/{patient_id}")
async def link_parent_to_patient(
    parent_id: int,
    patient_id: int,
    db: Session = Depends(get_db)
):
    # Проверяем существование родителя и пациента
    parent = db.query(Parent).filter(Parent.id == parent_id).first()
    if not parent:
        raise HTTPException(status_code=404, detail="Parent not found")
    
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Проверяем, не привязан ли уже родитель к пациенту
    existing_link = db.query(ParentChild).filter(
        ParentChild.parent_id == parent_id,
        ParentChild.patient_id == patient_id
    ).first()
    
    if existing_link:
        raise HTTPException(status_code=400, detail="Parent already linked to patient")
    
    link = ParentChild(
        parent_id=parent_id,
        patient_id=patient_id
    )
    
    db.add(link)
    db.commit()
    
    return {"status": "success"}

@router.put("/api/parents/{parent_id}/password")
async def change_parent_password(
    parent_id: int,
    new_password: str = Form(...),
    db: Session = Depends(get_db)
):
    parent = db.query(Parent).filter(Parent.id == parent_id).first()
    if not parent:
        raise HTTPException(status_code=404, detail="Parent not found")
    
    parent.password = new_password
    db.commit()
    
    return {"status": "success"}

@router.get("/api/parents/{parent_id}/patients")
async def get_parent_patients(parent_id: int, db: Session = Depends(get_db)):
    links = db.query(ParentChild).filter(ParentChild.parent_id == parent_id).all()
    
    patients = []
    for link in links:
        patient = db.query(Patient).filter(Patient.id == link.patient_id).first()
        if patient:
            patients.append({
                "id": patient.id,
                "first_name": patient.first_name,
                "last_name": patient.last_name,
                "birth_date": patient.birth_date.isoformat() if patient.birth_date else None,
                "status": patient.status
            })
    
    return patients

@router.delete("/api/parents/{parent_id}/unlink-patient/{patient_id}")
async def unlink_parent_from_patient(
    parent_id: int,
    patient_id: int,
    db: Session = Depends(get_db)
):
    link = db.query(ParentChild).filter(
        ParentChild.parent_id == parent_id,
        ParentChild.patient_id == patient_id
    ).first()
    
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")
    
    db.delete(link)
    db.commit()
    
    return {"status": "success"}