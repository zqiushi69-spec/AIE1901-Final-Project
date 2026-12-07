#!/usr/bin/env python3
"""Run Option B multilingual conference experiments and export artifacts."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from conference import run_conference
from visualize import (
    plot_architecture,
    plot_final_votes,
    plot_language_pie,
    plot_stance_trajectories,
    plot_variant_comparison,
)

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
FIG = ROOT / "figures"
REPO_FIG = ROOT.parent / "figures" / "option_b"


EXPERIMENTS = [
    {"variant": "english_only", "memory_size": 3, "tag": "english_only_mem3"},
    {"variant": "multilingual", "memory_size": 3, "tag": "multilingual_mem3"},
    {"variant": "facilitated", "memory_size": 3, "tag": "facilitated_mem3"},
    {"variant": "multilingual", "memory_size": 0, "tag": "multilingual_mem0"},
    {"variant": "multilingual", "memory_size": 10, "tag": "multilingual_mem10"},
]


def save_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def export_readable_transcript(result: dict, path: Path) -> None:
    lines = [
        f"# SummitSim transcript — {result['variant']} (memory={result['memory_size']})",
        "",
    ]
    current = None
    for turn in result["transcript"]:
        if turn["round_id"] != current:
            current = turn["round_id"]
            lines.append(f"## Round {current}: {turn['title']}")
            lines.append("")
        lines.append(
            f"- **{turn['speaker']}** ({turn['country']}, {turn['language']}): {turn['utterance']}"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Option B multilingual conference sim")
    parser.add_argument("--backend", choices=["local", "openai"], default="local")
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--max-rounds", type=int, default=5)
    args = parser.parse_args()

    DATA.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    REPO_FIG.mkdir(parents=True, exist_ok=True)

    plot_architecture(FIG / "architecture.png")

    summary = []
    primary = None

    for exp in EXPERIMENTS:
        print(f"Running {exp['tag']} ...")
        result = run_conference(
            variant=exp["variant"],
            memory_size=exp["memory_size"],
            seed=args.seed,
            backend_name=args.backend,
            max_rounds=args.max_rounds,
        )
        save_json(DATA / f"{exp['tag']}.json", result)
        export_readable_transcript(result, DATA / f"{exp['tag']}_transcript.md")
        plot_stance_trajectories(result, FIG / f"{exp['tag']}_stances.png")
        plot_language_pie(result, FIG / f"{exp['tag']}_languages.png")
        plot_final_votes(result, FIG / f"{exp['tag']}_votes.png")

        summary.append(
            {
                "tag": exp["tag"],
                "variant": exp["variant"],
                "memory_size": exp["memory_size"],
                "metrics": result["metrics"],
            }
        )
        if exp["tag"] == "multilingual_mem3":
            primary = result

    save_json(DATA / "comparison_summary.json", summary)
    plot_variant_comparison(summary, FIG)

    # Copy key figures for slides/video
    for name in [
        "architecture.png",
        "compare_variants.png",
        "multilingual_mem3_stances.png",
        "multilingual_mem3_languages.png",
        "multilingual_mem3_votes.png",
        "english_only_mem3_languages.png",
        "facilitated_mem3_stances.png",
        "multilingual_mem0_stances.png",
        "multilingual_mem10_stances.png",
    ]:
        src = FIG / name
        if src.exists():
            shutil.copy2(src, REPO_FIG / name)
            shutil.copy2(src, ROOT.parent / "figures" / name)

    # Compact human summary
    lines = ["Option B experiment summary", "=" * 28, ""]
    for s in summary:
        m = s["metrics"]
        lines.append(
            f"{s['tag']}: consensus={m['consensus_score']:.2f}, "
            f"lang_div={m['language_diversity']}, stance_std={m['stance_std']:.3f}, "
            f"votes Y/C/N={m['votes_yes']}/{m['votes_conditional']}/{m['votes_no']}"
        )
    (DATA / "summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    if primary:
        print(
            f"\nPrimary scenario utterances: {primary['metrics']['total_utterances']} "
            f"| languages: {primary['language_counts']}"
        )
    print(f"\nArtifacts written under {DATA} and {FIG}")


if __name__ == "__main__":
    main()
