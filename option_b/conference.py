"""Core conference simulation loop."""

from __future__ import annotations

import copy
import statistics
from typing import Any

from agents import AGENDA, Agent, create_delegates
from llm_backend import SYSTEM_PROMPT, build_backend


def memory_window(agent: Agent, window: int) -> list[dict[str, Any]]:
    if window <= 0:
        return []
    return agent.memory[-window:]


def format_memory(entries: list[dict[str, Any]]) -> str:
    if not entries:
        return "(no recent memory)"
    lines = []
    for e in entries:
        lines.append(
            f"- R{e['round_id']} {e['speaker']} ({e['language']}): {e['utterance'][:120]}"
        )
    return "\n".join(lines)


def build_user_prompt(
    agent: Agent,
    agenda_item: dict[str, Any],
    language: str,
    recent_public: list[dict[str, Any]],
    window: int,
    policy: str,
) -> str:
    mem = format_memory(memory_window(agent, window))
    public = format_memory(recent_public[-6:])
    return (
        f"{SYSTEM_PROMPT}\n\n"
        f"=== YOUR PROFILE ===\n{agent.as_prompt_block()}\n\n"
        f"=== LANGUAGE POLICY ===\n{policy}\n"
        f"You should primarily speak in: {language}\n\n"
        f"=== AGENDA ROUND {agenda_item['round_id']}: {agenda_item['title']} ===\n"
        f"{agenda_item['prompt']}\n\n"
        f"=== RECENT PUBLIC FLOOR ===\n{public}\n\n"
        f"=== YOUR PRIVATE MEMORY WINDOW (size={window}) ===\n{mem}\n"
    )


def speaking_order(agents: list[Agent], round_id: int) -> list[Agent]:
    """Rotate order so no country always speaks first."""
    shift = (round_id - 1) % len(agents)
    return agents[shift:] + agents[:shift]


def run_conference(
    variant: str = "multilingual",
    memory_size: int = 3,
    seed: int = 7,
    backend_name: str = "local",
    max_rounds: int | None = None,
) -> dict[str, Any]:
    """
    Variants:
      - english_only: everyone forced to English
      - multilingual: choose preferred shared language with previous speaker
      - facilitated: chair (Yuki Sato) opens each round with a bridging summary nudge
      - mem0 / mem3 / mem10 can be set via memory_size
    """
    agents = create_delegates()
    backend = build_backend(backend_name, seed=seed)
    agenda = AGENDA[: max_rounds or len(AGENDA)]

    policy = "english_only" if variant == "english_only" else "multilingual"
    facilitated = variant == "facilitated"

    transcript: list[dict[str, Any]] = []
    stance_history: list[dict[str, float]] = []
    language_counts: dict[str, int] = {}
    vote_history: list[dict[str, str]] = []

    # Initial stance snapshot
    stance_history.append({a.agent_id: a.initial_stance for a in agents})
    stances = {a.agent_id: a.initial_stance for a in agents}

    public_floor: list[dict[str, Any]] = []

    for item in agenda:
        order = speaking_order(agents, item["round_id"])
        if facilitated:
            # Move mediator earlier in the queue.
            order = sorted(order, key=lambda a: 0 if a.agent_id == "JP_F" else 1)

        round_votes: dict[str, str] = {}
        prev_speaker = None

        for agent in order:
            if prev_speaker is None:
                language = "English" if policy == "english_only" else agent.native_language
                # Prefer English for opening remarks if English-capable under multilingual
                if policy != "english_only" and "English" in agent.languages:
                    # Native greeting flavor still allowed via backend.
                    language = agent.native_language
            else:
                language = agent.preferred_language(prev_speaker, policy=policy)

            prompt = build_user_prompt(
                agent=agent,
                agenda_item=item,
                language=language,
                recent_public=public_floor,
                window=memory_size,
                policy=policy,
            )
            meta = {
                "name": agent.name,
                "country": agent.country,
                "stance": stances[agent.agent_id],
                "language": language,
                "round_id": item["round_id"],
                "policy": policy,
                "facilitator": facilitated and agent.agent_id == "JP_F",
                "memory_hint": format_memory(public_floor[-max(4, memory_size) :]),
                "memory_size": memory_size,
            }
            result = backend.complete(prompt, meta)
            new_stance = float(result.get("_new_stance", stances[agent.agent_id]))
            stances[agent.agent_id] = new_stance
            agent.initial_stance = new_stance  # keep profile text in sync

            lang_used = str(result.get("language_used") or language)
            if policy == "english_only":
                lang_used = "English"
            language_counts[lang_used] = language_counts.get(lang_used, 0) + 1

            entry = {
                "round_id": item["round_id"],
                "title": item["title"],
                "speaker_id": agent.agent_id,
                "speaker": agent.name,
                "country": agent.country,
                "gender": agent.gender,
                "language": lang_used,
                "utterance": result.get("utterance", ""),
                "stance": new_stance,
                "stance_delta": result.get("stance_delta", 0.0),
                "support_joint_council": result.get("support_joint_council", "conditional"),
                "allies_mentioned": result.get("allies_mentioned", []),
                "reasoning": result.get("reasoning", ""),
                "variant": variant,
                "memory_size": memory_size,
            }
            transcript.append(entry)
            public_floor.append(entry)
            agent.memory.append(entry)
            round_votes[agent.agent_id] = entry["support_joint_council"]
            prev_speaker = agent

        stance_history.append(copy.deepcopy(stances))
        vote_history.append(round_votes)

    # Metrics
    final_stances = list(stances.values())
    mean_stance = statistics.fmean(final_stances)
    stance_std = statistics.pstdev(final_stances) if len(final_stances) > 1 else 0.0
    final_votes = vote_history[-1] if vote_history else {}
    yes = sum(1 for v in final_votes.values() if v == "yes")
    cond = sum(1 for v in final_votes.values() if v == "conditional")
    no = sum(1 for v in final_votes.values() if v == "no")
    # Soft consensus: yes + 0.5*conditional over N
    consensus = (yes + 0.5 * cond) / max(1, len(final_votes))
    lang_diversity = len(language_counts)

    # Cross-gender & cross-country interaction proxy: count language switches after different country
    cross_country_turns = 0
    for i in range(1, len(transcript)):
        if transcript[i]["country"] != transcript[i - 1]["country"]:
            cross_country_turns += 1

    return {
        "variant": variant,
        "memory_size": memory_size,
        "seed": seed,
        "backend": backend_name,
        "agents": [
            {
                "agent_id": a.agent_id,
                "name": a.name,
                "gender": a.gender,
                "country": a.country,
                "languages": a.languages,
                "final_stance": stances[a.agent_id],
                "final_vote": final_votes.get(a.agent_id),
            }
            for a in agents
        ],
        "transcript": transcript,
        "stance_history": stance_history,
        "vote_history": vote_history,
        "language_counts": language_counts,
        "metrics": {
            "mean_final_stance": mean_stance,
            "stance_std": stance_std,
            "votes_yes": yes,
            "votes_conditional": cond,
            "votes_no": no,
            "consensus_score": consensus,
            "language_diversity": lang_diversity,
            "cross_country_turns": cross_country_turns,
            "total_utterances": len(transcript),
        },
    }
