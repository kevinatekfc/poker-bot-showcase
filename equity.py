"""Monte Carlo Hold'em equity against a range, with a 95% confidence interval.

A teaching version written for this repo, not the competition bot's code.
"""
import argparse
import random
from collections import Counter
from itertools import combinations
from math import sqrt

RANKS = "23456789TJQKA"
SUITS = "cdhs"
DECK = [r + s for r in RANKS for s in SUITS]


def parse_cards(text: str) -> list[str]:
    cards = [text[i:i + 2] for i in range(0, len(text), 2)]
    if any(c not in DECK for c in cards) or len(set(cards)) != len(cards):
        raise ValueError(f"bad cards: {text!r}")
    return cards


def straight_high(ranks: set[int]) -> int:
    """High card of the best straight, or -1. The ace also plays low."""
    ranks = ranks | ({-1} if 12 in ranks else set())
    return next((h for h in range(12, 2, -1) if all(h - i in ranks for i in range(5))), -1)


def score(cards: list[str]) -> tuple:
    """Best five-card hand from up to seven cards. Bigger tuples win."""
    ranks = [RANKS.index(c[0]) for c in cards]
    suit, n_suited = Counter(c[1] for c in cards).most_common(1)[0]
    flush = sorted((RANKS.index(c[0]) for c in cards if c[1] == suit), reverse=True)
    if n_suited >= 5 and (high := straight_high(set(flush))) >= 0:
        return (8, high)
    groups = sorted(((n, r) for r, n in Counter(ranks).items()), reverse=True)
    (n1, r1), (n2, r2) = groups[0], groups[1]
    kickers = sorted(set(ranks), reverse=True)
    if n1 == 4:
        return (7, r1, next(r for r in kickers if r != r1))
    if n1 == 3 and n2 >= 2:
        return (6, r1, r2)
    if n_suited >= 5:
        return (5, *flush[:5])
    if (high := straight_high(set(ranks))) >= 0:
        return (4, high)
    if n1 == 3:
        return (3, r1, *[r for r in kickers if r != r1][:2])
    if n1 == 2 and n2 == 2:
        return (2, r1, r2, next(r for r in kickers if r not in (r1, r2)))
    if n1 == 2:
        return (1, r1, *[r for r in kickers if r != r1][:3])
    return (0, *kickers[:5])


def expand(hand: str) -> list[tuple[str, str]]:
    """'QQ' has 6 combos, 'AKs' 4, 'AKo' 12 and 'AK' 16."""
    if len(hand) not in (2, 3) or any(r not in RANKS for r in hand[:2]) or hand[2:] not in ("", "s", "o"):
        raise ValueError(f"bad hand: {hand!r}")
    a, b, kind = hand[0], hand[1], hand[2:]
    if a == b:
        if kind:
            raise ValueError(f"pairs can't be suited or offsuit: {hand!r}")
        return list(combinations([a + s for s in SUITS], 2))
    return [(a + x, b + y) for x in SUITS for y in SUITS
            if not kind or (x == y) == (kind == "s")]


def equity(hero: list[str], villain_range: list[str], board: list[str] | None = None,
           trials: int = 20_000, seed: int | None = None) -> tuple[float, float]:
    """Return (equity, 95% margin). Ties count as half."""
    board = board or []
    known = set(hero) | set(board)
    if len(hero) != 2 or len(board) not in (0, 3, 4, 5) or len(known) != 2 + len(board):
        raise ValueError("need 2 hero cards and 0, 3, 4 or 5 board cards, with no repeats")
    if trials < 2:
        raise ValueError("need at least 2 trials")
    combos = {frozenset(c) for h in villain_range for c in expand(h)}
    combos = sorted(tuple(sorted(c)) for c in combos if not known & c)
    if not combos:
        raise ValueError("no possible hands left in that range")
    rng = random.Random(seed)
    total = squares = 0.0
    for _ in range(trials):
        villain = rng.choice(combos)
        rest = [c for c in DECK if c not in known and c not in villain]
        full = board + rng.sample(rest, 5 - len(board))
        mine, theirs = score(hero + full), score(list(villain) + full)
        result = 1.0 if mine > theirs else 0.5 if mine == theirs else 0.0
        total += result
        squares += result * result
    mean = total / trials
    return mean, 1.96 * sqrt(max(0.0, squares / trials - mean * mean) / trials)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Hold'em equity against a range")
    p.add_argument("hero", help="for example AsKs")
    p.add_argument("range", help="for example QQ,JJ,AKo")
    p.add_argument("--board", default="", help="for example Qh7h2c")
    p.add_argument("--trials", type=int, default=20_000)
    a = p.parse_args()
    try:
        eq, margin = equity(parse_cards(a.hero), a.range.split(","), parse_cards(a.board), a.trials)
    except ValueError as err:
        p.error(str(err))
    print(f"{a.hero} vs {a.range}: {eq:.1%} +/- {margin:.1%}")
