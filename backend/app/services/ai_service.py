from __future__ import annotations

import asyncio
import json
import logging
import os
from typing import TYPE_CHECKING, Any, Dict, Optional

logger = logging.getLogger(__name__)

if TYPE_CHECKING:
    from emergentintegrations.llm.chat import LlmChat

try:
    import emergentintegrations.llm.chat as emergent_chat
    LlmChat = emergent_chat.LlmChat  # type: ignore[name-defined]
except ImportError:  # pragma: no cover
    LlmChat = None
    logger.warning("emergentintegrations package not installed; AIService will fall back gracefully")

try:
    import openai
except ImportError:  # pragma: no cover
    openai = None  # type: ignore[assignment]
    logger.debug("OpenAI package not installed; skipping OpenAI fallback")

try:
    import anthropic
except ImportError:  # pragma: no cover
    anthropic = None  # type: ignore[assignment]
    logger.debug("Anthropic package not installed; skipping Anthropic fallback")


class AIService:
    def __init__(self):
        self.api_key = os.getenv("EMERGENT_LLM_KEY")
        self.provider = os.getenv("AI_PROVIDER", "auto").strip().lower()
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
        self.client: Any = None
        self.client_type, self.client = self._initialize_client()

    def _initialize_client(self) -> tuple[str, Any]:
        if self.provider == "mock":
            logger.info("AI_PROVIDER=mock configured; using mock responses")
            return "mock", None

        if self.provider in ("emergent", "auto"):
            if LlmChat is not None and self.api_key:
                logger.info("Using emergentintegrations provider")
                return "emergent", LlmChat(api_key=self.api_key)
            if self.provider == "emergent":
                logger.error("Emergent provider requested but not available or EMERGENT_LLM_KEY missing")

        if self.provider in ("openai", "auto"):
            if openai is not None and self.openai_api_key:
                logger.info("Using OpenAI provider")
                openai.api_key = self.openai_api_key
                return "openai", openai
            if self.provider == "openai":
                logger.error("OpenAI provider requested but not available or OPENAI_API_KEY missing")

        if self.provider in ("anthropic", "auto"):
            if anthropic is not None and self.anthropic_api_key:
                logger.info("Using Anthropic provider")
                return "anthropic", anthropic.Client(self.anthropic_api_key)
            if self.provider == "anthropic":
                logger.error("Anthropic provider requested but not available or ANTHROPIC_API_KEY missing")

        logger.warning("No AI provider available; falling back to mock responses")
        return "mock", None

    def _extract_text(self, response: Any) -> Optional[str]:
        if response is None:
            logger.error("LLM response is None — check API key and model access")
            return None

        if isinstance(response, str):
            return response

        if hasattr(response, "content") and response.content is not None:
            return str(response.content)

        if hasattr(response, "text") and response.text is not None:
            return str(response.text)

        if isinstance(response, dict):
            if response.get("content") is not None:
                return str(response["content"])

            choices = response.get("choices")
            if choices and len(choices) > 0:
                choice = choices[0]
                msg = choice.get("message", {}) if isinstance(choice, dict) else getattr(choice, "message", {})
                if isinstance(msg, dict):
                    content = msg.get("content")
                else:
                    content = getattr(msg, "content", None)
                if content:
                    return str(content)

            msg = response.get("message")
            if isinstance(msg, dict) and msg.get("content"):
                return str(msg["content"])

        logger.warning(f"Unknown response type {type(response)}: {repr(response)[:200]}")
        try:
            return str(response)
        except Exception:
            return None

    async def _call_llm(self, prompt: str, system: Optional[str] = None) -> Optional[str]:
        if self.client_type == "mock":
            return self._mock_response(prompt)

        if self.client_type == "emergent":
            try:
                if system:
                    raw = await self.client.send_message(prompt, system=system)
                else:
                    raw = await self.client.send_message(prompt)
                logger.info(f"LLM raw type: {type(raw)} | repr: {repr(raw)[:300]}")
                return self._extract_text(raw)
            except Exception as e:
                logger.exception(f"Emergent LLM call failed: {e}")
                return None

        if self.client_type == "openai":
            if not self.client:
                return None

            def send():
                messages = []
                if system:
                    messages.append({"role": "system", "content": system})
                messages.append({"role": "user", "content": prompt})
                return self.client.ChatCompletion.create(
                    model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                    messages=messages,
                    temperature=0.7,
                )

            try:
                raw = await asyncio.to_thread(send)
                logger.info(f"OpenAI raw type: {type(raw)} | repr: {repr(raw)[:300]}")
                if isinstance(raw, dict):
                    return self._extract_text(raw)
                return self._extract_text(getattr(raw, "choices", None) and raw.choices[0].message.content if hasattr(raw, "choices") else raw)
            except Exception as e:
                logger.exception(f"OpenAI call failed: {e}")
                return None

        if self.client_type == "anthropic":
            try:
                raw = await asyncio.to_thread(
                    self.client.completions.create,
                    model=os.getenv("ANTHROPIC_MODEL", "claude-3"),
                    prompt=prompt,
                    max_tokens_to_sample=512,
                )
                logger.info(f"Anthropic raw type: {type(raw)} | repr: {repr(raw)[:300]}")
                return self._extract_text(raw)
            except Exception as e:
                logger.exception(f"Anthropic call failed: {e}")
                return None

        return None

    def _mock_response(self, prompt: str) -> str:
        logger.info("Generating mock AI response for prompt")
        return json.dumps({
            "fit_score": 65,
            "cover_letter": "This is a mocked cover letter tailored to the job description.",
            "resume_summary": "Experienced professional with strong alignment to the role.",
            "interview_points": [{"situation": "N/A", "task": "N/A", "action": "N/A", "result": "N/A"}],
            "skill_gaps": [{"gap": "None detected", "bridging_narrative": "Candidate appears well aligned."}],
            "source": "mock",
        })

    async def analyze_job(self, profile: Dict, job: Dict) -> Dict[str, Any]:
        prompt = self._build_analysis_prompt(profile, job)
        response_text = await self._call_llm(prompt, system=self._analysis_system_prompt())

        if not response_text:
            return self._fallback_analysis()

        if response_text.strip().startswith("{"):
            try:
                return json.loads(response_text)
            except json.JSONDecodeError as e:
                logger.error(f"Invalid JSON from LLM: {e} | text: {response_text[:500]}")

        return {
            "fit_score": 50,
            "cover_letter": response_text,
            "resume_summary": "See cover letter above.",
            "interview_points": [],
            "skill_gaps": [],
            "source": "ai_plaintext",
        }

    async def generate_morning_brief(self, user_id: str, lane_id: str, jobs: list, insights: list) -> Dict:
        prompt = self._build_brief_prompt(jobs, insights)
        text = await self._call_llm(prompt)

        if not text or not text.strip().startswith("{"):
            return self._default_brief()

        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return self._default_brief()

    async def mine_feedback_patterns(self, feedback_items: list) -> Dict:
        if not feedback_items:
            return {"themes": [], "coaching_rules": [], "profile_suggestions": []}

        prompt = self._build_feedback_prompt(feedback_items)
        text = await self._call_llm(prompt)

        if not text or not text.strip().startswith("{"):
            return {"insights": "Unable to generate insights at this time.", "source": "fallback"}

        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return {"insights": text or "Unable to generate insights.", "source": "ai_plaintext"}

    def _analysis_system_prompt(self) -> str:
        return """You are a hiring strategist. Respond ONLY with valid JSON.
        Include: fit_score (0-100), cover_letter, resume_summary, interview_points (STAR format), skill_gaps.
        Be concise, metric-led, no fluff."""

    def _build_analysis_prompt(self, profile: Dict, job: Dict) -> str:
        schema_example = json.dumps(
            {
                "fit_score": "0-100",
                "cover_letter": "string",
                "resume_summary": "string",
                "interview_points": [
                    {"situation": "", "task": "", "action": "", "result": ""}
                ],
                "skill_gaps": [
                    {"gap": "", "bridging_narrative": ""}
                ],
            },
            indent=2,
        )
        return f"""Analyze this candidate against the job.

PROFILE:
{json.dumps(profile, indent=2)}

JOB:
{json.dumps(job, indent=2)}

Respond with JSON matching the schema below:
{schema_example}"""

    def _build_brief_prompt(self, jobs: list, insights: list) -> str:
        return f"""Generate a morning brief JSON with: jobs[5], market_signal{{term, context, action}}, hr_insight{{theme, tip}}.

JOBS: {json.dumps(jobs)}
INSIGHTS: {json.dumps(insights)}"""

    def _build_feedback_prompt(self, items: list) -> str:
        return f"""Analyze feedback patterns. Return JSON: themes[{{label, confidence}}], coaching_rules[{{when, do}}], profile_suggestions[].

FEEDBACK: {json.dumps(items)}"""

    def _fallback_analysis(self) -> Dict:
        return {
            "fit_score": 0,
            "cover_letter": "AI service temporarily unavailable. Please try again.",
            "resume_summary": None,
            "interview_points": [],
            "skill_gaps": [],
            "source": "fallback",
        }

    def _default_brief(self) -> Dict:
        return {
            "jobs": [],
            "market_signal": {"term": "AI integration", "context": "Testing phase", "action": "Retry later"},
            "hr_insight": {"theme": "System status", "tip": "AI service is being configured", "example": None},
        }
