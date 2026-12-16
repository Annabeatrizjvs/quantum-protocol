"""Reproduce the Bell–CHSH case study with python -m qprotocol.study."""
import argparse
import csv
import json
from pathlib import Path
import platform

import matplotlib
from matplotlib.figure import Figure
import numpy as np

from .chsh import MODELS, analytic, local_strategies, radius, simulate

SEED = 20261216
REPEATS = 2000
SIZES = (64, 256, 4096)
VISIBILITIES = (0.60, 1 / np.sqrt(2), 0.80, 1.0)
BETA = 45.0


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        out = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def summarize(run, model, visibility, repeats):
    estimates = run.estimates
    truth = run.s
    r = radius(run.shots)
    # Use a tolerance at |S|=2 to avoid classifying roundoff as a crossing.
    return {
        "source": model,
        "visibility": round(float(visibility), 12),
        "beta_deg": BETA,
        "shots_per_setting": run.shots,
        "repeats": repeats,
        "S_exact": round(truth, 9),
        "S_mean": round(float(estimates.mean()), 9),
        "sd_measured": round(float(estimates.std(ddof=1)), 9),
        "sd_theory": round(float(np.sqrt(np.sum(1 - run.expected**2)/run.shots)), 9),
        "ci_half_width": round(r, 9),
        "naive_crossings": int(np.sum(np.abs(estimates) > 2 + 1e-12)),
        "ci_beyond_bound": int(np.sum(np.abs(estimates) - r > 2 + 1e-12)),
        "ci_covers_truth": int(np.sum(np.abs(estimates - truth) <= r + 1e-12)),
    }


def run_study(repeats=REPEATS, seed=SEED):
    if repeats < 2 or seed < 0:
        raise ValueError("Use repeats >= 2 and a nonnegative seed.")
    rng = np.random.default_rng(seed)
    summary, examples = [], []
    for model in MODELS:
        for visibility in VISIBILITIES:
            for n in SIZES:
                run = simulate(model, visibility, BETA, n, repeats, rng)
                if not np.isclose(run.s, analytic(model, visibility, BETA), atol=1e-12, rtol=0):
                    raise AssertionError("Independent CHSH predictions disagree.")
                summary.append(summarize(run, model, visibility, repeats))
                # Keep the first trial in full so the estimator can be audited.
                for j, row in enumerate(run.counts[0]):
                    examples.append({
                        "source": model, "visibility": round(float(visibility), 12),
                        "beta_deg": BETA, "shots_per_setting": n,
                        "A": j//2, "B": j%2,
                        "pp": row[0], "pm": row[1], "mp": row[2], "mm": row[3],
                        "E_hat": run.measured[0,j], "S_hat": run.estimates[0],
                    })
    return summary, examples


