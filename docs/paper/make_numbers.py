"""Write numbers.tex: every table row, plot and quoted value of the papers.

All of them come from pilots.json. The papers are main.tex and the workshop
version in agentic-finance-2027/.

python make_numbers.py          rewrite numbers.tex
python make_numbers.py --check  exit 1 if numbers.tex is stale
"""

import json
import math
import re
import sys
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
D = json.loads((HERE / "pilots.json").read_text())
PANEL = {"us-sectors": "US sectors", "us-multi-asset": "US multi-asset"}
ARMS = [
    ("ppo", "PPO"),
    ("pooled", "Independent windows"),
    ("rloo", "RLOO"),
    ("grpo", "GRPO"),
    ("gspo", "GSPO"),
    ("rtg", "Same-path returns-to-go"),
    ("path", "Computed gradient"),
    ("path_mean", "Computed gradient, mean action"),
]
NAMES = dict(ARMS)
values: dict[str, str] = {}


def mean(v: Sequence[float]) -> float:
    return sum(v) / len(v)


def num(x: float, digits: int = 0, plus: bool = False) -> str:
    """Typeset a number: thousands separators, a true minus sign, optional plus."""
    text = f"{abs(x):,.{digits}f}".replace(",", "{,}")
    zero = float(f"{abs(x):.{digits}f}") == 0
    return ("$-$" if x < 0 and not zero else "$+$" if plus and not zero else "") + text


def sig(x: float) -> str:
    """Three significant digits, for multiples that span five orders of magnitude."""
    step = 10 ** max(0, len(str(int(abs(x)))) - 3)
    return num(round(x / step) * step)


def bound(errors: Iterable[float]) -> str:
    """The largest relative error in percent, rounded up, so that it is a bound."""
    return num(math.ceil(1000 * max(errors)) / 10, 1)


def measured(x: dict[str, float]) -> str:
    return f"{sig(x['measured'])} ({sig(x['se'])})"


def cell(
    network: str, signal: float, arm: str, sessions: int = 4025, samples: int = 1
) -> dict[str, Any]:
    matches: list[dict[str, Any]] = [
        c
        for c in D["learning"]
        if (c["network"], c["signal"], c["arm"], c["sessions"], c["samples"])
        == (network, signal, arm, sessions, samples)
    ]
    (found,) = matches
    return found


def rank(v: list[float]) -> list[float]:
    order = sorted(range(len(v)), key=lambda i: v[i])
    out = [0.0] * len(v)
    for i in range(len(v)):
        ties = [k for k, j in enumerate(order) if v[j] == v[i]]
        out[i] = mean(ties)
    return out


def correlation(a: list[float], b: list[float]) -> float:
    a, b = [x - mean(a) for x in a], [y - mean(b) for y in b]
    scale = math.sqrt(sum(x * x for x in a) * sum(y * y for y in b))
    return sum(x * y for x, y in zip(a, b)) / scale


def plot(style: str, points: Iterable[tuple[float, float]]) -> str:
    return (
        f"\\addplot[{style}] coordinates {{"
        + " ".join(f"({x:g},{y:g})" for x, y in points)
        + "};"
    )


# --- The closed forms against simulation (Figure 1 and Section 4) ---------------------
rows = [dict(r, panel=t) for t, group in D["closed_form"].items() for r in group]
error: dict[str, list[float]] = {"short": [], "long": []}
for r in rows:
    error["short" if r["sessions"] <= 21 else "long"] += [
        abs(r[k]["formula"] / r[k]["measured"] - 1)
        for k in ("shared", "rtg", "independent")
    ]
values["closed-error-short"], values["closed-error-long"] = (
    bound(error[k]) for k in ("short", "long")
)
sectors = [r for r in rows if r["panel"] == "us-sectors"]
by_concentration = [r for r in sectors if r["sessions"] == 21]
by_length = sorted(
    (r for r in sectors if r["concentration"] == 30), key=lambda r: r["sessions"]
)
for name, group, key in (
    ("concentration", by_concentration, "concentration"),
    ("length", by_length, "sessions"),
):
    out = []
    for k in ("independent", "shared", "rtg"):
        out += [
            plot(f"{k}, no marks", [(r[key], r[k]["formula"]) for r in group]),
            plot(f"{k}, only marks", [(r[key], r[k]["measured"]) for r in group]),
        ]
    out.append(plot("computed, mark=x", [(r[key], r["computed"]) for r in group]))
    values[f"plot-{name}"] = "\n".join(out)
