from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from app.models import DataLevel


class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=64)


class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=128)


class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class PatientBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=64, description="患者姓名（存储时加密）")
    gender: str = Field(..., pattern=r"^(男|女|其他)$", description="性别")
    age: int = Field(..., ge=0, le=150, description="年龄")
    phone: Optional[str] = Field(None, max_length=32, description="联系电话（存储时加密）")
    id_card: Optional[str] = Field(None, max_length=18, description="身份证号（存储时加密）")
    medical_insurance: Optional[str] = Field(None, max_length=32, description="医保号（存储时加密）")
    allergy_history: Optional[str] = Field(None, description="过敏史")
    past_history: Optional[str] = Field(None, description="既往史")
    data_level: DataLevel = Field(default=DataLevel.GENERAL, description="数据分级")
    informed_consent: bool = Field(default=False, description="是否已签署知情同意书")
    informed_consent_file: Optional[str] = Field(None, description="知情同意书文件路径")


class PatientCreate(PatientBase):
    pass


class PatientUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=64)
    gender: Optional[str] = Field(None, pattern=r"^(男|女|其他)$")
    age: Optional[int] = Field(None, ge=0, le=150)
    phone: Optional[str] = Field(None, max_length=32)
    id_card: Optional[str] = Field(None, max_length=18)
    medical_insurance: Optional[str] = Field(None, max_length=32)
    allergy_history: Optional[str] = None
    past_history: Optional[str] = None
    data_level: Optional[DataLevel] = None
    informed_consent: Optional[bool] = None
    informed_consent_file: Optional[str] = None


class PatientResponse(BaseModel):
    id: int
    pseudonym_id: str
    display_name: str = Field(..., description="脱敏后的姓名")
    display_phone: str = Field(..., description="脱敏后的电话")
    gender: str
    age: int
    data_level: DataLevel
    informed_consent: bool
    allergy_history: Optional[str]
    past_history: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PatientDecryptResponse(BaseModel):
    """解密查看完整信息（需审计）"""
    id: int
    pseudonym_id: str
    name: str
    phone: Optional[str]
    id_card: Optional[str]
    medical_insurance: Optional[str]
    gender: str
    age: int
    data_level: DataLevel
    informed_consent: bool
    allergy_history: Optional[str]
    past_history: Optional[str]


class MedicalCaseBase(BaseModel):
    chief_complaint: str = Field(..., min_length=1, description="主诉")
    present_illness: Optional[str] = Field(None, description="现病史")
    vital_signs: Optional[str] = Field(None, description="生命体征")
    physical_exam: Optional[str] = Field(None, description="体格检查")
    auxiliary_exam: Optional[str] = Field(None, description="辅助检查")
    icd10_code: Optional[str] = Field(None, max_length=16, description="ICD-10 编码")
    icd10_name: Optional[str] = Field(None, max_length=128, description="ICD-10 名称")
    ai_suggestion: Optional[str] = Field(None, description="AI 建议")


class MedicalCaseCreate(MedicalCaseBase):
    pass


class MedicalCaseUpdate(BaseModel):
    chief_complaint: Optional[str] = Field(None, min_length=1)
    present_illness: Optional[str] = None
    vital_signs: Optional[str] = None
    physical_exam: Optional[str] = None
    auxiliary_exam: Optional[str] = None
    icd10_code: Optional[str] = Field(None, max_length=16)
    icd10_name: Optional[str] = Field(None, max_length=128)


class MedicalCaseResponse(MedicalCaseBase):
    id: int
    patient_id: int
    model_source: Optional[str]
    model_name: Optional[str]
    created_at: datetime
    updated_at: datetime
    patient: Optional[PatientResponse] = None

    class Config:
        from_attributes = True


class DiagnosisRequest(BaseModel):
    patient_id: int = Field(..., description="患者 ID")
    case_id: Optional[int] = Field(None, description="病例 ID（可选）")
    chief_complaint: str = Field(..., min_length=1, description="主诉")
    present_illness: Optional[str] = Field(None, description="现病史")
    vital_signs: Optional[str] = Field(None, description="生命体征")
    physical_exam: Optional[str] = Field(None, description="体格检查")
    auxiliary_exam: Optional[str] = Field(None, description="辅助检查")
    allergy_history: Optional[str] = Field(None, description="过敏史")
    past_history: Optional[str] = Field(None, description="既往史")
    model_source: Optional[str] = Field("local", description="local 或 cloud")


class DiagnosisResponse(BaseModel):
    differential_diagnosis: str
    suggested_exams: str
    treatment_advice: str
    warning_signs: str
    disclaimer: str
    model_source: str
    model_name: str


class ModelProvider(str):
    LOCAL = "local"
    CLOUD = "cloud"


class Settings(BaseModel):
    # 本地模型
    local_model_enabled: bool = Field(default=True)
    ollama_base_url: str = Field(default="http://localhost:11434")
    ollama_model: str = Field(default="qwen2.5:7b")

    # 云端模型
    cloud_model_enabled: bool = Field(default=False)
    deepseek_api_key: str = Field(default="")
    deepseek_base_url: str = Field(default="https://api.deepseek.com")
    deepseek_model: str = Field(default="deepseek-chat")

    # 默认优先使用本地模型
    default_model_source: str = Field(default="local")
