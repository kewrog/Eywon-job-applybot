from __future__ import annotations
from typing import Optional, Dict, Any
import os

from app.core.config import settings
from app.core.database import SessionLocal
from app.services.telemetry import log_llm_usage
from app.models.billing import Subscription, Plan
from datetime import datetime, timezone
from sqlalchemy import func as _f

try:
    import openai
    _OPENAI_AVAILABLE = True
except Exception:
    _OPENAI_AVAILABLE = False


class ModelRouter:
    """Minimal model router for text generation and embeddings."""

    def __init__(self):
        self.provider = settings.DEFAULT_LLM_PROVIDER
        self.model = settings.DEFAULT_LLM_MODEL
        # If provider is OpenAI but it's not configured properly, fall back to mock for offline/tests
        if self.provider == "openai":
            api_key = (settings.OPENAI_API_KEY or "").strip()
            placeholder_keys = {"", "your_openai_key_here"}
            if not _OPENAI_AVAILABLE or api_key in placeholder_keys:
                # Fallback to mock to avoid runtime failures when key/lib isn't available
                self.provider = "mock"
            else:
                openai.api_key = api_key

    async def generate(self, prompt: str, model: Optional[str] = None, **kwargs) -> str:
        provider = self.provider
        model_name = model or self.model
        # Simple quota check (ai_tokens per day) using events/llm_usage table
        try:
            db = SessionLocal()
            # Identify current user if available (not wired here; keep global cap via plan for now)
            # For MVP, skip user scoping; you can extend to pass user_id to router.
            sub = db.query(Subscription).order_by(Subscription.id.desc()).first()
            limit = None
            if sub:
                plan = db.query(Plan).filter(Plan.id == sub.plan_id).first()
                import json as _json
                feats = _json.loads(plan.features_json or "{}") if plan else {}
                limit = feats.get("ai_tokens")
            if limit:
                start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
                from app.models.telemetry import LLMUsage
                used = (
                    db.query(_f.coalesce(_f.sum(LLMUsage.total_tokens), 0.0))
                    .filter(LLMUsage.created_at >= start)
                    .scalar() or 0
                )
                est_req = kwargs.get("max_tokens", 1200)
                if used + est_req > int(limit):
                    return ""
        except Exception:
            pass
        if provider == "mock":
            # Deterministic stub for local/dev without secrets
            max_tokens = kwargs.get("max_tokens", 200)
            # Return a simple echo or minimal JSON if the prompt asks for JSON
            if "strict JSON" in prompt or prompt.strip().startswith("{"):
                return '{"must_have_skills": ["python"], "preferred_skills": [], "keywords": [], "experience_requirements": {"years": 3, "details": ""}, "education_requirements": {"level": null, "fields": []}, "role_summary": "", "responsibilities": [], "benefits": [], "tech_stack": ["python"]}'
            return (prompt[:max_tokens] + "...") if len(prompt) > max_tokens else prompt
        if provider == "openai":
            # At this point, provider is only 'openai' if the SDK and API key are configured
            resp = await openai.AsyncOpenAI().chat.completions.create(
                model=model_name,
                messages=[{"role": "user", "content": prompt}],
                temperature=kwargs.get("temperature", 0.2),
                max_tokens=kwargs.get("max_tokens", 1200),
            )
            text = resp.choices[0].message.content or ""
            # Log usage
            try:
                db = SessionLocal()
                usage = getattr(resp, "usage", None)
                input_tokens = getattr(usage, "prompt_tokens", 0) if usage else 0
                output_tokens = getattr(usage, "completion_tokens", 0) if usage else 0
                total_tokens = getattr(usage, "total_tokens", input_tokens + output_tokens) if usage else (input_tokens + output_tokens)
                log_llm_usage(db, None, "openai", model_name, "generate", input_tokens, output_tokens, total_tokens, 0.0)
            except Exception:
                pass
            return text
        elif provider == "anthropic":
            # TODO: implement
            raise NotImplementedError("Anthropic provider not implemented yet")
        elif provider == "ollama":
            # TODO: implement
            raise NotImplementedError("Ollama provider not implemented yet")
        else:
            raise ValueError(f"Unknown provider: {provider}")

    async def embed(self, text: str, model: Optional[str] = None) -> list[float]:
        # Minimal placeholder; later: real embeddings via OpenAI or sentence-transformers
        # For now, return a small deterministic vector based on hashing
        import hashlib
        h = hashlib.sha256(text.encode("utf-8")).digest()
        # convert first 32 bytes into 8 floats
        vec = [int.from_bytes(h[i:i+4], "big") / 2**32 for i in range(0, 32, 4)]
        return vec