low, high = by_concentration[0], by_concentration[-1]
values["independent-low"], values["independent-high"] = sig(
    low["independent"]["measured"]
), sig(high["independent"]["measured"])
values["shared-low"], values["shared-high"] = sig(low["shared"]["measured"]), sig(
    high["shared"]["measured"]
)
values["figure-se"] = " to ".join(
    num(
        100
        * f(
            r[k]["se"] / r[k]["measured"]
            for r in sectors
            for k in ("shared", "rtg", "independent")
        ),
        1,
    )
    for f in (min, max)
)
values["computed-low"], values["computed-high"] = (
    num(f(r["computed"] for r in rows), 2) for f in (min, max)
)
G, B = 8, 16


def leading(r: dict[str, Any]) -> float:
    """A = c (K-1) H / rho, the main term of the noise on a shared path."""
    return float(r["c"] * (r["assets"] - 1) * r["sessions"] / r["variance_ratio"])


values["small-terms"] = num(
    math.ceil(10 * max(max(r["eta"], r["zeta"]) for r in rows)) / 10, 1
)
values["smallest-A"] = num(math.floor(min(leading(r) for r in rows) / 10) * 10)
r = by_concentration[1]  # concentration 30, the policy of panel (b)
bracket = G / (G - 1) + (G - 2 + G / (G - 1)) / leading(r)
values["sharing-threshold"], values["sharing-threshold-large"] = num(
    (B - 1) / B * bracket - 1, 2
), num(bracket - 1, 2)
values["sharing-actual"] = num((r["concentration"] + 1) * r["s2_over_v2"])
values["passes-shared"] = num(round(G / (G - 1) * leading(r), -1))
values["passes-rtg"] = num(
    round(
        G
        / (G - 1)
        * (r["c"] * (r["assets"] - 1) * (r["sessions"] + 1) / 2 + 1)
        / r["variance_ratio"],
        -1,
    )
)

values["account-error"] = str(math.ceil(math.log10(max(D["account_error"].values()))))

# --- GRPO's divisor -------------------------------------------------------------------
div = D["divisor"]
values["divisor-corr"] = num(
    math.floor(100 * min(d["corr"] for d in div.values())) / 100, 2
)
values["divisor-slopes"] = " and ".join(
    num(div[t]["slope"], 3) for t in ("us-sectors", "us-multi-asset")
)
values["divisor-weight"] = num(mean([d["p90_over_p10"] for d in div.values()]), 0)
s = div["us-sectors"]
values["plot-divisor"] = "\n".join(
    [
        plot(
            "scatter, only marks",
            [(100 * v, 100 * y) for v, y in zip(s["vol"], s["sd"])],
        ),
        plot(
            "theory, no marks",
            [
                (100 * v, 100 * v * (s["H"] / (s["a0"] + 1)) ** 0.5)
                for v in (min(s["vol"]), max(s["vol"]))
            ],
        ),
    ]
)

# --- Eight network policies (Table 1) -------------------------------------------------
nets = D["networks"]
for k in ("independent", "shared"):
    values[f"network-error-{k}"] = bound(
        abs(n[k]["formula"] / n[k]["measured"] - 1) for n in nets
    )
values["rows-networks"] = "\n".join(
    f"{PANEL[n['panel']]} & {n['sessions']} & {n['stage']} & "
    f"{sig(n['independent']['formula'])} & {measured(n['independent'])} & "
    f"{sig(n['critic'])} & "
    f"{sig(n['shared']['formula'])} & {measured(n['shared'])} & "
    f"{sig(n['rtg'])} \\\\"
    for n in nets
)
values["action-share"] = " to ".join(
    num(100 * f(n["action_share"] for n in nets)) for f in (min, max)
)
values["range-critic"] = (
    f"{sig(min(n['critic'] for n in nets))} to {sig(max(n['critic'] for n in nets))}"
)
trained, untrained = (
    [n for n in nets if n["stage"] == st] for st in ("trained", "untrained")
)
for k in ("independent", "shared"):
    found = [n[k]["measured"] for n in trained]
    values[f"trained-{k}"] = f"{sig(min(found))} and {sig(max(found))}"
pairs = [
    (a, b)
    for a in untrained
    for b in trained
    if (a["panel"], a["sessions"]) == (b["panel"], b["sessions"])
]
assert all(b["shared"]["measured"] < a["shared"]["measured"] for a, b in pairs)
values["independent-rises"] = {2: "two", 3: "three", 4: "four"}[
    sum(b["independent"]["measured"] > a["independent"]["measured"] for a, b in pairs)
]
for name, group in (("untrained", untrained), ("trained", trained)):
    found = [n["between_over_within"] for n in group]
    values[f"between-{name}"] = f"{num(min(found))} to {num(max(found))}"
