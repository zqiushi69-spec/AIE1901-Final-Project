#!/usr/bin/env python3
"""Run the Lab5 baseline loop locally (no Google Colab mount required)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from schelling import agent_selector, initialization, stop_criterion, target_selector, utils
from llm_decision import LocalPolicyLLM, call_llm_for_move_decision


def main():
    Q, H, rho0 = 16, 10, 0.5
    max_steps = 20
    memory_window = 3
    seed = 7
    np.random.seed(seed)

    occupied = initialization.init_random(Q, H, rho0)
    initial = occupied.copy()
    agent_memory = []
    decision_log = []
    engine = LocalPolicyLLM(seed=seed)

    print(f"Initial agents={np.sum(occupied)} mean density={np.mean(occupied/H):.2f}")
    step = 0
    while True:
        if stop_criterion.stop_after_fixed_steps(step, max_steps):
            print(f"Stopped at step {step}")
            break
        from_block = agent_selector.select_agent_random(occupied)
        to_block = target_selector.select_target_random_cell(occupied, H)
        result = call_llm_for_move_decision(
            from_block,
            to_block,
            occupied,
            H,
            utils.triangle_utility,
            agent_memory,
            memory_window,
            backend="local",
            prompt_style="baseline",
            local_engine=engine,
        )
        if result.decision:
            occupied[from_block] -= 1
            occupied[to_block] += 1
            tag = "MOVED"
        else:
            tag = "STAYED"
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
        }
        agent_memory.append(rec)
        decision_log.append(rec)
        print(f"step {step:3d} | {from_block}->{to_block} {tag} | {result.reasoning}")
        step += 1

    out = ROOT / "data" / "lab5_baseline.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps({"decision_log": decision_log, "final_occupied": occupied.tolist(), "initial_occupied": initial.tolist()}, indent=2))

    rows = cols = 4
    fig, ax = plt.subplots(1, 2, figsize=(8, 3.8))
    for axi, data, title in [
        (ax[0], initial / H, "Initial density"),
        (ax[1], occupied / H, "Final density"),
    ]:
        im = axi.imshow(data.reshape(rows, cols), cmap="Reds", vmin=0, vmax=1)
        axi.set_title(title)
        axi.set_xticks([])
        axi.set_yticks([])
        fig.colorbar(im, ax=axi, shrink=0.8)
    fig.tight_layout()
    fig_path = ROOT / "figures" / "lab5_baseline_density.png"
    fig.savefig(fig_path, dpi=150)
    plt.close(fig)
    print(f"Wrote {out}")
    print(f"Wrote {fig_path}")


if __name__ == "__main__":
    main()
