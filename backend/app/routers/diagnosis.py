import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas
from app.services import llm
from app.routers.settings import get_settings
from app.routers.auth import get_current_user
from app.services.audit import log_action

router = APIRouter(
    prefix="/api/diagnosis",
    tags=["AI 辅助诊断"],
    dependencies=[Depends(get_current_user)],
)


@router.post("", response_model=schemas.DiagnosisResponse)
async def diagnose(
    payload: schemas.DiagnosisRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    patient = db.query(models.Patient).filter(models.Patient.id == payload.patient_id).first()
    if not patient:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="患者不存在")

    # 传染病/妇幼特殊数据需要额外警示
    if patient.data_level in (models.DataLevel.INFECTIOUS, models.DataLevel.MATERNAL):
        if not patient.informed_consent:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"该患者为{patient.data_level.value}数据，必须先签署知情同意书。",
            )

    settings = get_settings()
    model_source = payload.model_source or settings.get("default_model_source", "local")

    # 默认优先本地模型，保障数据不出院
    if model_source == "local":
        if not settings.get("local_model_enabled"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="本地模型未启用")
        kwargs = {
            "ollama_base_url": settings.get("ollama_base_url"),
            "ollama_model": settings.get("ollama_model"),
        }
    else:
        if not settings.get("cloud_model_enabled"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="云端模型未启用")
        api_key = settings.get("deepseek_api_key")
        if not api_key:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="DeepSeek API Key 未配置")
        kwargs = {
            "deepseek_api_key": api_key,
            "deepseek_base_url": settings.get("deepseek_base_url"),
            "deepseek_model": settings.get("deepseek_model"),
        }

    try:
        result, actual_source, actual_model = await llm.get_diagnosis_advice(
            model_source=model_source,
            chief_complaint=payload.chief_complaint,
            present_illness=payload.present_illness,
            vital_signs=payload.vital_signs,
            physical_exam=payload.physical_exam,
            auxiliary_exam=payload.auxiliary_exam,
            allergy_history=payload.allergy_history or patient.allergy_history,
            past_history=payload.past_history or patient.past_history,
            **kwargs,
        )
    except httpx.HTTPStatusError as exc:
        detail = f"模型请求失败：{exc.response.status_code}"
        try:
            detail += f" - {exc.response.json().get('error', {}).get('message', '')}"
        except Exception:
            pass
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=detail)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"调用模型失败：{exc}",
        )

    # 保存 AI 建议到病例
    if payload.case_id:
        case = db.query(models.MedicalCase).filter(models.MedicalCase.id == payload.case_id).first()
        if case:
            case.ai_suggestion = (
                f"【鉴别诊断】\n{result.get('differential_diagnosis', '')}\n\n"
                f"【建议检查】\n{result.get('suggested_exams', '')}\n\n"
                f"【处理建议】\n{result.get('treatment_advice', '')}\n\n"
                f"【警示信号】\n{result.get('warning_signs', '')}"
            )
            case.model_source = actual_source
            case.model_name = actual_model
            db.commit()

    log_action(
        db,
        current_user,
        "AI_DIAGNOSIS",
        f"患者 {patient.pseudonym_id} 使用 {actual_source}/{actual_model}",
        patient.id,
    )

    return schemas.DiagnosisResponse(
        differential_diagnosis=result.get("differential_diagnosis", ""),
        suggested_exams=result.get("suggested_exams", ""),
        treatment_advice=result.get("treatment_advice", ""),
        warning_signs=result.get("warning_signs", ""),
        disclaimer="以上建议由 AI 模型生成，仅供医生参考，不能替代专业医疗判断和最终诊疗决策。",
        model_source=actual_source,
        model_name=actual_model,
    )
