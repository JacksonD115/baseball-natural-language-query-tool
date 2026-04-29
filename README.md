# baseball-natural-language-query-tool

# Baseball Stats Query Engine

A Python/pandas baseball analytics tool that lets users ask plain-English questions about historical batting and pitching statistics using Lahman-style CSV data.

The project supports natural-language style queries such as:

- "Most home runs in 2022"
- "All hitters with at least 200 HR since 2018"
- "Best ERA in 2023 minimum 150 IP"
- "All qualified pitchers since 2016 with an ERA under 2.51 single season"
- "Top 10 OPS from 2020 to 2022 minimum 1000 PA"
- "Most strikeouts from 2020 to 2025 minimum 500 IP"

The goal of this project is to make baseball statistics easier to explore without needing to manually write pandas filters for every question.

---

## Features

- Query batting and pitching statistics using simple English
- Supports single-season and combined multi-season queries
- Handles year filters such as:
  - `in 2023`
  - `from 2020 to 2022`
  - `since 2018`
- Supports common batting stats:
  - HR
  - RBI
  - H
  - BA
  - OBP
  - SLG
  - OPS
  - PA
  - AB
- Supports common pitching stats:
  - ERA
  - WHIP
  - SO
  - K/9
  - BB/9
  - K/BB
  - IP
  - W
  - L
  - SV
  - GS
- Applies qualifiers such as:
  - minimum plate appearances
  - minimum innings pitched
  - qualified hitters
  - qualified pitchers
  - minimum home runs
  - minimum strikeouts
- Joins player IDs with real player names from `People.csv`
- Supports "show all" style queries instead of only top 10 results
- Separates pre-group filters and post-group filters for accurate multi-season leaderboards

---

## Example Queries

### Batting

'''Python:
python ask_query.py -> Type in your query
