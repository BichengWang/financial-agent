# Is the Algorithm the Bottleneck?

Draft paper by Bicheng Wang and Yue Wu. It asks how much of a portfolio agent's
result is due to its RL algorithm, with the gradient computed through the backtest
as the reference.

This folder holds the text. The study is in
[RL-pricing](https://github.com/BichengWang/RL-pricing): its
[plan](https://github.com/BichengWang/RL-pricing/blob/main/.plan/new-rl-algorithms.md),
its [draft registration](https://github.com/BichengWang/RL-pricing/blob/main/reports/r8-policy-gradient-reference/preregistration.md) and its
[tickets](https://github.com/BichengWang/RL-pricing/issues). The draft was started
there ([#183](https://github.com/BichengWang/RL-pricing/pull/183)) and moved here on
2026-12-24.

| Text | What it is |
| --- | --- |
| [`main.tex`](main.tex) | The full draft. Written: question, related work, theory with proofs, planning runs, design. Empty: the results. The study is on hold and nothing of it has run |
| [`agentic-finance-2027/main.tex`](agentic-finance-2027/main.tex) | The workshop version, 4 pages without names: "What a Shared Price Path Removes: The Noise of Policy Gradients in Portfolio Backtests". It has the noise formula, GRPO's divisor and the planning runs, and needs no new runs |

## Build

```sh
cd docs/paper
python make_numbers.py   # numbers.tex from pilots.json
tectonic main.tex
```

The workshop version needs ICLR's style files, which are not committed:

```sh
cd docs/paper/agentic-finance-2027
curl -sSLo /tmp/iclr.zip https://media.iclr.cc/Conferences/ICLR2027/iclr-2027-style-files.zip
unzip -j -o /tmp/iclr.zip 'iclr2027/iclr2027_conference.*st*' -d .
tectonic main.tex
```

To submit, build a wrapper `submission.tex` instead. It defines `\paperstatements`
with the statements that ICLR requires and then inputs `main.tex`. Git ignores it,
as it ignores the PDFs.

## Numbers

Every table row, plot and quoted value in both texts comes from `pilots.json`
through `make_numbers.py`; none is typed, except the figures quoted from other
papers, the settings of the runs and the design. `python make_numbers.py
--check` fails when `numbers.tex` is stale. `pilots.json` summarises the planning
runs and holds the SHA-256 of the scripts and outputs behind it. Those files are in
the draft registration.

## Venues

Read on the venues' own pages on 2026-12-24.

**ICLR comes first.** The 2027 main conference closed on 2026-09-25, so for now that
means a workshop. The short version is written for the first one below. Both are
double-blind and non-archival, and are held in San Francisco on April 29 or 30.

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

- Agree on the workshop.
- Read every line and rewrite it in your own words. The authors answer for every
  claim.
- Write the statements that ICLR asks for, in `submission.tex`.
- Submit through [OpenReview](https://openreview.net/group?id=ICLR.cc/2027/Workshop/Agentic_AI_in_Finance)
  by 2027-02-01, Anywhere on Earth. Both authors need a profile there first, and one
  of them agrees to review.
- Send only the PDF. `pilots.json` names our repository.
