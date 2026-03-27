# Earley Parser Assignment Report

Repository: local codebase only; no public GitHub URL was provided.

> Assumption used throughout: the assignment PDF was not available. I therefore treat the bundled `timeflies.gr` as the grammar referred to as “Figure 1”, and I derive all charts, parse trees, and probability calculations directly from the provided code and grammar files.

---

## Q1. Earley Chart for “time flies like an arrow”

### Grammar (from Figure 1)

The grammar below is taken from `timeflies.gr`.

| Rule               | Probability |
| ------------------ | ----------: |
| `ROOT -> S`      |         1.0 |
| `S -> NP VP`     |         1.0 |
| `NP -> N N`      |        0.25 |
| `NP -> D N`      |        0.40 |
| `NP -> N`        |        0.35 |
| `VP -> V NP`     |        0.60 |
| `VP -> V ADVP`   |        0.40 |
| `ADVP -> ADV NP` |         1.0 |
| `N -> time`      |        0.40 |
| `N -> flies`     |        0.20 |
| `N -> arrow`     |        0.40 |
| `D -> an`        |         1.0 |
| `ADV -> like`    |         1.0 |
| `V -> flies`     |        0.50 |
| `V -> like`      |        0.50 |

### Earley Chart (ignoring probabilities)

The chart below is the full chart produced by the Earley control flow in the implementation. Item numbering is global across the entire chart, and duplicate items are not re-listed.

#### Column 0 (before input)

| No. | Earley item           | Operation | Source             |
| --: | --------------------- | --------- | ------------------ |
|   1 | `(0, ROOT -> . S)`  | Seed      | `-`              |
|   2 | `(0, S -> . NP VP)` | Predict   | `Predict from 1` |
|   3 | `(0, NP -> . N N)`  | Predict   | `Predict from 2` |
|   4 | `(0, NP -> . D N)`  | Predict   | `Predict from 2` |
|   5 | `(0, NP -> . N)`    | Predict   | `Predict from 2` |
|   6 | `(0, N -> . time)`  | Predict   | `Predict from 3` |
|   7 | `(0, N -> . flies)` | Predict   | `Predict from 3` |
|   8 | `(0, N -> . arrow)` | Predict   | `Predict from 3` |
|   9 | `(0, D -> . an)`    | Predict   | `Predict from 4` |

#### Column 1 (after "time")

| No. | Earley item             | Operation | Source              |
| --: | ----------------------- | --------- | ------------------- |
|  10 | `(0, N -> time .)`    | Scan      | `Scan from 6`     |
|  11 | `(0, NP -> N . N)`    | Attach    | `Attach from 10`  |
|  12 | `(0, NP -> N .)`      | Attach    | `Attach from 10`  |
|  13 | `(1, N -> . time)`    | Predict   | `Predict from 11` |
|  14 | `(1, N -> . flies)`   | Predict   | `Predict from 11` |
|  15 | `(1, N -> . arrow)`   | Predict   | `Predict from 11` |
|  16 | `(0, S -> NP . VP)`   | Attach    | `Attach from 12`  |
|  18 | `(1, VP -> . V NP)`   | Predict   | `Predict from 16` |
|  19 | `(1, VP -> . V ADVP)` | Predict   | `Predict from 16` |
|  20 | `(1, V -> . flies)`   | Predict   | `Predict from 18` |
|  21 | `(1, V -> . like)`    | Predict   | `Predict from 18` |

#### Column 2 (after "flies")

