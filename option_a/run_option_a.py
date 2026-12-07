#!/usr/bin/env python3
"""
AIE1901 Option A runner.

Baseline: Lab5 LLM-Schelling loop (modular schelling/ package unchanged).
Extensions (≥2 from Lab5 suggested explorations):
  1) Memory-window ablation: 0 / 3 / 10
  2) Prompt personality: baseline / conservative / risk_taking
  3) Extra Lab5 suggestions: collective utility + moving_cost

Default backend is `local` (reproducible policy engine with the same JSON-style
decision interface) because the course notebook API token returned 401 here.
Pass --backend openai with a valid key to use a real LLM.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from schelling import agent_selector, initialization, stop_criterion, target_selector, utils
from llm_decision import LocalPolicyLLM, call_llm_for_move_decision


def global_utility(occupied: np.ndarray, H: int) -> float:
    dens = occupied / H
    util = utils.triangle_utility(dens)
    return float(np.sum(dens * util))


def run_once(
    *,
    Q: int,
    H: int,
    rho0: float,
    max_steps: int,
    memory_window: int,
    prompt_style: str,
    seed: int,
    backend: str,
) -> dict:
    np.random.seed(seed)
    engine = LocalPolicyLLM(seed=seed)
    occupied = initialization.init_random(Q, H, rho0)
    initial = occupied.copy()
    agent_memory = []
    decision_log = []

    step = 0
    while True:
        if stop_criterion.stop_after_fixed_steps(step, max_steps):
            break

        from_block = agent_selector.select_agent_random(occupied)
        to_block = target_selector.select_target_random_cell(occupied, H)
        if from_block is None or to_block is None:
            break

        result = call_llm_for_move_decision(
            from_block,
            to_block,
            occupied,
            H,
            utils.triangle_utility,
            agent_memory,
            memory_window,
            backend=backend,
            prompt_style=prompt_style,
            local_engine=engine,
        )

        if result.decision:
            occupied[from_block] -= 1
            occupied[to_block] += 1

        rec = {
            "step": step,
            "from_block": int(from_block),
            "to_block": int(to_block),
            "from_density": result.from_density,
            "to_density": result.to_density,
            "from_utility": result.from_utility,
            "to_utility": result.to_utility,
            "decision": "move" if result.decision else "stay",
            "reasoning": result.reasoning,
            "backend": result.backend,
        }
        agent_memory.append(rec)
        if len(agent_memory) > max(memory_window * 10, 50):
            agent_memory.pop(0)
        decision_log.append(rec)
        step += 1

    move_ratio = (
        sum(1 for d in decision_log if d["decision"] == "move") / len(decision_log)
        if decision_log
        else 0.0
    )
    return {
        "memory_window": memory_window,
        "prompt_style": prompt_style,
        "seed": seed,
        "backend": backend,
        "steps": step,
        "move_ratio": round(move_ratio, 4),
        "initial_global_utility": round(global_utility(initial, H), 4),
        "final_global_utility": round(global_utility(occupied, H), 4),
        "utility_gain": round(global_utility(occupied, H) - global_utility(initial, H), 4),
        "final_mean_density": round(float(np.mean(occupied / H)), 4),
        "final_mean_utility": round(float(np.mean(utils.triangle_utility(occupied / H))), 4),
        "initial_occupied": initial.tolist(),
        "final_occupied": occupied.tolist(),
        "decision_log": decision_log,
    }


def plot_heat_compare(initial, final, H, Q, title, out_path: Path):
    rows = cols = int(np.sqrt(Q))
    init_u = utils.triangle_utility(np.array(initial) / H)
    final_u = utils.triangle_utility(np.array(final) / H)
    fig, ax = plt.subplots(2, 2, figsize=(7.2, 6.2))
    fig.suptitle(title, fontsize=11)

    def draw(axi, data, subtitle, cmap):
        im = axi.imshow(np.array(data).reshape(rows, cols), cmap=cmap, vmin=0, vmax=1)
        axi.set_title(subtitle, fontsize=9)
        axi.set_xticks([])
        axi.set_yticks([])
        grid = np.array(data).reshape(rows, cols)
        for i in range(rows):
            for j in range(cols):
                axi.text(j, i, f"{grid[i, j]:.2f}", ha="center", va="center", fontsize=7)
        return im

    im0 = draw(ax[0, 0], np.array(initial) / H, "Initial density", "Reds")
    im1 = draw(ax[0, 1], np.array(final) / H, "Final density", "Reds")
    im2 = draw(ax[1, 0], init_u, "Initial utility", "Blues")
    im3 = draw(ax[1, 1], final_u, "Final utility", "Blues")
    for im, axi in zip([im0, im1], ax[0]):
        fig.colorbar(im, ax=axi, shrink=0.7)
    for im, axi in zip([im2, im3], ax[1]):
        fig.colorbar(im, ax=axi, shrink=0.7)
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_metric_bars(rows, key, ylabel, title, out_path: Path):
    labels = [f"{r['prompt_style']}\nm={r['memory_window']}" for r in rows]
    vals = [r[key] for r in rows]
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.bar(range(len(vals)), vals, color="#1F4E79")
    ax.set_xticks(range(len(vals)))
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def parse_args():
    p = argparse.ArgumentParser(description="AIE1901 Option A — Lab5 Schelling extensions")
    p.add_argument("--backend", choices=["local", "openai"], default="local")
    p.add_argument("--max-steps", type=int, default=40)
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--Q", type=int, default=16)
    p.add_argument("--H", type=int, default=10)
    p.add_argument("--rho0", type=float, default=0.5)
    return p.parse_args()


def main():
    args = parse_args()
    data_dir = ROOT / "data"
    fig_dir = ROOT / "figures"
    data_dir.mkdir(exist_ok=True)
    fig_dir.mkdir(exist_ok=True)

    # Extension suite from Lab5 suggested explorations.
    experiments = [
        # Ext 1: memory window ablation (baseline prompt)
        {"name": "mem0_baseline", "memory_window": 0, "prompt_style": "baseline"},
        {"name": "mem3_baseline", "memory_window": 3, "prompt_style": "baseline"},
        {"name": "mem10_baseline", "memory_window": 10, "prompt_style": "baseline"},
        # Ext 2: prompt personality (fixed memory=3)
        {"name": "mem3_conservative", "memory_window": 3, "prompt_style": "conservative"},
        {"name": "mem3_risk_taking", "memory_window": 3, "prompt_style": "risk_taking"},
        # Ext 3 (extra Lab5 suggestions)
        {"name": "mem3_collective", "memory_window": 3, "prompt_style": "collective"},
        {"name": "mem3_moving_cost", "memory_window": 3, "prompt_style": "moving_cost"},
    ]

    summaries = []
    print(f"Backend={args.backend} steps={args.max_steps} seed={args.seed}")
    for cfg in experiments:
        print(f"Running {cfg['name']} ...")
        result = run_once(
            Q=args.Q,
            H=args.H,
            rho0=args.rho0,
            max_steps=args.max_steps,
            memory_window=cfg["memory_window"],
            prompt_style=cfg["prompt_style"],
            seed=args.seed,
            backend=args.backend,
        )
        result["name"] = cfg["name"]
        out_json = data_dir / f"{cfg['name']}.json"
        # Keep full log in file; compact summary for comparison table.
        out_json.write_text(json.dumps(result, indent=2), encoding="utf-8")
        plot_heat_compare(
            result["initial_occupied"],
            result["final_occupied"],
            args.H,
            args.Q,
            f"{cfg['name']} ({args.max_steps} steps)",
            fig_dir / f"{cfg['name']}_heatmaps.png",
        )
        compact = {k: result[k] for k in [
            "name",
            "memory_window",
            "prompt_style",
            "move_ratio",
            "initial_global_utility",
            "final_global_utility",
            "utility_gain",
            "final_mean_utility",
            "backend",
            "steps",
        ]}
        summaries.append(compact)
        print(
            f"  move_ratio={compact['move_ratio']:.3f} "
            f"U {compact['initial_global_utility']:.3f}->{compact['final_global_utility']:.3f}"
        )

    (data_dir / "comparison_summary.json").write_text(
        json.dumps({"experiments": summaries}, indent=2), encoding="utf-8"
    )
    plot_metric_bars(
        summaries,
        "move_ratio",
        "Move ratio",
        "Extension comparison: move ratio",
        fig_dir / "compare_move_ratio.png",
    )
    plot_metric_bars(
        summaries,
        "utility_gain",
        "Global utility gain",
        "Extension comparison: global utility gain",
        fig_dir / "compare_utility_gain.png",
    )

    print("\n=== Summary ===")
    print("name | mem | style | move_ratio | utility_gain")
    for s in summaries:
        print(
            f"{s['name']} | {s['memory_window']} | {s['prompt_style']} | "
            f"{s['move_ratio']:.3f} | {s['utility_gain']:.3f}"
        )
    print(f"\nData: {data_dir}")
    print(f"Figures: {fig_dir}")


if __name__ == "__main__":
    main()
