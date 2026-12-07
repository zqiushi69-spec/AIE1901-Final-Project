"""LLM backends for conference turns (local reproducible + optional OpenAI)."""

from __future__ import annotations

import hashlib
import json
import os
import re
from typing import Any


SYSTEM_PROMPT = """You are simulating one conference delegate in a multilingual AI governance summit.
Respond ONLY with a JSON object:
{
  "utterance": "what the delegate says aloud (may mix languages briefly if natural)",
  "language_used": "main language of the utterance",
  "stance_delta": number between -0.25 and 0.25 (negative = more globalist, positive = more nationalist),
  "support_joint_council": "yes" | "conditional" | "no",
  "allies_mentioned": ["agent names or countries if any"],
  "reasoning": "one sentence private reasoning"
}
Stay in character. Be concise (1-3 sentences for utterance)."""


def _clip(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))


class LocalPolicyLLM:
    """Deterministic local engine mirroring the prompt contract for grading/repro."""

    def __init__(self, seed: int = 7):
        self.seed = seed

    def _hash_unit(self, key: str) -> float:
        digest = hashlib.sha256(f"{self.seed}:{key}".encode()).hexdigest()
        return int(digest[:8], 16) / 0xFFFFFFFF

    def complete(self, user_prompt: str, agent_meta: dict[str, Any]) -> dict[str, Any]:
        name = agent_meta["name"]
        country = agent_meta["country"]
        stance = float(agent_meta["stance"])
        language = agent_meta["language"]
        round_id = int(agent_meta["round_id"])
        policy = agent_meta.get("policy", "multilingual")
        facilitator = agent_meta.get("facilitator", False)
        memory_hint = agent_meta.get("memory_hint", "")

        # Cultural leanings encoded as soft biases.
        country_bias = {
            "China": 0.12,
            "Korea": -0.05,
            "Japan": 0.08,
            "United Kingdom": -0.18,
            "United States": 0.10,
        }.get(country, 0.0)

        social = 0.0
        hint = memory_hint.lower()
        # Memory content + window size both matter (ablation signal).
        mem_size = int(agent_meta.get("memory_size", 0) or 0)
        if "global" in hint or "council" in hint or "shared" in hint:
            social -= 0.03 * (1 + 0.15 * mem_size)
        if "sovereign" in hint or "national" in hint or "veto" in hint:
            social += 0.03 * (1 + 0.10 * mem_size)
        if mem_size == 0:
            # No memory → more idiosyncratic / less compromise.
            social += (self._hash_unit(f"nomem:{name}:{round_id}") - 0.5) * 0.08
        elif mem_size >= 10:
            # Long memory → mean-reversion toward mild global cooperation.
            social -= 0.05
        if facilitator:
            social -= 0.08  # chair nudges toward compromise

        noise = (self._hash_unit(f"{name}:{round_id}:{policy}:{mem_size}") - 0.5) * 0.12
        delta = _clip(country_bias * 0.15 + social + noise - 0.02 * stance, -0.25, 0.25)
        new_stance = _clip(stance + delta, -1.0, 1.0)

        if new_stance < -0.2:
            vote = "yes"
        elif new_stance > 0.35:
            vote = "no"
        else:
            vote = "conditional"

        # Language-flavored openings (short, illustrative; main body in English for readability).
        greetings = {
            "Chinese": "大家好。",
            "Korean": "안녕하세요.",
            "Japanese": "みなさん、こんにちは。",
            "English": "Colleagues,",
            "Spanish": "Colegas,",
            "French": "Chers collègues,",
        }
        greet = greetings.get(language, "Colleagues,")

        themes = {
            1: (
                "binding global standards reduce race-to-the-bottom risks"
                if new_stance < 0
                else "national governments must retain final authority over high-risk systems"
            ),
            2: (
                "shared multilingual benchmarks with privacy-preserving data trusts"
                if new_stance < 0.1
                else "cross-border data flows need country-level vetoes and localization"
            ),
            3: (
                "alignment should negotiate plural values rather than one cultural default"
                if new_stance < 0
                else "domestic social norms should constrain imported alignment defaults"
            ),
            4: (
                "fund open native-language tutors and shared curricula across our five countries"
                if True
                else ""
            ),
            5: (
                "I support a joint multilingual governance council with shared evaluation protocols"
                if vote == "yes"
                else (
                    "I can support a council only if national security carve-outs remain explicit"
                    if vote == "conditional"
                    else "I oppose a binding council that overrides national AI industrial policy"
                )
            ),
        }
        theme = themes.get(round_id, "we should keep talking carefully")

        if policy == "english_only":
            utterance = f"{greetings['English']} From {country}, {theme}."
            language_used = "English"
        elif language != "English":
            utterance = f"{greet} ({language}) From {country}: {theme}."
            language_used = language
        else:
            utterance = f"{greet} Representing {country}, {theme}."
            language_used = "English"

        allies = []
        if new_stance < -0.15:
            allies = ["United Kingdom", "Korea"]
        elif new_stance > 0.25:
            allies = ["United States", "China"]
        else:
            allies = ["Japan"]

        return {
            "utterance": utterance,
            "language_used": language_used,
            "stance_delta": round(delta, 4),
            "support_joint_council": vote,
            "allies_mentioned": allies,
            "reasoning": (
                f"Local policy for {name}: stance {stance:+.2f}->{new_stance:+.2f} "
                f"under {policy}; memory social={social:+.2f}."
            ),
            "_new_stance": new_stance,
        }


class OpenAILLM:
    def __init__(self, model: str | None = None):
        from openai import OpenAI

        base_url = os.environ.get("OPENAI_BASE_URL")
        api_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("SHUBIAOBIAO_API_KEY")
        if not api_key:
            raise RuntimeError("Set OPENAI_API_KEY (or SHUBIAOBIAO_API_KEY) for --backend openai")
        kwargs = {"api_key": api_key}
        if base_url:
            kwargs["base_url"] = base_url
        self.client = OpenAI(**kwargs)
        self.model = model or os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

    def complete(self, user_prompt: str, agent_meta: dict[str, Any]) -> dict[str, Any]:
        resp = self.client.chat.completions.create(
            model=self.model,
            temperature=0.7,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
        )
        text = resp.choices[0].message.content or "{}"
        return parse_json_response(text, agent_meta)


def parse_json_response(text: str, agent_meta: dict[str, Any]) -> dict[str, Any]:
    match = re.search(r"\{.*\}", text, flags=re.S)
    raw = match.group(0) if match else "{}"
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        data = {
            "utterance": text.strip()[:280] or "I need more time to consider.",
            "language_used": agent_meta.get("language", "English"),
            "stance_delta": 0.0,
            "support_joint_council": "conditional",
            "allies_mentioned": [],
            "reasoning": "fallback parse",
        }
    stance = float(agent_meta.get("stance", 0.0))
    delta = _clip(float(data.get("stance_delta", 0.0)), -0.25, 0.25)
    data["stance_delta"] = delta
    data["_new_stance"] = _clip(stance + delta, -1.0, 1.0)
    if data.get("support_joint_council") not in {"yes", "conditional", "no"}:
        data["support_joint_council"] = "conditional"
    data.setdefault("utterance", "")
    data.setdefault("language_used", agent_meta.get("language", "English"))
    data.setdefault("allies_mentioned", [])
    data.setdefault("reasoning", "")
    return data


def build_backend(name: str, seed: int = 7):
    if name == "openai":
        return OpenAILLM()
    return LocalPolicyLLM(seed=seed)
