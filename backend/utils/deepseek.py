# -*- coding: utf-8 -*-
"""DeepSeek API 服务 — 基于 OpenAI 兼容接口，带自动重试"""

import asyncio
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

async def chat_stream(messages: list[dict]) -> AsyncGenerator[dict, None]:
    """
    流式对话 — 逐 chunk 产出回复文本和思维链推理。
    自动重试 503 过载等可重试错误。

    Yields:
        {"type": "content", "text": str}  或  {"type": "reasoning", "text": str}
    """
    client = get_deepseek_client()

    full_messages = [
        {"role": "system", "content": TCM_CONSULTATION_PROMPT},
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
