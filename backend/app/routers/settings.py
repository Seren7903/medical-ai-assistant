import os
from pathlib import Path
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from app.routers.auth import get_current_user

router = APIRouter(
    prefix="/api/settings",
    tags=["系统设置"],
    dependencies=[Depends(get_current_user)],
)

BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
CONFIG_FILE = BASE_DIR / ".env.local"

DEFAULT_OLLAMA_BASE_URL = "http://localhost:11434"
DEFAULT_OLLAMA_MODEL = "qwen2.5:7b"
DEFAULT_DEEPSEEK_BASE_URL = "https://api.deepseek.com"
DEFAULT_DEEPSEEK_MODEL = "deepseek-chat"

ENV_KEYS = {
    "SECRET_KEY": "",
    "ENCRYPTION_KEY": "",
    "LOCAL_MODEL_ENABLED": "true",
    "OLLAMA_BASE_URL": DEFAULT_OLLAMA_BASE_URL,
    "OLLAMA_MODEL": DEFAULT_OLLAMA_MODEL,
    "CLOUD_MODEL_ENABLED": "false",
    "DEEPSEEK_API_KEY": "",
    "DEEPSEEK_BASE_URL": DEFAULT_DEEPSEEK_BASE_URL,
    "DEEPSEEK_MODEL": DEFAULT_DEEPSEEK_MODEL,
    "DEFAULT_MODEL_SOURCE": "local",
}


class SettingsResponse(BaseModel):
    local_model_enabled: bool
    ollama_base_url: str
    ollama_model: str
    cloud_model_enabled: bool
    deepseek_base_url: str
    deepseek_model: str
    deepseek_api_key_masked: str
    default_model_source: str


class SettingsUpdate(BaseModel):
    local_model_enabled: bool
    ollama_base_url: str = Field(..., min_length=1)
    ollama_model: str = Field(..., min_length=1)
    cloud_model_enabled: bool
    deepseek_base_url: str = Field(..., min_length=1)
    deepseek_model: str = Field(..., min_length=1)
    deepseek_api_key: str = Field(default="", description="留空表示不修改")
    default_model_source: str = Field(..., pattern=r"^(local|cloud)$")


def _read_env() -> dict:
    values = {}
    if CONFIG_FILE.exists():
        for line in CONFIG_FILE.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                key, value = line.split("=", 1)
                values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def _write_env(values: dict):
    lines = ["# 本地配置文件，可随项目一起复制到其他电脑", ""]
    for key, default in ENV_KEYS.items():
        val = values.get(key, os.getenv(key, default))
        lines.append(f'{key}={val}')
    CONFIG_FILE.write_text("\n".join(lines), encoding="utf-8")


def _bool_env(value) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).lower() in ("true", "1", "yes", "on")


def get_settings() -> dict:
    """供内部调用的配置获取函数。"""
    file_values = _read_env()
    return {
        "local_model_enabled": _bool_env(os.getenv("LOCAL_MODEL_ENABLED", file_values.get("LOCAL_MODEL_ENABLED", "true"))),
        "ollama_base_url": os.getenv("OLLAMA_BASE_URL", file_values.get("OLLAMA_BASE_URL", DEFAULT_OLLAMA_BASE_URL)),
        "ollama_model": os.getenv("OLLAMA_MODEL", file_values.get("OLLAMA_MODEL", DEFAULT_OLLAMA_MODEL)),
        "cloud_model_enabled": _bool_env(os.getenv("CLOUD_MODEL_ENABLED", file_values.get("CLOUD_MODEL_ENABLED", "false"))),
        "deepseek_api_key": os.getenv("DEEPSEEK_API_KEY", file_values.get("DEEPSEEK_API_KEY", "")),
        "deepseek_base_url": os.getenv("DEEPSEEK_BASE_URL", file_values.get("DEEPSEEK_BASE_URL", DEFAULT_DEEPSEEK_BASE_URL)),
        "deepseek_model": os.getenv("DEEPSEEK_MODEL", file_values.get("DEEPSEEK_MODEL", DEFAULT_DEEPSEEK_MODEL)),
        "default_model_source": os.getenv("DEFAULT_MODEL_SOURCE", file_values.get("DEFAULT_MODEL_SOURCE", "local")),
    }


@router.get("", response_model=SettingsResponse)
def read_settings():
    settings = get_settings()
    return SettingsResponse(
        local_model_enabled=settings["local_model_enabled"],
        ollama_base_url=settings["ollama_base_url"],
        ollama_model=settings["ollama_model"],
        cloud_model_enabled=settings["cloud_model_enabled"],
        deepseek_base_url=settings["deepseek_base_url"],
        deepseek_model=settings["deepseek_model"],
        deepseek_api_key_masked=mask_key(settings["deepseek_api_key"]),
        default_model_source=settings["default_model_source"],
    )


@router.put("", response_model=SettingsResponse)
def update_settings(payload: SettingsUpdate):
    current = get_settings()
    new_values = {
        "LOCAL_MODEL_ENABLED": str(payload.local_model_enabled).lower(),
        "OLLAMA_BASE_URL": payload.ollama_base_url,
        "OLLAMA_MODEL": payload.ollama_model,
        "CLOUD_MODEL_ENABLED": str(payload.cloud_model_enabled).lower(),
        "DEEPSEEK_BASE_URL": payload.deepseek_base_url,
        "DEEPSEEK_MODEL": payload.deepseek_model,
        "DEFAULT_MODEL_SOURCE": payload.default_model_source,
    }
    if payload.deepseek_api_key and payload.deepseek_api_key.strip():
        new_values["DEEPSEEK_API_KEY"] = payload.deepseek_api_key.strip()
    else:
        new_values["DEEPSEEK_API_KEY"] = current["deepseek_api_key"]

    _write_env(new_values)
    for k, v in new_values.items():
        os.environ[k] = v

    return SettingsResponse(
        local_model_enabled=payload.local_model_enabled,
        ollama_base_url=payload.ollama_base_url,
        ollama_model=payload.ollama_model,
        cloud_model_enabled=payload.cloud_model_enabled,
        deepseek_base_url=payload.deepseek_base_url,
        deepseek_model=payload.deepseek_model,
        deepseek_api_key_masked=mask_key(new_values["DEEPSEEK_API_KEY"]),
        default_model_source=payload.default_model_source,
    )


def mask_key(key: str) -> str:
    if len(key) <= 8:
        return "***"
    return key[:4] + "..." + key[-4:]