| No. | Earley item               | Operation | Source              |
| --: | ------------------------- | --------- | ------------------- |
|  17 | `(1, N -> flies .)`     | Scan      | `Scan from 14`    |
|  22 | `(1, V -> flies .)`     | Scan      | `Scan from 20`    |
|  23 | `(0, NP -> N N .)`      | Attach    | `Attach from 17`  |
|  24 | `(1, VP -> V . NP)`     | Attach    | `Attach from 22`  |
|  25 | `(1, VP -> V . ADVP)`   | Attach    | `Attach from 22`  |
|  26 | `(0, S -> NP . VP)`     | Attach    | `Attach from 23`  |
|  27 | `(2, NP -> . N N)`      | Predict   | `Predict from 24` |
|  28 | `(2, NP -> . D N)`      | Predict   | `Predict from 24` |
|  29 | `(2, NP -> . N)`        | Predict   | `Predict from 24` |
|  30 | `(2, ADVP -> . ADV NP)` | Predict   | `Predict from 25` |
|  31 | `(2, VP -> . V NP)`     | Predict   | `Predict from 26` |
|  32 | `(2, VP -> . V ADVP)`   | Predict   | `Predict from 26` |
|  33 | `(2, N -> . time)`      | Predict   | `Predict from 27` |
|  34 | `(2, N -> . flies)`     | Predict   | `Predict from 27` |
|  35 | `(2, N -> . arrow)`     | Predict   | `Predict from 27` |
|  36 | `(2, D -> . an)`        | Predict   | `Predict from 28` |
|  37 | `(2, ADV -> . like)`    | Predict   | `Predict from 30` |
|  38 | `(2, V -> . flies)`     | Predict   | `Predict from 31` |
|  39 | `(2, V -> . like)`      | Predict   | `Predict from 31` |

#### Column 3 (after "like")

| No. | Earley item               | Operation | Source              |
| --: | ------------------------- | --------- | ------------------- |
|  40 | `(2, ADV -> like .)`    | Scan      | `Scan from 37`    |
|  41 | `(2, V -> like .)`      | Scan      | `Scan from 39`    |
|  42 | `(2, ADVP -> ADV . NP)` | Attach    | `Attach from 40`  |
|  43 | `(2, VP -> V . NP)`     | Attach    | `Attach from 41`  |
|  44 | `(2, VP -> V . ADVP)`   | Attach    | `Attach from 41`  |
|  45 | `(3, NP -> . N N)`      | Predict   | `Predict from 42` |
|  46 | `(3, NP -> . D N)`      | Predict   | `Predict from 42` |
|  47 | `(3, NP -> . N)`        | Predict   | `Predict from 42` |
|  48 | `(3, ADVP -> . ADV NP)` | Predict   | `Predict from 44` |
|  49 | `(3, N -> . time)`      | Predict   | `Predict from 45` |
|  50 | `(3, N -> . flies)`     | Predict   | `Predict from 45` |
|  51 | `(3, N -> . arrow)`     | Predict   | `Predict from 45` |
|  52 | `(3, D -> . an)`        | Predict   | `Predict from 46` |
|  53 | `(3, ADV -> . like)`    | Predict   | `Predict from 48` |

#### Column 4 (after "an")

| No. | Earley item           | Operation | Source              |
| --: | --------------------- | --------- | ------------------- |
|  54 | `(3, D -> an .)`    | Scan      | `Scan from 52`    |
|  55 | `(3, NP -> D . N)`  | Attach    | `Attach from 54`  |
|  56 | `(4, N -> . time)`  | Predict   | `Predict from 55` |
|  57 | `(4, N -> . flies)` | Predict   | `Predict from 55` |
|  58 | `(4, N -> . arrow)` | Predict   | `Predict from 55` |

#### Column 5 (after "arrow")

| No. | Earley item               | Operation | Source             |
| --: | ------------------------- | --------- | ------------------ |
|  59 | `(4, N -> arrow .)`     | Scan      | `Scan from 58`   |
|  60 | `(3, NP -> D N .)`      | Attach    | `Attach from 59` |
|  61 | `(2, ADVP -> ADV NP .)` | Attach    | `Attach from 60` |
|  62 | `(2, VP -> V NP .)`     | Attach    | `Attach from 60` |
|  63 | `(1, VP -> V ADVP .)`   | Attach    | `Attach from 61` |
|  64 | `(0, S -> NP VP .)`     | Attach    | `Attach from 62` |
|  65 | `(0, ROOT -> S .)`      | Attach    | `Attach from 64` |

- Total number of items: `65`
- Number of columns: `6` (`0` through `5`)
- Number of valid parses: `2`

The sentence has two valid parses under the grammar. The chart, however, stores unique Earley items rather than one item per derivation, so both derivations collapse onto the same complete sentence item `(0, S -> NP VP .)` and the same final root item `(0, ROOT -> S .)`.

---

## Q2. Probability of Each Parse Tree

