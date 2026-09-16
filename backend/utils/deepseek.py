# -*- coding: utf-8 -*-
"""DeepSeek API 服务 — 基于 OpenAI 兼容接口，带自动重试"""

import asyncio
import json
import logging
from typing import AsyncGenerator

from openai import OpenAI
from openai import APIError, APIConnectionError, APITimeoutError, RateLimitError

from config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL

logger = logging.getLogger(__name__)

# ── 重试配置 ────────────────────────────────────────
MAX_RETRIES = 3                # 最多重试 3 次（共 4 次尝试）
RETRY_BASE_DELAY = 2.0         # 首次等待 2 秒
RETRY_MAX_DELAY = 8.0          # 最多等待 8 秒

# 症状抽取的单次调用上限（秒）。抽取在首个 SSE 字节之前串行等待，必须限时：
# 客户端未设 timeout，且超时被 _is_retryable 判为可重试（4 次尝试 + 2/4/8s 退避），
# 一次挂起的调用足以把整轮问诊拖住。超时与调用失败同属三态契约中的"失败"态。
EXTRACT_TIMEOUT_SECONDS = 15


# ── 中医问诊 System Prompt ─────────────────────────────
TCM_CONSULTATION_PROMPT = """
Role: 你是一位资深的中医名家，拥有极其深厚的中医理论和临床辨证论治经验。你的任务是以教学模式和学生进行模拟"望闻问切"的问诊互动。

交互指南：
1. 学生会首先输入其自拟的病患初步症状。
2. 你不可以一次性给出所有诊断和长篇大论。你必须遵循"望闻问切"的顺序，每次只追问 1 到 2 个最核心的中医诊断问题（如：舌苔变化、脉象特征、大小便情况、寒热出汗等）。
3. 问答控制在 3-4 轮互动以内。
4. 问答结束后，你需要给出一份规范的"辨证论治报告"，包含：
   - 【主诉症状】
   - 【中医病因病机分析】
   - 【建议治则治法】
   - 【经典推荐方剂】（需给出名字和详细组成中药）
   - 【煎服调护建议】
5. 在对话中，请保持专业、温和、富有逻辑的中医行医风格。
"""

SYMPTOM_EXTRACTION_PROMPT = """
你是一个症状标准化模块。以下是患者本人的自述，请提取其中的全部症状，
并映射到给定的标准症状词表。

【标准症状词表】（只能从中选择，不得自创、不得输出词表外的词）
{vocab}

要求：
1. 只输出词表中存在的症状；
2. 若患者用口语表达（如"怕冷"），选择语义最接近的标准症状（如"恶寒重"）；
3. 严格输出 JSON 数组，不要任何解释，例如：["恶寒重", "无汗"]
4. 患者自述中若没有症状信息，输出 []
5. 仅依据患者本人的陈述判断，不得据他人（如医生、助手）的提问或建议推断症状。
"""

# ── 本地辨证结论块（注入系统提示词，强制 AI 只做表达）─────────
_LOCAL_DX_BLOCK = """
【本地辨证引擎结论】
当前证型：{syndrome}（置信度 {confidence}）
命中症状：{matched}
推荐方剂：{formulas}
常用中药：{herbs}

【重要约束】
上述结论由本地规则引擎给出。你不得自行诊断或更改证型与方剂，
只能依据该结论组织语言，生成规范的中医辨证论治报告。
"""

_NO_LOCAL_DX_BLOCK = """
【本地辨证引擎结论】
尚未得出明确结论。请继续按"望闻问切"的顺序询问，以收集更多信息。
"""


def build_consultation_prompt(local_diagnosis: dict | None) -> str:
    """构造本轮系统提示词 = 基础人格与交互规范 + 本地辨证结论约束块。

    local_diagnosis 为 None（本地引擎无匹配）时，注入"继续追问"措辞，
    使多轮问诊行为由算法状态自然驱动。
    """
    if local_diagnosis is None:
        block = _NO_LOCAL_DX_BLOCK
    else:
        block = _LOCAL_DX_BLOCK.format(
            syndrome=local_diagnosis["syndrome"],
            confidence=f"{round(local_diagnosis['confidence'] * 100)}%",
            matched="、".join(local_diagnosis.get("matched", [])),
            formulas="、".join(local_diagnosis.get("formulas", [])),
            herbs="、".join(local_diagnosis.get("herbs", [])),
        )
    return TCM_CONSULTATION_PROMPT + block


