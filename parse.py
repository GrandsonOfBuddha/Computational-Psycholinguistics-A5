#!/usr/bin/env python3
"""
Probabilistic Earley parser that reconstructs the highest-probability parse
of each given sentence under a PCFG.

Usage: ./parse.py foo.gr foo.sen
"""

from __future__ import annotations

import argparse
import logging
import math
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Counter as CounterType
from typing import Dict, Iterable, List, Optional, Sequence, Tuple, Union

log = logging.getLogger(Path(__file__).stem)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "grammar",
        type=Path,
        help="Path to .gr file containing a PCFG",
    )
    parser.add_argument(
        "sentences",
        type=Path,
        help="Path to .sen file containing tokenized input sentences",
    )
    parser.add_argument(
        "-s",
        "--start_symbol",
        type=str,
        default="ROOT",
        help="Start symbol of the grammar (default: ROOT)",
    )
    parser.add_argument(
        "--progress",
        action="store_true",
        default=False,
        help="Display sentence-by-sentence progress",
    )
    parser.set_defaults(logging_level=logging.INFO)
    verbosity = parser.add_mutually_exclusive_group()
    verbosity.add_argument(
        "-v",
        "--verbose",
        dest="logging_level",
        action="store_const",
        const=logging.DEBUG,
    )
    verbosity.add_argument(
        "-q",
        "--quiet",
        dest="logging_level",
        action="store_const",
        const=logging.WARNING,
    )
    parser.add_argument(
        "--chart",
        action="store_true",
        default=False,
        help="Print the Earley chart after parsing",
    )
    return parser.parse_args()


@dataclass(frozen=True)
class Rule:
    """A weighted CFG rule."""

    lhs: str
    rhs: Tuple[str, ...]
    weight: float

    def __repr__(self) -> str:
        return f"{self.lhs} -> {' '.join(self.rhs)}"


@dataclass(frozen=True)
class Item:
    """An Earley item: a dotted rule plus the origin column."""

    rule: Rule
    dot_position: int
    start_position: int

    def next_symbol(self) -> Optional[str]:
        if self.dot_position >= len(self.rule.rhs):
            return None
        return self.rule.rhs[self.dot_position]

    def is_complete(self) -> bool:
        return self.next_symbol() is None

    def with_dot_advanced(self) -> "Item":
        if self.is_complete():
            raise IndexError("Cannot advance a completed item")
        return Item(
            rule=self.rule,
            dot_position=self.dot_position + 1,
            start_position=self.start_position,
        )

    def __repr__(self) -> str:
        dot = "·"
        rhs = list(self.rule.rhs)
        rhs.insert(self.dot_position, dot)
        return f"({self.start_position}, {self.rule.lhs} -> {' '.join(rhs)})"


@dataclass(frozen=True)
class ScanChild:
    token: str


@dataclass(frozen=True)
class AttachChild:
    item: Item
    end_column: int


ChildLink = Union[ScanChild, AttachChild]


@dataclass(frozen=True)
class BackPointer:
    previous_item: Item
    previous_column: int
    child: ChildLink


class ChartColumn:
    """A chart column with deduplicated items and Viterbi backpointers."""

    def __init__(self) -> None:
        self._queue: List[Item] = []
        self._next_index = 0
        self._items_in_order: List[Item] = []
        self._seen: Dict[Item, float] = {}
        self._backpointers: Dict[Item, Optional[BackPointer]] = {}

    def __len__(self) -> int:
        return len(self._queue) - self._next_index

    def items(self) -> Sequence[Item]:
        return self._items_in_order

    def weight(self, item: Item) -> float:
        return self._seen[item]

    def backpointer(self, item: Item) -> Optional[BackPointer]:
        return self._backpointers.get(item)

    def push(
        self,
        item: Item,
        weight: float,
        backpointer: Optional[BackPointer],
    ) -> bool:
        best_weight = self._seen.get(item)
        if best_weight is None:
            self._seen[item] = weight
            self._backpointers[item] = backpointer
            self._items_in_order.append(item)
            self._queue.append(item)
            return True
        if weight + 1e-12 < best_weight:
            self._seen[item] = weight
            self._backpointers[item] = backpointer
            self._queue.append(item)
            return True
        return False

    def pop(self) -> Item:
        if len(self) == 0:
            raise IndexError("Cannot pop from an empty column")
        item = self._queue[self._next_index]
        self._next_index += 1
        return item