### Parse Tree 1: `flies` as the main verb; `like an arrow` as an adverbial phrase

Full bracketed tree:

```text
(ROOT
  (S
    (NP (N time))
    (VP
      (V flies)
      (ADVP
        (ADV like)
        (NP (D an) (N arrow))))))
```

Meaning: the sentence means that time moves in the same way that an arrow moves.

### Probability calculation

| Rule used          | Probability |
| ------------------ | ----------: |
| `ROOT -> S`      |         1.0 |
| `S -> NP VP`     |         1.0 |
| `NP -> N`        |        0.35 |
| `N -> time`      |        0.40 |
| `VP -> V ADVP`   |        0.40 |
| `V -> flies`     |        0.50 |
| `ADVP -> ADV NP` |         1.0 |
| `ADV -> like`    |         1.0 |
| `NP -> D N`      |        0.40 |
| `D -> an`        |         1.0 |
| `N -> arrow`     |        0.40 |

\[
\text{Informal multiplication only: } 1.0 \times 1.0 \times 0.35 \times 0.40 \times 0.40 \times 0.50 \times 1.0 \times 1.0 \times 0.40 \times 1.0 \times 0.40
\]

`P(Tree 1) = 0.00448`

`-log2(P(Tree 1)) = 7.802285552379208`

---

### Parse Tree 2: `time flies` as a noun phrase; `like` as the main verb

Full bracketed tree:

```text
(ROOT
  (S
    (NP (N time) (N flies))
    (VP
      (V like)
      (NP (D an) (N arrow)))))
```

Meaning: the sentence means that time-flies, treated as a type of entity, like an arrow.

### Probability calculation

| Rule used      | Probability |
| -------------- | ----------: |
| `ROOT -> S`  |         1.0 |
| `S -> NP VP` |         1.0 |
| `NP -> N N`  |        0.25 |
| `N -> time`  |        0.40 |
| `N -> flies` |        0.20 |
| `VP -> V NP` |        0.60 |
| `V -> like`  |        0.50 |
| `NP -> D N`  |        0.40 |
| `D -> an`    |         1.0 |
| `N -> arrow` |        0.40 |

\[
\text{Informal multiplication only: } 1.0 \times 1.0 \times 0.25 \times 0.40 \times 0.20 \times 0.60 \times 0.50 \times 0.40 \times 1.0 \times 0.40
\]

`P(Tree 2) = 0.00096`

`-log2(P(Tree 2)) = 10.024677973715654`

### Summary Table

| Parse                                                    | Probability | -log2(prob) | Best? |
| -------------------------------------------------------- | ----------: | ----------: | ----- |
| Tree 1: main-verb `flies`, adverbial `like an arrow` |    0.004480 |    7.802286 | Yes   |
| Tree 2: compound NP `time flies`, verb `like`        |    0.000960 |   10.024678 | No    |

The most probable parse is **Tree 1**. The decisive reason is that Tree 1 avoids the low-probability lexical rule `N -> flies` with probability `0.20` and also uses `NP -> N` with probability `0.35`, whereas Tree 2 requires `NP -> N N` with probability `0.25` and the low-probability noun analysis of `flies`. Although Tree 2 benefits from `VP -> V NP` being more probable than `VP -> V ADVP`, that gain is not enough to overcome the noun-side penalty.

---

## Q3. Grammar for “the man shot the soldier with a gun”

### Designed Grammar

I interpret the supplied `soldier.gr` file as the designed grammar for this question.

| Rule             | Probability |
| ---------------- | ----------: |
| `ROOT -> S`    |         1.0 |
| `S -> NP VP`   |         1.0 |
| `NP -> Det N`  |        0.60 |
| `NP -> NP PP`  |        0.40 |
| `VP -> V NP`   |        0.80 |
| `VP -> VP PP`  |        0.20 |
| `PP -> P NP`   |         1.0 |
| `Det -> the`   |        0.50 |
| `Det -> a`     |        0.50 |
| `N -> man`     |        0.34 |
| `N -> soldier` |        0.33 |
| `N -> gun`     |        0.33 |
| `V -> shot`    |         1.0 |
| `P -> with`    |         1.0 |

### Explanation of Ambiguity