def make_plot(path, rows, repeats):
    """The curve uses the exact model. The right panel uses simulated trials."""
    bg, ink, muted, grid = "#091222", "#ecf5ff", "#b9cce2", "#284058"
    teal, rose, yellow = "#52ead9", "#ff8ab8", "#ffd27c"
    fig = Figure(figsize=(12, 6.4), facecolor=bg)
    fig.text(.065,.921, "When does a Bell signal clear the local bound?",
             fontsize=22, color=ink, weight="bold")
    fig.text(.066,.862, f"Simulated measurements   /   β = 45°   /   {repeats:,} independent trials per condition",
             fontsize=12, color=muted)
    left = fig.add_axes([.078,.242,.39,.489], facecolor=bg)
    right = fig.add_axes([.565,.242,.39,.489], facecolor=bg)
    for ax in [left, right]:
        ax.tick_params(labelsize=10, colors=muted, length=0, pad=7)
        ax.grid(axis="y", color=grid, lw=.8)
        ax.set_axisbelow(True)
        for spine in ax.spines.values():
            spine.set_visible(False)
    left.set_title("Expected CHSH score",color=ink,weight="bold",loc="left",pad=17)
    v = np.linspace(0,1,201)
    left.plot(v, 2*np.sqrt(2)*v, color=teal, lw=2.8)
    left.plot(v, np.sqrt(2)*v, color=rose, lw=2.8)
    left.axhline(2, color=yellow, ls="--", lw=1.2)
    left.axvline(1/np.sqrt(2), color=muted, lw=1, ls=":")
    left.plot([1/np.sqrt(2)],[2],"o",color=yellow,ms=7)
    left.text(.025,2.09,"Local bound 2",color=yellow)
    left.text(.705,.15,"70.7%  ",color=muted,ha="right")
    left.text(.96,2.91,"Bell pair",ha="right",color=teal,weight="bold")
    left.text(.98,.615,"Classical mixture",ha="right",color=rose,weight="bold")
    left.set(xlim=(0,1.02),ylim=(0,3.17),yticks=[0,1,2,3])
    left.set_xticks(np.arange(6)/5,[f"{i}%" for i in range(0,101,20)])
    left.set_xlabel("Visibility",color=ink,labelpad=11)
    right.set_title("Bell pair at 80% visibility",color=ink,weight="bold",loc="left",pad=17)
    selected = [row for row in rows if row["source"]=="bell" and row["visibility"]==.8]
    x = np.arange(len(selected))
    for shift, key, color in [(-.201,"naive_crossings",rose),(.201,"ci_beyond_bound",teal)]:
        height = np.array([row[key]/repeats for row in selected])
        right.bar(x+shift, height, width=.34, color=color)
        for a,b in zip(x+shift,height):
            right.text(a,b+.03,"100%" if b==1 else f"{b:.1%}",color=ink,ha="center",weight="bold",size=9)
    right.set(ylim=(0,1.15),xlim=(-.55,2.55))
    right.set_xticks(x,[f"{r['shots_per_setting']:,}" for r in selected])
    right.set_yticks([0,.25,.5,.75,1],["0%","25%","50%","75%","100%"])
    right.set_xlabel("Shots per setting",color=ink,labelpad=11)
    fig.text(.063,.065,"Fraction of trials",color=ink,size=11,weight="bold")
    fig.text(.23,.065,"■  Absolute estimate above 2",color=rose,size=11)
    fig.text(.535,.065,"■  Entire 95% Hoeffding interval outside [−2, 2]",color=teal,size=11)
    fig.savefig(path, dpi=155)


def export(out, repeats=REPEATS, seed=SEED):
    out = Path(out)
    out.mkdir(parents=True,exist_ok=True)
    rows, examples = run_study(repeats, seed)
    write_csv(out / "summary.csv", rows)
    write_csv(out / "first_trials.csv", examples)
    strategies = [dict(zip(("A0","A1","B0","B1","S"),row)) for row in local_strategies()]
    write_csv(out / "local_strategies.csv",strategies)
    info = {
        "seed": seed, "rng": "NumPy default_rng / PCG64", "repeats": repeats,
        "conditions": len(rows), "shots_per_setting": list(SIZES),
        "total_pairs": sum(4*r["shots_per_setting"]*repeats for r in rows),
        "beta_deg": BETA, "visibility": [float(v) for v in VISIBILITIES],
        "sources": list(MODELS), "alpha": .05, "python":platform.python_version(),
        "numpy": np.__version__, "matplotlib":matplotlib.__version__,
        "simulated": True,
    }
    (out/"run.json").write_text(json.dumps(info, indent=2)+"\n", encoding="utf-8")
    make_plot(out / "chsh-study.png", rows, repeats)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed",type=int,default=SEED)
    parser.add_argument("--repeats",type=int,default=REPEATS)
    parser.add_argument("--out",type=Path,default=Path("runs/chsh"))
    args = parser.parse_args()
    if args.repeats < 2 or args.seed < 0:
        parser.error("Use --repeats >= 2 and --seed >= 0")
    rows = export(args.out, args.repeats, args.seed)
    print(f"{len(rows)} conditions • {args.repeats} trials each • seed {args.seed}")
    print("Bell • 80% visibility • entire 95% interval beyond the local bound")
    for row in rows:
        if row["source"]=="bell" and row["visibility"]==.8:
            print(f"{row['shots_per_setting']:>4} shots/setting  {row['ci_beyond_bound'] / args.repeats:6.1%}")
    print(f"Results: {args.out.resolve()}")


if __name__ == "__main__":
    main()
