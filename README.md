# Poker Bot

A No-Limit Hold'em bot for a bot-vs-bot competition. It's a team project. I wrote and maintain **KevinBot**, my own version of the bot, along with a lot of the testing and solver tooling around it.

> 🔒 **Most of this project is private.** The competition is against other people's bots, so the real bot, its strategy and its results are not on public GitHub. This repo is a short overview plus a small equity calculator written just for sharing.

## How it decides

```mermaid
flowchart LR
    A[Table state] --> B[Opponent ranges]
    H[Opponent stats] --> B
    B --> C[Monte Carlo equity]
    C --> D[Pot odds and sizing]
    S[Solver charts] --> D
    D --> E[Action]
```

- **Ranges, not single hands.** The bot estimates which hands an opponent could have, then narrows that down with every action they take.
- **Equity by simulation.** It deals out random boards against that range to estimate how often it wins.
- **Opponent stats with sample sizes.** A read from 5 hands shouldn't count as much as one from 500.
- **Solver charts.** Some spots are solved ahead of time, and the bot looks up the results.

## How I test it

Poker is really noisy, so a bot can win for thousands of hands and still be worse.

- **Duplicate matches:** the same deck is replayed with seats swapped, so both bots get the same cards.
- **Confidence intervals:** every match reports its win rate with a 95% range.
- **Rules frozen first:** test plans are written and hashed before the match, so I can't move the goalposts after.
- **Lots of tests:** the private repo has over 1,800 test functions.

## Run the demo

Python 3.10+, nothing to install.

```bash
python equity.py AsKs QQ,JJ,AKo
python equity.py AhKh QQ,JJ --board Qh7h2c
python -m unittest discover -s tests
```

It prints your equity against a range with a 95% interval.

## What's private

| Public here | Private |
|---|---|
| High-level design | The competition bot |
| Demo equity calculator | Strategy and solver charts |
| Tests for the demo | Opponent models |
| | Match results |

Happy to talk through the design in an interview.