class Grammar:
    """A weighted context-free grammar loaded from one or more files."""

    def __init__(self, start_symbol: str, *files: Path) -> None:
        self.start_symbol = start_symbol
        self._expansions: Dict[str, List[Rule]] = {}
        for file in files:
            self.add_rules_from_file(file)
        if not self.expansions(start_symbol):
            raise ValueError(
                f"Start symbol {start_symbol!r} has no grammar rules in {', '.join(str(f) for f in files)}"
            )

    def add_rules_from_file(self, file: Path) -> None:
        with file.open("r", encoding="utf-8") as handle:
            for line_number, raw_line in enumerate(handle, start=1):
                line = raw_line.split("#", 1)[0].strip()
                if not line:
                    continue

                parts = line.split()
                if len(parts) < 3:
                    raise ValueError(
                        f"Malformed grammar line in {file}:{line_number}: {raw_line.rstrip()}"
                    )

                probability_text, lhs = parts[0], parts[1]
                rhs = tuple(parts[2:])

                try:
                    probability = float(probability_text)
                except ValueError as exc:
                    raise ValueError(
                        f"Invalid rule probability in {file}:{line_number}: {probability_text!r}"
                    ) from exc

                if probability < 0.0:
                    raise ValueError(
                        f"Negative rule probability in {file}:{line_number}: {probability_text!r}"
                    )

                weight = float("inf") if probability == 0.0 else -math.log2(probability)
                rule = Rule(lhs=lhs, rhs=rhs, weight=weight)
                self._expansions.setdefault(lhs, []).append(rule)

    def expansions(self, lhs: str) -> Sequence[Rule]:
        return self._expansions.get(lhs, [])

    def is_nonterminal(self, symbol: str) -> bool:
        return symbol in self._expansions