for k in ("cos", "projection"):
    found = [n[f"limit_{k}"] for n in nets]
    values[f"limit-{k}"] = f"{min(found):.2f} to {max(found):.2f}"

# --- Planted markets (Table 2, Appendix) ----------------------------------------------
COLUMNS = [
    ("flat", 0.1, "test"),
    ("shared", 0.1, "test"),
    ("flat", 0.0, "train"),
    ("flat", 0.0, "test"),
    ("shared", 0.0, "train"),
    ("shared", 0.0, "test"),
]


def seeds(v: list[float]) -> str:
    return " / ".join(num(x, 1, True) for x in v)


def learning_row(label: str, arm: str, samples: int) -> str:
    return (
        f"{label} & "
        + " & ".join(
            num(mean(cell(n, s, arm, samples=samples)[k]), 1, True)
            for n, s, k in COLUMNS
        )
        + r" \\"
    )


values["rows-learning"] = "\n".join(learning_row(name, arm, 1) for arm, name in ARMS)
values["rows-learning-ten"] = "\n".join(
    learning_row(NAMES[arm], arm, 10) for arm in ("ppo", "grpo", "rtg")
)
for signal, name in ((0.1, "strong"), (0.05, "medium"), (0.0, "none")):
    values[f"rows-seeds-{name}"] = "\n".join(
        f"{label} & "
        + " & ".join(
            seeds(cell(n, signal, arm)[k])
            for n in ("flat", "shared")
            for k in ("train", "test")
        )
        + r" \\"
        for arm, label in ARMS
    )
values["rows-history"] = "\n".join(
    f"{NAMES[a]} & "
    + " & ".join(
        num(mean(cell(n, 0.1, a, sessions=t)["test"]), 1, True)
        for n in ("flat", "shared")
        for t in (4025, 16000, 64000)
    )
    + r" \\"
    for a in ("ppo", "grpo", "rtg", "path", "path_mean")
)
values["rule-strong"], values["rule-medium"] = (
    num(mean(D["rule"][k]), 1) for k in ("0.1", "0.05")
)
gap = [
    a - b
    for a, b in zip(
        cell("shared", 0.1, "grpo")["test"], cell("shared", 0.1, "ppo")["test"]
    )
]
values["first-pass-gap"] = num(
    mean(D["first_pass"]["grpo"]) - mean(D["first_pass"]["ppo"]), 1
)
values["grpo-minus-ppo"], values["grpo-behind"] = (
    num(mean(gap), 1),
    {0: "none", 1: "one", 2: "two", 3: "three"}[sum(x < 0 for x in gap)],
)
for arm in ("ppo", "grpo", "rtg", "path"):
    values[f"shared-{arm}"] = num(mean(cell("shared", 0.1, arm)["test"]), 1, True)
none = cell("flat", 0.0, "path")
values["noise-train"], values["noise-test"] = num(mean(none["train"])), num(
    -mean(none["test"]), 1
)
rl = [cell("flat", 0.0, a) for a, _ in ARMS if not a.startswith("path")]
values["noise-rl-train"] = num(
    math.ceil(10 * max(mean(c["train"]) for c in rl)) / 10, 1
)
found = [-mean(c["test"]) for c in rl]
values["noise-rl-test"] = f"{min(found):.1f} to {max(found):.1f}"
ten = {a: cell("flat", 0.0, a, samples=10) for a in ("ppo", "grpo", "rtg")}
values["ten-train"] = (
    ", ".join(num(mean(ten[a]["train"])) for a in ("ppo", "grpo"))
    + " and "
    + num(mean(ten["rtg"]["train"]))
)
shipped = [x["test"] for x in D["shipped_ppo"]]
values["shipped-low"], values["shipped-high"], values["shipped-runs"] = (
    num(-min(shipped), 1),
    num(max(shipped), 1),
    {6: "six"}[len(shipped)],
)
start = {(n["network"], n["signal"], n["stage"]): n for n in D["planted_noise"]}
values["ppo-noise-start"], values["ppo-noise-late"] = (
    sig(start["shared", 0.0, st]["ppo"]) for st in ("start", "rtg")
)
values["concentration-start"], values["concentration-late"] = (
    num(start["shared", 0.0, st]["concentration"]) for st in ("start", "rtg")
)

