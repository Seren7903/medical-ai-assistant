from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, Enum
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(64), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class DataLevel(str, enum.Enum):
    """数据分级分类"""
    GENERAL = "普通"
    SEVERE = "重症"
    INFECTIOUS = "传染病"
    MATERNAL = "妇幼特殊"


class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)

    # 假名化标识：对外使用，不泄露真实身份
    pseudonym_id = Column(String(32), unique=True, index=True, nullable=False)

    # 敏感字段：加密存储
    encrypted_name = Column(String(255), nullable=False)
    encrypted_phone = Column(String(255), nullable=True)
    encrypted_id_card = Column(String(255), nullable=True)
    encrypted_medical_insurance = Column(String(255), nullable=True)

    gender = Column(String(8), nullable=False)
    age = Column(Integer, nullable=False)

    # 数据分级与知情同意
    data_level = Column(Enum(DataLevel), default=DataLevel.GENERAL, nullable=False)
    informed_consent = Column(Boolean, default=False, nullable=False)
    informed_consent_file = Column(String(255), nullable=True)

    allergy_history = Column(Text, nullable=True)
    past_history = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    cases = relationship("MedicalCase", back_populates="patient", cascade="all, delete-orphan")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)
    username = Column(String(64), nullable=False)
    action = Column(String(64), nullable=False, index=True)
    detail = Column(Text, nullable=True)
    target_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)


class MedicalCase(Base):
    __tablename__ = "medical_cases"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)

    # ICD-10 编码（主要诊断）
    icd10_code = Column(String(16), nullable=True, index=True)
    icd10_name = Column(String(128), nullable=True)

    chief_complaint = Column(Text, nullable=False)
    present_illness = Column(Text, nullable=True)
    vital_signs = Column(Text, nullable=True)
    physical_exam = Column(Text, nullable=True)
    auxiliary_exam = Column(Text, nullable=True)
    ai_suggestion = Column(Text, nullable=True)

    # 模型来源：local / cloud，用于审计
    model_source = Column(String(16), default="local", nullable=True)
    model_name = Column(String(64), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    patient = relationship("Patient", back_populates="cases")
