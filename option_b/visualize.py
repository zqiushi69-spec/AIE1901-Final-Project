"""Plots for Option B conference experiments."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np


def plot_stance_trajectories(result: dict[str, Any], out: Path, title: str | None = None):
    history = result["stance_history"]
    agent_ids = list(history[0].keys())
    id_to_name = {a["agent_id"]: a["name"].split()[0] for a in result["agents"]}
    rounds = list(range(len(history)))

    fig, ax = plt.subplots(figsize=(10, 5.5))
    cmap = plt.get_cmap("tab10")
    for i, aid in enumerate(agent_ids):
        ys = [h[aid] for h in history]
        ax.plot(rounds, ys, marker="o", label=id_to_name.get(aid, aid), color=cmap(i % 10))
    ax.axhline(0, color="gray", lw=1, ls="--")
    ax.set_xlabel("Round (0=initial)")
    ax.set_ylabel("Stance (−1 globalist … +1 nationalist)")
    ax.set_title(title or f"Stance trajectories — {result['variant']}")
    ax.legend(ncol=5, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.12))
    fig.tight_layout()
    fig.savefig(out, dpi=140, bbox_inches="tight")
    plt.close(fig)


def plot_language_pie(result: dict[str, Any], out: Path):
    counts = result["language_counts"]
    labels = list(counts.keys())
    sizes = [counts[k] for k in labels]
    fig, ax = plt.subplots(figsize=(6.5, 6.5))
    ax.pie(sizes, labels=labels, autopct="%1.0f%%", startangle=90)
    ax.set_title(f"Language use — {result['variant']} (mem={result['memory_size']})")
    fig.tight_layout()
    fig.savefig(out, dpi=140, bbox_inches="tight")
    plt.close(fig)


def plot_variant_comparison(summary: list[dict[str, Any]], out_dir: Path):
    names = [s["variant"] for s in summary]
    consensus = [s["metrics"]["consensus_score"] for s in summary]
    diversity = [s["metrics"]["language_diversity"] for s in summary]
    stds = [s["metrics"]["stance_std"] for s in summary]

    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    axes[0].bar(names, consensus, color="#2F6F8F")
    axes[0].set_title("Consensus score")
    axes[0].set_ylim(0, 1)
    axes[0].tick_params(axis="x", rotation=20)

    axes[1].bar(names, diversity, color="#C26A3E")
    axes[1].set_title("Language diversity (#)")
    axes[1].tick_params(axis="x", rotation=20)

    axes[2].bar(names, stds, color="#5B8C5A")
    axes[2].set_title("Final stance std (polarization)")
    axes[2].tick_params(axis="x", rotation=20)

    fig.suptitle("Option B variant comparison", y=1.02)
    fig.tight_layout()
    fig.savefig(out_dir / "compare_variants.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def plot_final_votes(result: dict[str, Any], out: Path):
    agents = result["agents"]
    labels = [a["name"].split()[0] for a in agents]
    mapping = {"yes": 1.0, "conditional": 0.5, "no": 0.0}
    vals = [mapping.get(a.get("final_vote"), 0.5) for a in agents]
    colors = ["#2A9D8F" if v == 1 else ("#E9C46A" if v == 0.5 else "#E76F51") for v in vals]

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.bar(labels, vals, color=colors)
    ax.set_ylim(0, 1.15)
    ax.set_ylabel("Support (yes=1, conditional=0.5, no=0)")
    ax.set_title(f"Closing votes — {result['variant']}")
    for i, a in enumerate(agents):
        ax.text(i, vals[i] + 0.03, a.get("final_vote", "?"), ha="center", fontsize=8)
    fig.tight_layout()
    fig.savefig(out, dpi=140, bbox_inches="tight")
    plt.close(fig)


def plot_architecture(out: Path):
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.axis("off")
    boxes = [
        (0.05, 0.55, "10 Delegates\n5M/5F · CN/KR/JP/UK/US"),
        (0.35, 0.55, "Agenda Rounds\n5 conference topics"),
        (0.65, 0.55, "LLM Decision\nJSON utterance+stance"),
        (0.20, 0.15, "Language Policy\nEN-only / Multilingual / Facilitated"),
        (0.55, 0.15, "Memory Window\n0 / 3 / 10 recent turns"),
    ]
    for x, y, text in boxes:
        ax.add_patch(plt.Rectangle((x, y), 0.28, 0.28, fill=True, color="#E8EEF4", ec="#1F4E79", lw=2))
        ax.text(x + 0.14, y + 0.14, text, ha="center", va="center", fontsize=10)
    ax.annotate("", xy=(0.35, 0.69), xytext=(0.33, 0.69), arrowprops=dict(arrowstyle="->", lw=2))
    ax.annotate("", xy=(0.65, 0.69), xytext=(0.63, 0.69), arrowprops=dict(arrowstyle="->", lw=2))
    ax.annotate("", xy=(0.34, 0.43), xytext=(0.49, 0.55), arrowprops=dict(arrowstyle="->", lw=1.5))
    ax.annotate("", xy=(0.69, 0.43), xytext=(0.79, 0.55), arrowprops=dict(arrowstyle="->", lw=1.5))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_title("SummitSim architecture", fontsize=14, pad=12)
    fig.tight_layout()
    fig.savefig(out, dpi=140, bbox_inches="tight")
    plt.close(fig)