# --- Training gain against passes over noise (Figure 2, exploratory) ------------------
MULTIPLE = {"grpo": "rloo", "gspo": "rloo"}
corr = {}
for signal, name in ((0.0, "none"), (0.1, "strong")):
    out = []
    for network in ("flat", "shared"):
        points = []
        for c in D["learning"]:
            if (c["network"], c["signal"], c["sessions"]) == (
                network,
                signal,
                4025,
            ) and not c["arm"].startswith("path"):
                noise = start[network, signal, "start"][
                    MULTIPLE.get(c["arm"], c["arm"])
                ]
                points.append(
                    (c["steps"] / c["sessions"] / noise, mean(c["train"]), c["samples"])
                )
        points.sort()
        corr[network, signal] = correlation(
            rank([p[0] for p in points]), rank([p[1] for p in points])
        )
        out += [
            plot(
                f"{network}, only marks, mark size={'2.6pt' if big else '1.7pt'}",
                [(round(x, 4), y) for x, y, m in points if (m == 10) == big],
            )
            for big in (False, True)
        ]
        out.append(
            plot(
                f"{network}, no marks, densely dashed",
                [
                    (0.008, mean(cell(network, signal, "path")["train"])),
                    (8, mean(cell(network, signal, "path")["train"])),
                ],
            )
        )
    values[f"plot-passes-{name}"] = "\n".join(out)
values["rank-flat"] = " and ".join(f"{corr['flat', s]:.2f}" for s in (0.0, 0.1))
values["rank-shared"] = " and ".join(f"{corr['shared', s]:.2f}" for s in (0.0, 0.1))
one, many = cell("flat", 0.0, "ppo"), cell("flat", 0.0, "ppo", samples=10)
values["earlier-passes"] = num(
    D["earlier_study"]["steps"] / D["earlier_study"]["sessions"]
)
values["passes-one"], values["passes-ten"] = num(one["steps"] / one["sessions"]), num(
    many["steps"] / many["sessions"]
)

# --- The workshop version -------------------------------------------------------------
SETTINGS = [(n, s) for s in (0.1, 0.0) for n in ("flat", "shared")]
ORDER = ["pooled", "ppo", "rloo", "grpo", "gspo", "rtg", "path"]


def noise_range(arm: str) -> str:
    """Relative noise at the starting policies, over the four settings."""
    if arm in MULTIPLE:
        return "--"  # not measured: the divisor changes the expected update
    if arm == "path":
        return "1"
    found = [start[n, s, "start"][arm] for n, s in SETTINGS]
    return f"{sig(min(found))}--{sig(max(found))}"


values["rows-short"] = "\n".join(
    f"{NAMES[arm].replace('Same-path r', 'R')} & {noise_range(arm)} & "
    + " & ".join(
        num(mean(cell(n, s, arm)[k]), 1, True)
        for n, s in SETTINGS
        for k in ("train", "test")
    )
    + r" \\"
    for arm in ORDER
)
gains = [{a: mean(cell(n, s, a)["train"]) for a in ORDER} for n, s in SETTINGS]
# The text says that the computed gradient gained most in every setting, and that
# the arms ranked alike in training and on new data for the shared scorer.
assert all(max(g, key=lambda a: g[a]) == "path" for g in gains)
assert rank([mean(cell("shared", 0.1, a)["train"]) for a in ORDER]) == rank(
    [mean(cell("shared", 0.1, a)["test"]) for a in ORDER]
)
COUNT = {2: "two", 3: "three", 4: "four"}
sampled = [{a: v for a, v in g.items() if a != "path"} for g in gains]
values["short-rtg-best"] = COUNT[
    sum(max(g, key=lambda a: g[a]) == "rtg" for g in sampled)
]
values["short-independent-worst"] = COUNT[
    sum(min(g, key=lambda a: g[a]) == "pooled" for g in sampled)
]
for k in ("independent", "shared"):
    values[f"trained-{k}-range"] = values[f"trained-{k}"].replace(" and ", " to ")
ratios = [
    r["independent"]["measured"] / r["shared"]["measured"]
    for r in by_concentration + by_length
]
values["sharing-factor"] = f"{sig(round(min(ratios)))} to {sig(max(ratios))}"
values["divisor-group"] = str(div["us-sectors"]["group"])

text = "% Generated by make_numbers.py from pilots.json. Do not edit.\n" + "".join(
    f"\\expandafter\\def\\csname pn@{k}\\endcsname{{{v}}}\n" for k, v in values.items()
)
PAPERS = [HERE / "main.tex", HERE / "agentic-finance-2027" / "main.tex"]
used = {
    name
    for paper in PAPERS
    for name in re.findall(r"\\(?:val|rows)\{([^}]+)\}", paper.read_text())
}
if used - set(values):
    sys.exit(f"undefined values in the papers: {sorted(used - set(values))}")
target = HERE / "numbers.tex"
if "--check" in sys.argv:
    sys.exit(
        0
        if target.exists() and target.read_text() == text
        else "numbers.tex is stale: run python make_numbers.py"
    )
target.write_text(text)
print(f"{len(values)} values written; unused: {sorted(set(values) - used)}")
