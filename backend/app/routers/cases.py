from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas
from app.routers.auth import get_current_user
from app.services import anonymization
from app.services.audit import log_action

router = APIRouter(
    prefix="/api/cases",
    tags=["病例管理"],
    dependencies=[Depends(get_current_user)],
)


def _case_to_response(case: models.MedicalCase) -> schemas.MedicalCaseResponse:
    return schemas.MedicalCaseResponse(
        id=case.id,
        patient_id=case.patient_id,
        chief_complaint=case.chief_complaint,
        present_illness=case.present_illness,
        vital_signs=case.vital_signs,
        physical_exam=case.physical_exam,
        auxiliary_exam=case.auxiliary_exam,
        icd10_code=case.icd10_code,
        icd10_name=case.icd10_name,
        ai_suggestion=case.ai_suggestion,
        model_source=case.model_source,
        model_name=case.model_name,
        created_at=case.created_at,
        updated_at=case.updated_at,
        patient=None,
    )


@router.get("", response_model=List[schemas.MedicalCaseResponse])
def list_cases(
    patient_id: int = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    query = db.query(models.MedicalCase).order_by(models.MedicalCase.created_at.desc())
    if patient_id:
        query = query.filter(models.MedicalCase.patient_id == patient_id)
    cases = query.offset(skip).limit(limit).all()
    log_action(db, current_user, "LIST_CASES", "查询病例列表", patient_id)
    return [_case_to_response(c) for c in cases]


@router.get("/{case_id}", response_model=schemas.MedicalCaseResponse)
def get_case(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    case = db.query(models.MedicalCase).filter(models.MedicalCase.id == case_id).first()
    if not case:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="病例不存在")
    log_action(db, current_user, "VIEW_CASE", f"查看病例 {case_id}", case.patient_id)
    return _case_to_response(case)


@router.post("", response_model=schemas.MedicalCaseResponse, status_code=status.HTTP_201_CREATED)
def create_case(
    payload: schemas.MedicalCaseCreate,
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    patient = db.query(models.Patient).filter(models.Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="患者不存在")
    case = models.MedicalCase(
        **payload.model_dump(exclude={"ai_suggestion"}),
        patient_id=patient_id,
    )
    db.add(case)
    db.commit()
    db.refresh(case)
    log_action(db, current_user, "CREATE_CASE", f"创建病例 {case.id} 患者 {patient.pseudonym_id}", patient_id)
    return _case_to_response(case)


@router.put("/{case_id}", response_model=schemas.MedicalCaseResponse)
def update_case(
    case_id: int,
    payload: schemas.MedicalCaseUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    case = db.query(models.MedicalCase).filter(models.MedicalCase.id == case_id).first()
    if not case:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="病例不存在")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(case, field, value)
    db.commit()
    db.refresh(case)
    log_action(db, current_user, "UPDATE_CASE", f"更新病例 {case_id}", case.patient_id)
    return _case_to_response(case)


@router.delete("/{case_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_case(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    case = db.query(models.MedicalCase).filter(models.MedicalCase.id == case_id).first()
    if not case:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="病例不存在")
    log_action(db, current_user, "DELETE_CASE", f"删除病例 {case_id}", case.patient_id)
    db.delete(case)
    db.commit()
    return None
