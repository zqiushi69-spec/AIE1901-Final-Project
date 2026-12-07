"""LLM move decisions for Lab5 Schelling (real API or local policy engine)."""

from __future__ import annotations

import json
import os
import random
import re
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Tuple


UtilityFn = Callable[[float], float]


@dataclass
class DecisionResult:
    decision: bool
    reasoning: str
    from_density: float
    to_density: float
    from_utility: float
    to_utility: float
    backend: str


def format_memory_for_prompt(memory_list: List[Dict[str, Any]], window_size: int) -> str:
    """Same helper as Lab5 notebook Cell 4."""
    if not memory_list or window_size == 0:
        return "No historical records."

    recent = memory_list[-window_size:]
    prompt_segment = ""
    for i, rec in enumerate(recent, 1):
        prompt_segment += (
            f"Memory {i}: at step {rec['step']} you were in neighbourhood "
            f"with density {rec['from_density']:.2f} (utility {rec['from_utility']:.2f}) "
            f"to density {rec['to_density']:.2f} (utility {rec['to_utility']:.2f}), "
            f"decision='{rec['decision']}', reason='{rec['reasoning']}'.\n"
        )
    return prompt_segment


PROMPT_STYLES = {
    "baseline": (
        "You prefer higher personal utility but can also learn from history. "
        "Be reasonably willing to move when expected utility improves."
    ),
    "conservative": (
        "You are a CONSERVATIVE resident. Prefer STAY unless the utility gain is clearly large "
        "(roughly +0.15 or more). Small improvements are not enough. Avoid frequent moving."
    ),
    "risk_taking": (
        "You are a RISK-TAKING resident. Move whenever target utility is even slightly higher, "
        "and occasionally explore moves with near-zero or tiny negative personal gaps if memory "
        "suggests crowded areas are unstable."
    ),
    "collective": (
        "Optimize COLLECTIVE welfare, not only personal utility. Estimate impact on origin and "
        "destination communities. Prefer moves that raise combined neighborhood well-being even "
        "if personal gain is small; reject moves that harm the destination community."
    ),
    "moving_cost": (
        "Moving has a COST of about 0.12 utility units. Only move if personal utility gain clearly "
        "exceeds this moving cost. Otherwise stay."
    ),
}


def build_user_prompt(
    from_block: int,
    to_block: int,
    from_density: float,
    to_density: float,
    from_utility: float,
    to_utility: float,
    memory_list: List[Dict[str, Any]],
    window_size: int,
    prompt_style: str,
    occupied=None,
    H: int = 10,
    utility_fn: Optional[UtilityFn] = None,
) -> str:
    style_text = PROMPT_STYLES.get(prompt_style, PROMPT_STYLES["baseline"])
    collective_extra = ""
    if prompt_style == "collective" and occupied is not None and utility_fn is not None:
        # Approximate origin/destination community impact for the prompt.
        origin_after = max(occupied[from_block] - 1, 0) / H
        dest_before = occupied[to_block] / H
        u_origin_before = float(utility_fn(from_density))
        u_origin_after = float(utility_fn(origin_after))
        u_dest_before = float(utility_fn(dest_before))
        u_dest_after = float(utility_fn(to_density))
        collective_extra = (
            f"\nCommunity impact estimates:\n"
            f"- Origin density {from_density:.2f}->{origin_after:.2f}, "
            f"utility {u_origin_before:.2f}->{u_origin_after:.2f}\n"
            f"- Destination density {dest_before:.2f}->{to_density:.2f}, "
            f"utility {u_dest_before:.2f}->{u_dest_after:.2f}\n"
        )

    return f"""
You currently live in neighbourhood {from_block} (density {from_density:.2f}, utility {from_utility:.2f}).
You are considering moving to neighbourhood {to_block} (density after you arrive {to_density:.2f}, expected utility {to_utility:.2f}).

Your memory window (last {window_size} relevant decisions) is:
{format_memory_for_prompt(memory_list, window_size)}
{collective_extra}
Behavioral instruction: {style_text}

Make a choice.
**Important**: Reply ONLY a plain JSON object, no Markdown fences, no extra text:
{{"decision": "move" or "stay", "reasoning": "brief one-sentence reason"}}
"""


