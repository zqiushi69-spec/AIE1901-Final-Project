"""Agent profiles for the multilingual conference simulation."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Agent:
    agent_id: str
    name: str
    gender: str  # male | female
    country: str
    native_language: str
    languages: list[str]
    role: str
    personality: str
    cultural_values: list[str]
    initial_stance: float  # -1 globalist ... +1 nationalist on AI governance
    memory: list[dict[str, Any]] = field(default_factory=list)

    def speakable_with(self, other: "Agent") -> list[str]:
        """Languages both agents can use."""
        return [lang for lang in self.languages if lang in other.languages]

    def preferred_language(self, other: "Agent", policy: str = "multilingual") -> str:
        overlap = self.speakable_with(other)
        if policy == "english_only":
            return "English"
        if not overlap:
            return "English"
        # Prefer shared native/cultural language if available, else English, else first overlap.
        for preferred in (self.native_language, other.native_language, "English"):
            if preferred in overlap:
                return preferred
        return overlap[0]

    def as_prompt_block(self) -> str:
        return (
            f"Name: {self.name} ({self.gender})\n"
            f"Country: {self.country}\n"
            f"Role: {self.role}\n"
            f"Native language: {self.native_language}\n"
            f"Languages: {', '.join(self.languages)}\n"
            f"Personality: {self.personality}\n"
            f"Cultural values: {', '.join(self.cultural_values)}\n"
            f"Current stance on global AI governance (-1=global standards, +1=national control): "
            f"{self.initial_stance:+.2f}"
        )


def create_delegates() -> list[Agent]:
    """Five country pairs (5M/5F) for the summit."""
    return [
        Agent(
            agent_id="CN_M",
            name="Wei Chen",
            gender="male",
            country="China",
            native_language="Chinese",
            languages=["Chinese", "English", "Japanese"],
            role="AI policy researcher",
            personality="pragmatic, consensus-seeking, historically grounded",
            cultural_values=["harmony", "long-term planning", "state capacity"],
            initial_stance=0.35,
        ),
        Agent(
            agent_id="CN_F",
            name="Li Na",
            gender="female",
            country="China",
            native_language="Chinese",
            languages=["Chinese", "English", "Korean"],
            role="NLP engineer & translator",
            personality="curious, precise, bridge-builder",
            cultural_values=["education", "mutual respect", "practical innovation"],
            initial_stance=0.10,
        ),
        Agent(
            agent_id="KR_M",
            name="Min-jun Park",
            gender="male",
            country="Korea",
            native_language="Korean",
            languages=["Korean", "English", "Chinese"],
            role="startup founder (AI safety tooling)",
            personality="fast-moving, competitive, collaborative under pressure",
            cultural_values=["speed", "tech excellence", "export competitiveness"],
            initial_stance=-0.15,
        ),
        Agent(
            agent_id="KR_F",
            name="Soo-yeon Kim",
            gender="female",
            country="Korea",
            native_language="Korean",
            languages=["Korean", "English", "Japanese"],
            role="digital ethics scholar",
            personality="empathetic, analytical, rights-oriented",
            cultural_values=["fairness", "youth voice", "cultural nuance"],
            initial_stance=-0.25,
        ),
        Agent(
            agent_id="JP_M",
            name="Hiro Tanaka",
            gender="male",
            country="Japan",
            native_language="Japanese",
            languages=["Japanese", "English", "Chinese"],
            role="robotics & standards engineer",
            personality="cautious, detail-oriented, protocol-focused",
            cultural_values=["quality", "safety-first", "consensus ritual"],
            initial_stance=0.20,
        ),
        Agent(
            agent_id="JP_F",
            name="Yuki Sato",
            gender="female",
            country="Japan",
            native_language="Japanese",
            languages=["Japanese", "English", "Korean"],
            role="education technologist",
            personality="warm, reflective, multilingual mediator",
            cultural_values=["inclusion", "lifelong learning", "politeness"],
            initial_stance=-0.05,
        ),
        Agent(
            agent_id="UK_M",
            name="James Wilson",
            gender="male",
            country="United Kingdom",
            native_language="English",
            languages=["English", "French", "Chinese"],
            role="parliamentary science advisor",
            personality="witty, procedural, risk-aware",
            cultural_values=["rule of law", "evidence-based policy", "debate"],
            initial_stance=-0.40,
        ),
        Agent(
            agent_id="UK_F",
            name="Emily Brown",
            gender="female",
            country="United Kingdom",
            native_language="English",
            languages=["English", "Spanish", "Japanese"],
            role="civil-society advocate",
            personality="principled, articulate, coalition-builder",
            cultural_values=["transparency", "privacy", "public interest"],
            initial_stance=-0.55,
        ),
        Agent(
            agent_id="US_M",
            name="Michael Johnson",
            gender="male",
            country="United States",
            native_language="English",
            languages=["English", "Spanish", "Chinese"],
            role="tech-policy lobbyist",
            personality="assertive, market-oriented, optimistic",
            cultural_values=["innovation", "competition", "individual liberty"],
            initial_stance=0.45,
        ),
        Agent(
            agent_id="US_F",
            name="Sophia Martinez",
            gender="female",
            country="United States",
            native_language="English",
            languages=["English", "Spanish", "Korean"],
            role="university AI ethics lead",
            personality="inclusive, systems-thinking, diplomatic",
            cultural_values=["diversity", "accountability", "open science"],
            initial_stance=-0.30,
        ),
    ]


AGENDA = [
    {
        "round_id": 1,
        "title": "Opening: Global standards vs national AI control",
        "prompt": (
            "Should AI governance prioritize binding global standards, or leave primary control "
            "to national governments? Defend your position with cultural and practical reasons."
        ),
    },
    {
        "round_id": 2,
        "title": "Data sovereignty and cross-border research",
        "prompt": (
            "How should countries share training data and evaluation benchmarks while protecting "
            "sovereignty, privacy, and minority languages?"
        ),
    },
    {
        "round_id": 3,
        "title": "Cultural values in AI alignment",
        "prompt": (
            "Whose values should multilingual AI systems prioritize when cultures disagree "
            "(e.g., privacy vs. collective harmony, free speech vs. social order)?"
        ),
    },
    {
        "round_id": 4,
        "title": "Multilingual education and youth access",
        "prompt": (
            "Propose one concrete conference action so students in all five countries can learn "
            "with AI tutors in their native languages without deepening inequality."
        ),
    },
    {
        "round_id": 5,
        "title": "Closing consensus vote",
        "prompt": (
            "Based on prior discussion, state whether you support a joint communiqué calling for "
            "a multilingual AI governance council with shared evaluation protocols. "
            "Give a short yes/conditional/no and one condition if needed."
        ),
    },
]
