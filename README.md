# Bordereau checker against binding authority terms

**An independent proof of concept for Parsewise, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with Parsewise. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

Parsewise is AI that reviews insurance submissions, policies and claims, and ties each finding to its source.

## The problem I think you face

In delegated authority business, every month a coverholder sends a bordereau with hundreds of policies, and the insurer has to confirm each one stayed inside the binder: period, territories, classes, maximum sums insured, minimum rates and aggregate caps. Reviewers do this row by row in a spreadsheet, and a finding is only useful if it says which row and which clause. That's the same 'tie it to the source' problem, applied to delegated business.

## What this proof of concept does

- Reads the binder's terms as data: period, territories with aggregate caps, classes with maximum sums insured and minimum rates.
- Checks every bordereau row for period, territory, class, limit and rate breaches and duplicate policy numbers.
- Keeps a running aggregate per territory and flags the row that takes it over the cap.
- Cites the row, column and binder clause for every finding.

## How it works

```mermaid
flowchart TD
    B[Binder terms as data] --> C[Check each bordereau row]
    R[Bordereau CSV] --> C
    C --> P{Inception in binder period?}
    C --> T{Territory and class authorised?}
    C --> L{Sum insured within class maximum?}
    C --> M{Rate at or above minimum?}
    C --> A{Running territory aggregate within cap?}
    C --> D{Duplicate policy number?}
    P -->|no| F[Finding: row, column, clause]
    T -->|no| F
    L -->|no| F
    M -->|no| F
    A -->|no| F
    D -->|yes| F
    F --> REP[Review report for the delegated authority team]
```

## Architecture

```mermaid
flowchart LR
    PDF[Binder wording] --> EXT[Extract terms with citations]
    EXT --> TERMS[(Binder terms)]
    XLS[Monthly bordereau] --> CHK[checker.check]
    TERMS --> CHK
    CHK --> RPT[Findings tied to row + clause]
    RPT --> UW[Underwriter / DA auditor]
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (5 passed)
```

## Demo output

```text
Bordereau Nov 2026 vs binder B0621-DEMO-2026: 10 rows, 3 clean, 7 findings

  row  4 [gross_premium] rate 2.50 per mille below the 3.0 minimum  <- Schedule item 7.2
  row  5 [sum_insured] 6,100,000 over the 5,000,000 maximum for Commercial property  <- Schedule item 7.1
  row  6 [inception] 2027-01-04 outside binder period 2026-01-01 to 2026-12-31  <- Schedule item 3 (period)
  row  7 [territory] territory Northern Ireland not authorised  <- Schedule item 5 (territorial limits)
  row  8 [sum_insured] Wales aggregate reaches 5,350,000, over the 5,000,000 cap  <- Schedule item 9 (aggregate limits)
  row  9 [policy_no] duplicate of row 3  <- reporting
  row 10 [class] class Restaurant not authorised  <- Schedule item 6 (classes of business)
```

## What's in the repo

| File | What it does |
|---|---|
| `checker.py` | Row checks, running aggregates and citations |
| `data/binder.json` | A mock binder's terms |
| `data/bordereau_2026_11.csv` | A ten-row mock bordereau with seeded breaches |
| `demo.py` | Checks the bordereau and prints findings with clauses |
| `tests/` | Tests for each kind of breach and for citations |

## What I inferred, and the limits

I inferred this from Parsewise's public description of reviewing insurance documents with findings tied to sources; I picked delegated authority bordereaux as one place that fits, but I don't know whether you work on them. The binder, clauses and policies are made up, and real binders have far more terms than this models.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