The prepositional phrase `with a gun` can attach in two different places:

- **NP attachment**: `the soldier with a gun` is a single noun phrase. The interpretation is that the soldier has the gun.
- **VP attachment**: `shot the soldier` is the verb phrase core, and `with a gun` modifies the event of shooting. The interpretation is that the shooting was done using a gun.

### Parse Trees

#### Parse 1: NP attachment

```text
(ROOT
  (S
    (NP (Det the) (N man))
    (VP
      (V shot)
      (NP
        (NP (Det the) (N soldier))
        (PP
          (P with)
          (NP (Det a) (N gun)))))))
```

Meaning: the man shot the soldier who had a gun.

#### Parse 2: VP attachment

```text
(ROOT
  (S
    (NP (Det the) (N man))
    (VP
      (VP
        (V shot)
        (NP (Det the) (N soldier)))
      (PP
        (P with)
        (NP (Det a) (N gun))))))
```

Meaning: the man used a gun to shoot the soldier.

### Probability Calculations

#### Parse 1: NP attachment

| Rule used                           | Probability |
| ----------------------------------- | ----------: |
| `ROOT -> S`                       |         1.0 |
| `S -> NP VP`                      |         1.0 |
| `NP -> Det N` for subject         |        0.60 |
| `Det -> the`                      |        0.50 |
| `N -> man`                        |        0.34 |
| `VP -> V NP`                      |        0.80 |
| `V -> shot`                       |         1.0 |
| `NP -> NP PP` for object          |        0.40 |
| `NP -> Det N` for `the soldier` |        0.60 |
| `Det -> the`                      |        0.50 |
| `N -> soldier`                    |        0.33 |
| `PP -> P NP`                      |         1.0 |
| `P -> with`                       |         1.0 |
| `NP -> Det N` for `a gun`       |        0.60 |
| `Det -> a`                        |        0.50 |
| `N -> gun`                        |        0.33 |

\[
\text{Informal multiplication only: } (0.60 \times 0.50 \times 0.34) \times (0.80 \times 1.0 \times (0.40 \times (0.60 \times 0.50 \times 0.33) \times (1.0 \times 1.0 \times (0.60 \times 0.50 \times 0.33))))
\]

`P(Parse 1) = 0.00031990464`

`-log2(P(Parse 1)) = 11.61007046163027`

#### Parse 2: VP attachment

| Rule used                           | Probability |
| ----------------------------------- | ----------: |
| `ROOT -> S`                       |         1.0 |
| `S -> NP VP`                      |         1.0 |
| `NP -> Det N` for subject         |        0.60 |
| `Det -> the`                      |        0.50 |
| `N -> man`                        |        0.34 |
| `VP -> VP PP`                     |        0.20 |
| inner `VP -> V NP`                |        0.80 |
| `V -> shot`                       |         1.0 |
| `NP -> Det N` for `the soldier` |        0.60 |
| `Det -> the`                      |        0.50 |
| `N -> soldier`                    |        0.33 |
| `PP -> P NP`                      |         1.0 |
| `P -> with`                       |         1.0 |
| `NP -> Det N` for `a gun`       |        0.60 |
| `Det -> a`                        |        0.50 |
| `N -> gun`                        |        0.33 |

\[
\text{Informal multiplication only: } (0.60 \times 0.50 \times 0.34) \times (0.20 \times (0.80 \times 1.0 \times (0.60 \times 0.50 \times 0.33)) \times (1.0 \times 1.0 \times (0.60 \times 0.50 \times 0.33)))
\]

`P(Parse 2) = 0.00015995232`

`-log2(P(Parse 2)) = 12.61007046163027`

### Parser Output

The parser chooses the **NP-attachment** parse as the best parse:

```text
(ROOT (S (NP (Det the) (N man)) (VP (V shot) (NP (NP (Det the) (N soldier)) (PP (P with) (NP (Det a) (N gun)))))))
11.610070461630272
```

It is chosen because the grammar assigns `NP -> NP PP` probability `0.40`, while `VP -> VP PP` has probability `0.20`. The two trees are otherwise parallel enough that this single rule choice makes the NP-attachment analysis exactly twice as probable as the VP-attachment analysis.

### Earley Chart