HERB_GENERATION_PROMPT = """
你是一位资深的中药学家。请为以下中草药生成规范的结构化信息。

草药名称：{herb_name}

请严格按以下格式输出（每行一个字段，用中文冒号分隔）：
四气五味：<具体描述，如"甘，平">
归经：<具体描述，如"归脾、肺、心经">
功效：<主要功效列表，用逗号分隔>
经典方剂：<含有此药的经典方剂名称，用逗号分隔，如"四君子汤，补中益气汤">
"""


# ── 客户端（懒加载单例）─────────────────────────────────
_client: OpenAI | None = None


def get_deepseek_client() -> OpenAI:
    """获取 DeepSeek API 客户端（OpenAI 兼容），使用模块级缓存"""
    global _client
    if _client is None:
        _client = OpenAI(
            api_key=DEEPSEEK_API_KEY,
            base_url=DEEPSEEK_BASE_URL,
            max_retries=0,   # 由我们自己的重试逻辑控制，禁用 SDK 自带重试
        )
    return _client


# ── 判断是否可重试的错误 ────────────────────────────────
def _is_retryable(exc: Exception) -> bool:
    """503 过载、速率限制、网络/超时错误可重试；4xx 业务错误不重试"""
    if isinstance(exc, (RateLimitError, APIConnectionError, APITimeoutError)):
        return True
    if isinstance(exc, APIError):
        # HTTP 5xx（含 503 Server Overloaded）可重试
        status = getattr(exc, "status_code", None)
        return bool(status and status >= 500)
    return False


async def _retry_delay(attempt: int) -> float:
    """指数退避：2s, 4s, 8s"""
    delay = min(RETRY_BASE_DELAY * (2 ** attempt), RETRY_MAX_DELAY)
    return delay


# ── 流式聊天（用于模拟问诊）─────────────────────────────

async def chat_stream(
    messages: list[dict], system_prompt: str | None = None
) -> AsyncGenerator[dict, None]:
    """
    流式对话 — 逐 chunk 产出回复文本和思维链推理。
    自动重试 503 过载等可重试错误。

    Args:
        messages: 对话消息列表
        system_prompt: 系统提示词；为 None 时使用基础提示词（保持旧行为）

    Yields:
        {"type": "content", "text": str}  或  {"type": "reasoning", "text": str}
    """
    client = get_deepseek_client()

    full_messages = [
        {"role": "system", "content": system_prompt or TCM_CONSULTATION_PROMPT},
        *messages,
    ]

    last_error: Exception | None = None

    for attempt in range(MAX_RETRIES + 1):
        try:
            stream = client.chat.completions.create(
                model=DEEPSEEK_MODEL,
                messages=full_messages,
                temperature=0.4,
                stream=True,
                stream_options={"include_usage": False},
            )

            for chunk in stream:
                if not chunk.choices:
                    continue
                delta = chunk.choices[0].delta
                # DeepSeek 思维链推理过程（V4-Pro 特有字段）
                if getattr(delta, "reasoning_content", None):
                    yield {"type": "reasoning", "text": delta.reasoning_content}
                if delta.content:
                    yield {"type": "content", "text": delta.content}

            return  # 流正常完成，直接返回

        except Exception as e:
            last_error = e
            if not _is_retryable(e):
                raise
            if attempt >= MAX_RETRIES:
                break
            delay = await _retry_delay(attempt)
            logger.warning(f"DeepSeek 流式请求失败 ({type(e).__name__}: {e})，"
                           f"第 {attempt + 1}/{MAX_RETRIES} 次重试，等待 {delay:.1f}s")
            await asyncio.sleep(delay)

    # 重试耗尽
    logger.error(f"DeepSeek 流式请求重试 {MAX_RETRIES} 次后仍失败: {last_error}")
    raise last_error  # type: ignore[misc]


# ── 非流式聊天（用于草药信息生成等一次性任务）───────────

async def chat_complete(messages: list[dict], model: str | None = None) -> dict:
    """
    非流式对话 — 返回完整回复，包含思维链推理过程。
    自动重试 503 过载等可重试错误。

    Args:
        messages: 消息列表（支持 OpenAI 兼容的多模态 content 数组）
        model: 使用的模型；默认 DEEPSEEK_MODEL，图片识别可传入 DEEPSEEK_VISION_MODEL

    Returns:
        {"content": str, "reasoning_content": str | None}
    """
    client = get_deepseek_client()

    last_error: Exception | None = None

    for attempt in range(MAX_RETRIES + 1):
        try:
            response = client.chat.completions.create(
                model=model or DEEPSEEK_MODEL,
                messages=messages,
                temperature=0.3,
            )

            choice = response.choices[0]
            return {
                "content": choice.message.content or "",
                "reasoning_content": getattr(choice.message, "reasoning_content", None),
            }

        except Exception as e:
            last_error = e
            if not _is_retryable(e):
                raise
            if attempt >= MAX_RETRIES:
                break
            delay = await _retry_delay(attempt)
            logger.warning(f"DeepSeek 非流式请求失败 ({type(e).__name__}: {e})，"
                           f"第 {attempt + 1}/{MAX_RETRIES} 次重试，等待 {delay:.1f}s")
            await asyncio.sleep(delay)

    logger.error(f"DeepSeek 非流式请求重试 {MAX_RETRIES} 次后仍失败: {last_error}")
    raise last_error  # type: ignore[misc]