class EarleyChart:
    """Earley chart parser with Viterbi best-parse reconstruction."""

    def __init__(self, tokens: Sequence[str], grammar: Grammar) -> None:
        self.tokens = list(tokens)
        self.grammar = grammar
        self.profile: CounterType[str] = Counter()
        self.cols: List[ChartColumn] = [ChartColumn() for _ in range(len(self.tokens) + 1)]
        self._run()

    def accepted(self) -> bool:
        return self.best_complete_item() is not None

    def best_complete_item(self) -> Optional[Item]:
        best_item: Optional[Item] = None
        best_weight = float("inf")
        for item in self.cols[-1].items():
            if (
                item.rule.lhs == self.grammar.start_symbol
                and item.start_position == 0
                and item.is_complete()
            ):
                item_weight = self.cols[-1].weight(item)
                if item_weight < best_weight:
                    best_weight = item_weight
                    best_item = item
        return best_item

    def get_best_parse(self) -> Optional[Tuple[float, str]]:
        best_item = self.best_complete_item()
        if best_item is None:
            return None
        best_weight = self.cols[-1].weight(best_item)
        tree = self._build_tree(best_item, len(self.tokens))
        return best_weight, tree

    def _build_tree(self, item: Item, end_column: int) -> str:
        children: List[str] = []
        current_item = item
        current_column = end_column

        while current_item.dot_position > 0:
            step = self.cols[current_column].backpointer(current_item)
            if step is None:
                break

            child = step.child
            if isinstance(child, ScanChild):
                children.append(child.token)
            else:
                children.append(self._build_tree(child.item, child.end_column))

            current_item = step.previous_item
            current_column = step.previous_column

        children.reverse()
        if children:
            return f"({item.rule.lhs} {' '.join(children)})"
        return f"({item.rule.lhs})"

    def _run(self) -> None:
        self._predict(self.grammar.start_symbol, 0)

        for position, column in enumerate(self.cols):
            log.debug("")
            log.debug("=== Processing column %d ===", position)
            while column:
                item = column.pop()
                next_symbol = item.next_symbol()
                if next_symbol is None:
                    log.debug("  %s => ATTACH", item)
                    self._attach(item, position)
                elif self.grammar.is_nonterminal(next_symbol):
                    log.debug("  %s => PREDICT", item)
                    self._predict(next_symbol, position)
                else:
                    log.debug("  %s => SCAN", item)
                    self._scan(item, position)

    def _predict(self, nonterminal: str, position: int) -> None:
        for rule in self.grammar.expansions(nonterminal):
            new_item = Item(rule=rule, dot_position=0, start_position=position)
            inserted = self.cols[position].push(new_item, rule.weight, backpointer=None)
            if inserted:
                log.debug("    Predicted: %s [w=%.4f]", new_item, rule.weight)
                self.profile["PREDICT"] += 1

    def _scan(self, item: Item, position: int) -> None:
        if position >= len(self.tokens):
            return
        token = self.tokens[position]
        if item.next_symbol() != token:
            return

        new_item = item.with_dot_advanced()
        step = BackPointer(
            previous_item=item,
            previous_column=position,
            child=ScanChild(token),
        )
        weight = self.cols[position].weight(item)
        inserted = self.cols[position + 1].push(new_item, weight, backpointer=step)
        if inserted:
            log.debug("    Scanned: %s in col %d [w=%.4f]", new_item, position + 1, weight)
            self.profile["SCAN"] += 1

    def _attach(self, completed_item: Item, position: int) -> None:
        origin = completed_item.start_position
        completed_weight = self.cols[position].weight(completed_item)

        for customer in list(self.cols[origin].items()):
            if customer.next_symbol() != completed_item.rule.lhs:
                continue

            new_item = customer.with_dot_advanced()
            new_weight = self.cols[origin].weight(customer) + completed_weight
            step = BackPointer(
                previous_item=customer,
                previous_column=origin,
                child=AttachChild(item=completed_item, end_column=position),
            )
            inserted = self.cols[position].push(new_item, new_weight, backpointer=step)
            if inserted:
                log.debug("    Attached: %s in col %d [w=%.4f]", new_item, position, new_weight)
                self.profile["ATTACH"] += 1

    def print_chart(self) -> None:
        for index, column in enumerate(self.cols):
            if index == 0:
                print(f"\n--- Column {index} (before input) ---")
            else:
                print(f"\n--- Column {index} (after '{self.tokens[index - 1]}') ---")
            for item in column.items():
                print(f"  {item}  [w={column.weight(item):.4f}]")


def read_sentences(path: Path) -> List[str]:
    with path.open("r", encoding="utf-8") as handle:
        return [line.strip() for line in handle if line.strip()]


def main() -> None:
    args = parse_args()
    logging.basicConfig(level=args.logging_level)

    grammar = Grammar(args.start_symbol, args.grammar)
    sentences = read_sentences(args.sentences)

    total = len(sentences)
    for index, sentence in enumerate(sentences, start=1):
        if args.progress:
            print(f"[{index}/{total}] {sentence}", flush=True)

        log.debug("=" * 70)
        log.debug("Parsing: %s", sentence)

        chart = EarleyChart(sentence.split(), grammar)
        if args.chart:
            chart.print_chart()

        result = chart.get_best_parse()
        if result is None:
            print("NONE")
        else:
            weight, tree = result
            print(tree)
            print(weight)
            log.debug("Probability: %.8f", 2 ** (-weight))

        log.debug("Profile: %s", chart.profile)


if __name__ == "__main__":
    main()