The chart below is the final chart for `the man shot the soldier with a gun`, listed column by column in insertion order. Weights are omitted here because this subsection is intended to show chart structure rather than Viterbi scoring.

#### Column 0 (before input)

| No. | Earley item            |
| --: | ---------------------- |
|   1 | `(0, ROOT -> . S)`   |
|   2 | `(0, S -> . NP VP)`  |
|   3 | `(0, NP -> . Det N)` |
|   4 | `(0, NP -> . NP PP)` |
|   5 | `(0, Det -> . the)`  |
|   6 | `(0, Det -> . a)`    |

#### Column 1 (after "the")

| No. | Earley item             |
| --: | ----------------------- |
|   7 | `(0, Det -> the .)`   |
|   8 | `(0, NP -> Det . N)`  |
|   9 | `(1, N -> . man)`     |
|  10 | `(1, N -> . soldier)` |
|  11 | `(1, N -> . gun)`     |

#### Column 2 (after "man")

| No. | Earley item            |
| --: | ---------------------- |
|  12 | `(1, N -> man .)`    |
|  13 | `(0, NP -> Det N .)` |
|  14 | `(0, S -> NP . VP)`  |
|  15 | `(0, NP -> NP . PP)` |
|  16 | `(2, VP -> . V NP)`  |
|  17 | `(2, VP -> . VP PP)` |
|  18 | `(2, PP -> . P NP)`  |
|  19 | `(2, V -> . shot)`   |
|  20 | `(2, P -> . with)`   |

#### Column 3 (after "shot")

| No. | Earley item            |
| --: | ---------------------- |
|  21 | `(2, V -> shot .)`   |
|  22 | `(2, VP -> V . NP)`  |
|  23 | `(3, NP -> . Det N)` |
|  24 | `(3, NP -> . NP PP)` |
|  25 | `(3, Det -> . the)`  |
|  26 | `(3, Det -> . a)`    |

#### Column 4 (after "the")

| No. | Earley item             |
| --: | ----------------------- |
|  27 | `(3, Det -> the .)`   |
|  28 | `(3, NP -> Det . N)`  |
|  29 | `(4, N -> . man)`     |
|  30 | `(4, N -> . soldier)` |
|  31 | `(4, N -> . gun)`     |

#### Column 5 (after "soldier")

| No. | Earley item             |
| --: | ----------------------- |
|  32 | `(4, N -> soldier .)` |
|  33 | `(3, NP -> Det N .)`  |
|  34 | `(2, VP -> V NP .)`   |
|  35 | `(3, NP -> NP . PP)`  |
|  36 | `(0, S -> NP VP .)`   |
|  37 | `(2, VP -> VP . PP)`  |
|  38 | `(5, PP -> . P NP)`   |
|  39 | `(0, ROOT -> S .)`    |
|  40 | `(5, P -> . with)`    |

#### Column 6 (after "with")

| No. | Earley item            |
| --: | ---------------------- |
|  41 | `(5, P -> with .)`   |
|  42 | `(5, PP -> P . NP)`  |
|  43 | `(6, NP -> . Det N)` |
|  44 | `(6, NP -> . NP PP)` |
|  45 | `(6, Det -> . the)`  |
|  46 | `(6, Det -> . a)`    |

#### Column 7 (after "a")

| No. | Earley item             |
| --: | ----------------------- |
|  47 | `(6, Det -> a .)`     |
|  48 | `(6, NP -> Det . N)`  |
|  49 | `(7, N -> . man)`     |
|  50 | `(7, N -> . soldier)` |
|  51 | `(7, N -> . gun)`     |

#### Column 8 (after "gun")

| No. | Earley item            |
| --: | ---------------------- |
|  52 | `(7, N -> gun .)`    |
|  53 | `(6, NP -> Det N .)` |
|  54 | `(5, PP -> P NP .)`  |
|  55 | `(6, NP -> NP . PP)` |
|  56 | `(3, NP -> NP PP .)` |
|  57 | `(2, VP -> VP PP .)` |
|  58 | `(8, PP -> . P NP)`  |
|  59 | `(2, VP -> V NP .)`  |
|  60 | `(3, NP -> NP . PP)` |
|  61 | `(0, S -> NP VP .)`  |
|  62 | `(2, VP -> VP . PP)` |
|  63 | `(8, P -> . with)`   |
|  64 | `(0, ROOT -> S .)`   |