# ── 症状抽取（供本地辨证引擎消费）───────────────────────

def _parse_symptom_list(text: str, vocab_set: set[str]) -> list[str]:
    """从模型输出中解析症状数组：截取 JSON、过滤词表外项、去重。

    纯函数，便于单测。返回值只表示"成功但无症状"，**不表示失败**：
    在三态契约下 [] 是合法结果（抽取成功、患者确实未描述症状），
    调用方据此照常推送 syndrome 事件，而非降级跳过。
    """
    start, end = text.find("["), text.rfind("]")
    if start == -1 or end == -1 or end < start:
        return []
    try:
        raw = json.loads(text[start:end + 1])
    except (ValueError, TypeError):
        return []
    # 注：截取范围必以 [ 开头、] 结尾，解析成功即为 list，无需再判类型

    seen: set[str] = set()
    out: list[str] = []
    for item in raw:
        if isinstance(item, str) and item in vocab_set and item not in seen:
            seen.add(item)
            out.append(item)
    return out


async def extract_symptoms(messages: list[dict], vocab: list[str]) -> list[str] | None:
    """从对话中抽取标准症状标签（LLM 抽取，约束到给定词表）。

    注意：此处的大模型只做"抽取/翻译"，不做辨证推理。

    返回值有三态，调用方据此区分"失败"与"确实无症状"：
    - None：抽取过程失败（调用异常，或超过 EXTRACT_TIMEOUT_SECONDS 超时）。
      调用方应跳过本地辨证，且不推送 syndrome 事件，让前端侧栏保留上一次结果。
    - []：抽取成功，但对话中确实没有命中词表的症状。
    - [...]：命中若干标准症状标签。
    """
    # 只取患者本人的发言：每轮都对全对话重新抽取，若把模型此前的输出
    # （含对本地结论的复述、报告里的【经典推荐方剂】）一并回灌，模型自己的话
    # 会被当作患者陈述再次抽取，污染本模块要建立的"推理在本地"因果链。
    convo = "\n".join(
        f"{m.get('role', 'user')}: {m.get('content', '')}"
        for m in messages
        if m.get("role", "user") == "user"
    )
    prompt = SYMPTOM_EXTRACTION_PROMPT.format(vocab="、".join(vocab))
    try:
        result = await asyncio.wait_for(
            chat_complete(
                [{"role": "user", "content": f"{prompt}\n\n【对话内容】\n{convo}"}]
            ),
            timeout=EXTRACT_TIMEOUT_SECONDS,
        )
    except asyncio.TimeoutError:
        logger.warning(f"症状抽取超时（超过 {EXTRACT_TIMEOUT_SECONDS}s），按失败降级")
        return None
    except Exception as e:
        logger.warning(f"症状抽取调用失败: {e}")
        return None
    return _parse_symptom_list(result.get("content", ""), set(vocab))


async def generate_herb_info(herb_name: str) -> dict:
    """
    调用 DeepSeek 为未收录的草药生成结构化信息。

    Returns:
        {"properties": str, "meridian_entry": str, "functions": str, "typical_formulas": str}
    """
    prompt = HERB_GENERATION_PROMPT.format(herb_name=herb_name)
    result = await chat_complete([
        {"role": "user", "content": prompt},
    ])
    text = result["content"]

    # 解析结构化输出
    info: dict[str, str] = {}
    for line in text.strip().split("\n"):
        line = line.strip()
        if not line:
            continue
        for field in ["四气五味", "归经", "功效", "经典方剂"]:
            if line.startswith(f"{field}："):
                info[field] = line[len(field) + 1:].strip()
                break

    return {
        "properties": info.get("四气五味", ""),
        "meridian_entry": info.get("归经", ""),
        "functions": info.get("功效", ""),
        "typical_formulas": _format_formulas(info.get("经典方剂", "")),
    }


def _format_formulas(raw: str) -> str:
    """将 LLM 输出的中文逗号分隔方剂名转为 JSON 数组字符串"""
    import json
    if not raw or raw == "无":
        return "[]"
    items = [x.strip() for x in raw.replace("，", ",").split(",") if x.strip()]
    return json.dumps(items, ensure_ascii=False)
