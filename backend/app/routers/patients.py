import secrets
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas
from app.routers.auth import get_current_user
from app.services import anonymization
from app.services.audit import log_action

router = APIRouter(
    prefix="/api/patients",
    tags=["患者管理"],
    dependencies=[Depends(get_current_user)],
)


def _patient_to_response(patient: models.Patient) -> schemas.PatientResponse:
    return schemas.PatientResponse(
        id=patient.id,
        pseudonym_id=patient.pseudonym_id,
        display_name=anonymization.mask_name(anonymization.decrypt(patient.encrypted_name)),
        display_phone=anonymization.mask_phone(anonymization.decrypt(patient.encrypted_phone)),
        gender=patient.gender,
        age=patient.age,
        data_level=patient.data_level,
        informed_consent=patient.informed_consent,
        allergy_history=patient.allergy_history,
        past_history=patient.past_history,
        created_at=patient.created_at,
        updated_at=patient.updated_at,
    )


def _patient_to_decrypt_response(patient: models.Patient) -> schemas.PatientDecryptResponse:
    return schemas.PatientDecryptResponse(
        id=patient.id,
        pseudonym_id=patient.pseudonym_id,
        name=anonymization.decrypt(patient.encrypted_name),
        phone=anonymization.decrypt(patient.encrypted_phone),
        id_card=anonymization.decrypt(patient.encrypted_id_card),
        medical_insurance=anonymization.decrypt(patient.encrypted_medical_insurance),
        gender=patient.gender,
        age=patient.age,
        data_level=patient.data_level,
        informed_consent=patient.informed_consent,
        allergy_history=patient.allergy_history,
        past_history=patient.past_history,
    )


@router.get("", response_model=List[schemas.PatientResponse])
def list_patients(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    patients = db.query(models.Patient).order_by(models.Patient.created_at.desc()).offset(skip).limit(limit).all()
    log_action(db, current_user, "LIST_PATIENTS", "查询患者列表", None)
    return [_patient_to_response(p) for p in patients]


@router.get("/{patient_id}", response_model=schemas.PatientResponse)
def get_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    patient = db.query(models.Patient).filter(models.Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="患者不存在")
    log_action(db, current_user, "VIEW_PATIENT", f"查看患者 {patient.pseudonym_id}", patient_id)
    return _patient_to_response(patient)


@router.get("/{patient_id}/decrypt", response_model=schemas.PatientDecryptResponse)
def decrypt_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """解密查看完整患者信息，会记录审计日志。"""
    patient = db.query(models.Patient).filter(models.Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="患者不存在")
    log_action(db, current_user, "DECRYPT_PATIENT", f"解密查看患者 {patient.pseudonym_id}", patient_id)
    return _patient_to_decrypt_response(patient)


@router.post("", response_model=schemas.PatientResponse, status_code=status.HTTP_201_CREATED)
def create_patient(
    payload: schemas.PatientCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    patient = models.Patient(
        pseudonym_id=secrets.token_hex(8).upper(),
        encrypted_name=anonymization.encrypt(payload.name),
        encrypted_phone=anonymization.encrypt(payload.phone or ""),
        encrypted_id_card=anonymization.encrypt(payload.id_card or ""),
        encrypted_medical_insurance=anonymization.encrypt(payload.medical_insurance or ""),
        gender=payload.gender,
        age=payload.age,
        data_level=payload.data_level,
        informed_consent=payload.informed_consent,
        informed_consent_file=payload.informed_consent_file,
        allergy_history=payload.allergy_history,
        past_history=payload.past_history,
    )
    db.add(patient)
    db.commit()
    db.refresh(patient)
    log_action(db, current_user, "CREATE_PATIENT", f"创建患者 {patient.pseudonym_id}", patient.id)
    return _patient_to_response(patient)


@router.put("/{patient_id}", response_model=schemas.PatientResponse)
def update_patient(
    patient_id: int,
    payload: schemas.PatientUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    patient = db.query(models.Patient).filter(models.Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="患者不存在")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field == "name":
            patient.encrypted_name = anonymization.encrypt(value)
        elif field == "phone":
            patient.encrypted_phone = anonymization.encrypt(value or "")
        elif field == "id_card":
            patient.encrypted_id_card = anonymization.encrypt(value or "")
        elif field == "medical_insurance":
            patient.encrypted_medical_insurance = anonymization.encrypt(value or "")
        else:
            setattr(patient, field, value)

    db.commit()
    db.refresh(patient)
    log_action(db, current_user, "UPDATE_PATIENT", f"更新患者 {patient.pseudonym_id}", patient_id)
    return _patient_to_response(patient)


@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    patient = db.query(models.Patient).filter(models.Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="患者不存在")
    log_action(db, current_user, "DELETE_PATIENT", f"删除患者 {patient.pseudonym_id}", patient_id)
    db.delete(patient)
    db.commit()
    return None
