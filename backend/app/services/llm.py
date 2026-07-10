import json
import os
import httpx
from typing import Optional

DEFAULT_SYSTEM_PROMPT = """你是一位严谨的临床辅助顾问。请根据患者信息和医生提供的病例资料，给出结构化的辅助建议。

必须遵守以下规则：
1. 你只能提供参考意见，不能替代医生做出最终诊断或处方。
2. 输出必须简洁、分点、结构清晰。
3. 如果信息不足，请明确说明还需要哪些关键信息。
4. 遇到急危重症线索（如胸痛、呼吸困难、意识障碍、大出血等），必须在"警示信号"中强调。
5. 不要给出具体药物剂量；只建议就医科室或治疗方向。

请按以下 JSON 格式输出（只输出 JSON，不要 Markdown 代码块）：
{
  "differential_diagnosis": "鉴别诊断：列出 3-5 种最可能的诊断，按可能性排序，每项一句话说明理由",
  "suggested_exams": "建议检查：列出对鉴别诊断最有价值的检查项目",
  "treatment_advice": "处理建议：就诊科室、一般处理原则、注意事项",
  "warning_signs": "警示信号：需要立即就医或排除的危险情况"
}
"""


def build_user_prompt(
    chief_complaint: str,
    present_illness: Optional[str] = None,
    vital_signs: Optional[str] = None,
    physical_exam: Optional[str] = None,
    auxiliary_exam: Optional[str] = None,
    allergy_history: Optional[str] = None,
    past_history: Optional[str] = None,
) -> str:
    sections = [f"主诉：{chief_complaint}"]
    if present_illness:
        sections.append(f"现病史：{present_illness}")
    if vital_signs:
        sections.append(f"生命体征：{vital_signs}")
    if physical_exam:
        sections.append(f"体格检查：{physical_exam}")
    if auxiliary_exam:
        sections.append(f"辅助检查：{auxiliary_exam}")
    if allergy_history:
        sections.append(f"过敏史：{allergy_history}")
    if past_history:
        sections.append(f"既往史：{past_history}")
    return "\n\n".join(sections)


def parse_json_response(text: str) -> dict:
    """尝试从模型输出中解析 JSON，兼容 Markdown 代码块包裹。"""
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:].strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {
            "differential_diagnosis": text,
            "suggested_exams": "模型未按预期格式输出，请结合原文判断。",
            "treatment_advice": "",
            "warning_signs": "",
        }


async def _call_ollama(
    base_url: str,
    model: str,
    user_prompt: str,
    timeout: float = 60.0,
) -> dict:
    """调用本地 Ollama 服务。"""
    payload = {
        "model": model,
        "prompt": user_prompt,
        "system": DEFAULT_SYSTEM_PROMPT,
        "stream": False,
        "format": "json",
        "options": {"temperature": 0.3},
    }
    async with httpx.AsyncClient(timeout=timeout) as client:
        response = await client.post(f"{base_url.rstrip('/')}/api/generate", json=payload)
        response.raise_for_status()
        data = response.json()
        raw = data.get("response", "")
        return parse_json_response(raw)


async def _call_deepseek(
    api_key: str,
    base_url: str,
    model: str,
    user_prompt: str,
    timeout: float = 60.0,
) -> dict:
    """调用 DeepSeek API。"""
    if not api_key:
        raise ValueError("DeepSeek API Key 未配置")

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": DEFAULT_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.3,
        "response_format": {"type": "json_object"},
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    async with httpx.AsyncClient(timeout=timeout) as client:
        response = await client.post(
            f"{base_url.rstrip('/')}/chat/completions",
            json=payload,
            headers=headers,
        )
        response.raise_for_status()
        data = response.json()
        raw = data["choices"][0]["message"]["content"]
        return parse_json_response(raw)


async def get_diagnosis_advice(
    model_source: str,
    chief_complaint: str,
    present_illness: Optional[str] = None,
    vital_signs: Optional[str] = None,
    physical_exam: Optional[str] = None,
    auxiliary_exam: Optional[str] = None,
    allergy_history: Optional[str] = None,
    past_history: Optional[str] = None,
    **kwargs,
) -> tuple[dict, str, str]:
    """
    统一诊断建议入口。
    返回: (result_dict, model_source, model_name)
    kwargs 根据 model_source 传入不同参数：
      - local:  ollama_base_url, ollama_model
      - cloud:  deepseek_api_key, deepseek_base_url, deepseek_model
    """
    user_prompt = build_user_prompt(
        chief_complaint=chief_complaint,
        present_illness=present_illness,
        vital_signs=vital_signs,
        physical_exam=physical_exam,
        auxiliary_exam=auxiliary_exam,
        allergy_history=allergy_history,
        past_history=past_history,
    )

    if model_source == "local":
        base_url = kwargs.get("ollama_base_url", "http://localhost:11434")
        model = kwargs.get("ollama_model", "qwen2.5:7b")
        result = await _call_ollama(base_url, model, user_prompt)
        return result, "local", model

    if model_source == "cloud":
        api_key = kwargs.get("deepseek_api_key")
        base_url = kwargs.get("deepseek_base_url", "https://api.deepseek.com")
        model = kwargs.get("deepseek_model", "deepseek-chat")
        result = await _call_deepseek(api_key, base_url, model, user_prompt)
        return result, "cloud", model

    raise ValueError(f"不支持的 model_source: {model_source}")


def mask_key(key: str) -> str:
    if len(key) <= 8:
        return "***"
    return key[:4] + "..." + key[-4:]