- Total chart items: `64`
- Number of columns: `9` (`0` through `8`)

---

## Q4. Implementation Details

### Correctness: Tracking Best Derivations

The implementation is a Viterbi-style Earley parser. It does not merely decide grammaticality; it stores the best derivation for each Earley item and reconstructs the highest-probability parse at the end.

#### How an item is uniquely identified

An Earley item is represented by the `Item` dataclass with three fields:

- `rule`
- `dot_position`
- `start_position`

So the identity of an item is exactly the triple:

- which grammar rule it belongs to
- where the dot is in that rule
- where that constituent started in the input

This is the correct Earley state identity. Two derivations that reach the same rule, same dot position, and same start position are equivalent as recognizer states, even if they were reached by different histories.

#### What data structures are used

Each chart column is a `ChartColumn` object. The important internal structures are:

- `_items_in_order: List[Item]`
- `_queue: List[Item]`
- `_seen: Dict[Item, float]`
- `_backpointers: Dict[Item, Optional[BackPointer]]`

Their roles are:

- `_items_in_order` preserves insertion order for chart printing and for iterating over completed or waiting items.
- `_queue` plus `_next_index` is the worklist of items that still need processing.
- `_seen` maps each item to its current best weight.
- `_backpointers` maps each item to the single best backpointer structure that created that item.

#### How weights are stored

Rule probabilities are converted to negative log weights:

- `weight(rule) = -log2(probability)`

This is done in the `Grammar` loader when each `Rule` object is created.

The key consequence is:

- multiplying rule probabilities over a parse tree becomes adding rule weights
- the best parse is the parse with the minimum total weight

This is exactly the Viterbi objective used by the parser.

#### How backpointers work

The implementation uses a typed backpointer structure:

- `BackPointer(previous_item, previous_column, child)`

The `child` field is one of:

- `ScanChild(token)` for a terminal match
- `AttachChild(item, end_column)` for an attached completed constituent

This design is precise enough to reconstruct a full tree:

- a scan step contributes a terminal token directly
- an attach step contributes a completed subtree, which is reconstructed recursively

#### Predict step

When an item expects a nonterminal next, the parser predicts every rule expanding that nonterminal at the current column.

If the current item is:

- `(i, A -> α . B β)`

then for every grammar rule:

- `B -> γ`

the parser inserts:

- `(j, B -> . γ)`

where `j` is the current column.

Weight handling in `predict`:

- the predicted item receives the weight of its own rule
- no parent weight is added yet, because the predicted constituent is an independent subproblem whose best internal derivation is being computed from scratch

In code terms, `_predict` calls `ChartColumn.push(new_item, rule.weight, backpointer=None)`.

#### Scan step

When an item expects a terminal next and that terminal matches the current token, the parser advances the dot into the next column.

If the current item is:

- `(i, A -> α . w β)`

and the input token at the current position is `w`, then the parser inserts:

- `(i, A -> α w . β)`

into the next column.

Weight handling in `scan`:

- the weight does not change
- the lexical rule cost was already paid when the terminal rule itself was predicted

The backpointer stored is:

- `BackPointer(previous_item=item, previous_column=position, child=ScanChild(token))`

This records the exact terminal consumed at that step.

#### Attach step

When an item is complete, the parser attaches it to every waiting customer in the origin column.

If the completed item is:

- `(k, B -> γ .)` ending in column `j`

and there is a customer:

- `(i, A -> α . B β)` in column `k`

then the parser inserts:

- `(i, A -> α B . β)` into column `j`

Weight handling in `attach`:

- `new_weight = weight(customer) + weight(completed_item)`

This is the central Viterbi recurrence in the implementation. The customer already contains the cost of everything recognized to the left of the dot. The completed child contains the best cost of the constituent being attached. Their sum is therefore the best known cost of the longer partial parse.

The backpointer stored is:

- `BackPointer(previous_item=customer, previous_column=origin, child=AttachChild(item=completed_item, end_column=position))`

This precisely identifies which completed subtree was attached.