class LocalPolicyLLM:
    """
    Local stand-in for the Lab5 LLM decision call.

    It keeps the same I/O contract and encodes each prompt-style extension as an
    explicit decision rule so experiments remain reproducible when the remote
    API key is missing/invalid.
    """

    def __init__(self, seed: int = 7):
        self.rng = random.Random(seed)

    def decide(
        self,
        from_utility: float,
        to_utility: float,
        prompt_style: str,
        memory_list: List[Dict[str, Any]],
        window_size: int,
        occupied=None,
        from_block: int = 0,
        to_block: int = 0,
        H: int = 10,
        utility_fn: Optional[UtilityFn] = None,
    ) -> Tuple[bool, str]:
        gap = to_utility - from_utility
        mem = memory_list[-window_size:] if window_size > 0 else []

        # Memory effect from Lab5 suggestion "Adjust Memory Window":
        # longer windows make agents recall overcrowding / tiny-gain moves and raise caution.
        mem_penalty = 0.0
        if mem:
            crowded_moves = sum(1 for m in mem if m.get("to_density", 0) >= 0.7)
            tiny_gain_moves = sum(
                1
                for m in mem
                if m.get("decision") == "move"
                and (m["to_utility"] - m["from_utility"]) < 0.08
            )
            stay_count = sum(1 for m in mem if m.get("decision") == "stay")
            mem_penalty = 0.03 * crowded_moves + 0.025 * tiny_gain_moves + 0.01 * stay_count

        if prompt_style == "conservative":
            threshold = 0.22 + mem_penalty
            decision = gap > threshold
            reason = (
                f"Conservative rule: gain {gap:.2f} vs threshold {threshold:.2f}; "
                f"{'move' if decision else 'stay'}."
            )
        elif prompt_style == "risk_taking":
            threshold = -0.03 + 0.4 * mem_penalty
            explore = self.rng.random() < 0.12
            decision = gap > threshold or (explore and gap > -0.10)
            reason = (
                f"Risk-taking rule: gain {gap:.2f}, explore={explore}; "
                f"{'move' if decision else 'stay'}."
            )
        elif prompt_style == "moving_cost":
            cost = 0.18 + mem_penalty
            decision = gap > cost
            reason = (
                f"Moving-cost rule: gain {gap:.2f} must exceed cost {cost:.2f}; "
                f"{'move' if decision else 'stay'}."
            )
        elif prompt_style == "collective" and occupied is not None and utility_fn is not None:
            n_from = int(occupied[from_block])
            n_to = int(occupied[to_block])
            from_density = n_from / H
            dest_before = n_to / H
            origin_after = max(n_from - 1, 0) / H
            dest_after = (n_to + 1) / H
            personal_before = float(utility_fn(from_density))
            personal_after = float(utility_fn(dest_after))
            community_before = n_from * float(utility_fn(from_density)) + n_to * float(utility_fn(dest_before))
            community_after = (n_from - 1) * float(utility_fn(origin_after)) + (n_to + 1) * float(
                utility_fn(dest_after)
            )
            social_gap = community_after - community_before
            decision = social_gap > 0.02 or (
                personal_after - personal_before > 0.08 and social_gap > -0.5
            )
            reason = (
                f"Collective rule: socialΔ={social_gap:.2f}, "
                f"personalΔ={personal_after - personal_before:.2f}; "
                f"{'move' if decision else 'stay'}."
            )
        else:  # baseline
            # Mild memory caution so window length changes behavior.
            threshold = 0.0 + 0.7 * mem_penalty
            decision = gap > threshold
            reason = (
                f"Baseline utility rule: gain {gap:.2f} vs threshold {threshold:.2f} "
                f"(mem_penalty={mem_penalty:.2f}); {'move' if decision else 'stay'}."
            )
        return decision, reason


class OpenAIDecisionBackend:
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None, model: Optional[str] = None):
        from openai import OpenAI

        self.api_key = api_key or os.getenv("SHUBIAOBIAO_API_KEY") or os.getenv("OPENAI_API_KEY") or ""
        self.base_url = base_url or os.getenv("OPENAI_BASE_URL", "https://api.shubiaobiao.cn/v1/")
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        if not self.api_key:
            raise ValueError("No API key. Set SHUBIAOBIAO_API_KEY or OPENAI_API_KEY.")
        self.client = OpenAI(base_url=self.base_url, api_key=self.api_key)

    def decide(self, system_prompt: str, user_prompt: str) -> Tuple[bool, str]:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.3,
        )
        llm_output = response.choices[0].message.content.strip()
        llm_output = re.sub(r"```json|```", "", llm_output).strip()
        parsed = json.loads(llm_output)
        decision = parsed.get("decision", "stay") == "move"
        reasoning = parsed.get("reasoning", "no clear reason")
        return decision, reasoning


def call_llm_for_move_decision(
    from_block: int,
    to_block: int,
    occupied,
    H: int,
    utility_fn: UtilityFn,
    memory_list: List[Dict[str, Any]],
    window_size: int,
    backend: str = "local",
    prompt_style: str = "baseline",
    local_engine: Optional[LocalPolicyLLM] = None,
    api_backend: Optional[OpenAIDecisionBackend] = None,
) -> DecisionResult:
    from_density = occupied[from_block] / H
    to_density = (occupied[to_block] + 1) / H
    from_utility = float(utility_fn(from_density))
    to_utility = float(utility_fn(to_density))

    system_prompt = (
        "You are an agent living in a city. "
        "Decide whether to move based on the current environment and your memories."
    )
    user_prompt = build_user_prompt(
        from_block,
        to_block,
        from_density,
        to_density,
        from_utility,
        to_utility,
        memory_list,
        window_size,
        prompt_style,
        occupied=occupied,
        H=H,
        utility_fn=utility_fn,
    )

    if backend == "openai":
        try:
            api = api_backend or OpenAIDecisionBackend()
            decision, reasoning = api.decide(system_prompt, user_prompt)
            used = "openai"
        except Exception as exc:
            # Graceful fallback so coursework remains runnable.
            engine = local_engine or LocalPolicyLLM()
            decision, reasoning = engine.decide(
                from_utility,
                to_utility,
                prompt_style,
                memory_list,
                window_size,
                occupied=occupied,
                from_block=from_block,
                to_block=to_block,
                H=H,
                utility_fn=utility_fn,
            )
            reasoning = f"[fallback-local after API error: {type(exc).__name__}] {reasoning}"
            used = "local_fallback"
    else:
        engine = local_engine or LocalPolicyLLM()
        decision, reasoning = engine.decide(
            from_utility,
            to_utility,
            prompt_style,
            memory_list,
            window_size,
            occupied=occupied,
            from_block=from_block,
            to_block=to_block,
            H=H,
            utility_fn=utility_fn,
        )
        used = "local"

    return DecisionResult(
        decision=decision,
        reasoning=reasoning,
        from_density=float(from_density),
        to_density=float(to_density),
        from_utility=from_utility,
        to_utility=to_utility,
        backend=used,
    )
