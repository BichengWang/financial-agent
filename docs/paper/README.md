# Is the Algorithm the Bottleneck?

Draft paper by Bicheng Wang and Yue Wu. It asks how much of a portfolio agent's
result is due to its RL algorithm, with the gradient computed through the backtest
as the reference.

This folder holds the text. The study is in
[RL-pricing](https://github.com/BichengWang/RL-pricing): its
[plan](https://github.com/BichengWang/RL-pricing/blob/main/.plan/new-rl-algorithms.md),
its [draft registration](https://github.com/BichengWang/RL-pricing/pull/184) and its
[tickets](https://github.com/BichengWang/RL-pricing/issues). The draft was started
there ([#183](https://github.com/BichengWang/RL-pricing/pull/183)) and moved here on
2026-12-24.

**Status, 2026-12-24.** Written: question, related work, theory with proofs,
planning runs, design. Empty: the results. The study is on hold and nothing of it
has run.

## Build

```sh
cd docs/paper
python make_numbers.py   # numbers.tex from pilots.json
tectonic main.tex
```

`main.pdf` is generated locally and is not committed.

## Numbers

Every table row, plot and quoted value comes from `pilots.json` through
`make_numbers.py`; none is typed into `main.tex`, except the figures quoted from
other papers, the settings of the runs and the design. `python make_numbers.py
--check` fails when `numbers.tex` is stale. `pilots.json` summarises the planning
runs and holds the SHA-256 of the scripts and outputs behind it. Those files are in
the draft registration.

## Venues

Read on the venues' own pages on 2026-12-24.

**ICLR comes first.** The 2027 main conference closed on 2026-09-25, so for now that
means a workshop. They need no new runs: the theory and the planning runs are enough
for a short paper. Both below are double-blind and non-archival, and are held in San
Francisco on April 29 or 30.

| Workshop | Deadline | Length | Fit |
| --- | --- | --- | --- |
| [Agentic AI in Finance](https://sites.google.com/view/iclr2027-agentic-finance/call-for-papers) | 2027-02-01, AoE | 8 pages, or 4 for a short paper | Asks for comparisons at matched compute budgets and takes preliminary work. One author reviews for it, and one presents in person |
| [Formulations for the Future](https://formulationsforthefuture.github.io/cfp.html), on learning theory | 2027-02-01, AoE | 4 pages, or 2 for a short paper | The noise formula on its own |

**Journals wait for the results.** Both allow an earlier workshop version. A journal
version would rule out a later main-conference paper at ICLR, which
[does not take published work](https://iclr.cc/Conferences/2027/AuthorGuidelines).

| Journal | Dates | Fit |
| --- | --- | --- |
| [Reinforcement Learning Journal](https://rlj.org/submit) | Rolling, reopens 2027-01-01. A paper accepted by 2027-05-01 can be [presented at RLC 2027](https://rl-conference.cc/2027/index.html); the target for a decision is eight weeks | Reviews whether claims match evidence; evaluation and replicability are in scope. Anonymous, 8 pages recommended and 12 at most |
| [TMLR](https://jmlr.org/tmlr/acceptance-criteria.html) | Rolling, reopens 2027-01-04 | The same criterion; novelty is not required |

## Left to the authors

- Choose the workshop, and cut the draft to its length in the ICLR 2027 template,
  without names.
- Read every line and rewrite it in your own words. The authors answer for every
  claim.
- Add the disclosures that ICLR asks for.