#### What happens when duplicate items are found

Duplicate detection happens in `ChartColumn.push`. The item itself is the dictionary key.

There are three cases:

- If the item has never been seen, it is inserted normally.
- If the item has been seen with a worse weight, the stored weight is replaced, the backpointer is replaced, and the item is requeued.
- If the item has been seen with an equal or better weight, the new candidate is discarded.

So the chart stores exactly one best derivation per unique Earley item.

#### Why the best derivation is preserved

The invariant is:

- for every stored item, `_seen[item]` is the minimum weight found so far for that item
- `_backpointers[item]` is the derivation step that achieves that minimum weight

Whenever a better derivation for the same item is found, both the weight and backpointer are updated together. Requeuing the improved item is necessary because any later items that depend on it must be recomputed using the improved weight.

That is why the final complete `ROOT` item in the last column corresponds to the globally best parse rather than merely the first parse found.

### Tree Reconstruction

Tree reconstruction begins from the best completed start item returned by `best_complete_item()` in the final column.

The method `_build_tree(item, end_column)` then walks backward through backpointers until the dot reaches the start of the rule.

The logic is:

- if the backpointer child is `ScanChild(token)`, append the token as a leaf
- if the backpointer child is `AttachChild(item, end_column)`, recursively build that child subtree
- move to `previous_item` and `previous_column`
- reverse the collected children at the end, because backtracking discovers them right-to-left

This yields a full bracketed parse tree whose internal nodes are grammar nonterminals and whose leaves are the scanned terminals.

---

## Q5. Efficiency

### Space Complexity

For an input of length `n`, the chart has exactly:

- `n + 1` columns

For a fixed grammar, the number of possible dotted-rule schemas is constant with respect to `n`. An item is determined by:

- one dotted-rule schema
- one start position

Within any fixed column, the start position can range over at most `0` through `n`, so there are `O(n)` possible distinct items per column.

Therefore:

- columns: `O(n)`
- items per column: `O(n)`

So the total chart size is:

- `O(n) * O(n) = O(n²)`

This matches the implementation, because each `ChartColumn` stores only one record per unique `Item`.

### Time Complexity

#### Predict

For a fixed grammar, each prediction expands one nonterminal into a constant-size set of grammar rules. Therefore each individual `predict` action is `O(1)`, and the total prediction cost over the whole chart is at most quadratic in practice and never dominant in the standard Earley bound.

#### Scan

A `scan` operation checks one token equality and, if successful, advances one item into the next column. That is `O(1)` per scan.

As with prediction, scanning is not the dominant cost.

#### Attach (dominant)

The expensive operation is `attach`.

For one completed item ending at column `j`, the implementation iterates over every item in the origin column `k`:

- `for customer in list(self.cols[origin].items()):`

For a fixed grammar, a column can contain `O(n)` items, so one attach can cost `O(n)`.

There can be `O(n²)` completed items across the full chart:

- `O(n)` columns
- `O(n)` complete items per column in the worst case

Therefore the total attach cost is:

- `O(n²) * O(n) = O(n³)`

This is why Earley parsing has cubic worst-case time.

#### Why attach causes cubic behavior

Attach is cubic because it combines two independently varying spans:

- the completed constituent can start at many earlier positions
- for each such completion, the parser may need to check many waiting customers in the origin column

That dependence on both the ending position and the origin-column customer set is what introduces the third factor of `n`.

### Importance of O(1) Duplicate Checking

The implementation avoids an unnecessary extra factor by using hashing.

Duplicate checking is done by dictionary lookup in:

- `ChartColumn._seen: Dict[Item, float]`

This means the question “have I already seen this item?” is expected `O(1)`.

That is crucial. Suppose duplicate checking were implemented by scanning the existing item list linearly. Then every attempted insertion would cost `O(n)` instead of `O(1)`.

Since attach already generates `O(n³)` candidate insertions in the worst case, adding a linear duplicate check would inflate the total complexity to:

- `O(n³) * O(n) = O(n⁴)`

The current implementation avoids that by making item identity hashable and by indexing items directly in a dictionary. This is not an incidental optimization; it is what keeps the implementation aligned with the intended Earley complexity bound rather than a slower naive variant.
