# ACC Reality Check

DS2002 Fall 2026 capstone. Our goal is to find out which ACC men's basketball teams are as good as their records and which teams have built their records against easier opponents. We combine Torvik's team ratings with ESPN's game results and box scores, store the data in SQLite, answer six questions using SQL, and publish our results through an API.

## Team

- Anh Bach — data pipeline, SQLite database, SQL analysis, and charts
- Andrew Kim — API development, PythonAnywhere deployment, and reflections

## Data sources and pull dates

Data as of December 15, 2026:

| Source | When we collected it | What we used |
|---|---|---|
| [Torvik ratings](https://barttorvik.com/2027_team_results.csv) | December 13, 14, 15 and 18, 2026 | Four team-collected snapshots with 365 Division I teams each. We did not save live files on December 16 or 17. |
| [Torvik daily archive](https://barttorvik.com/timemachine/bundles/2027_team_results_daily.zip) | December 13, 2026 | 25 historical snapshots with effective dates from November 18 through December 12. |
| [ESPN scoreboards](https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard?groups=2&dates=20261217&limit=200) | First pull December 13. We added scoreboards for December 15–17 on December 18. | One scoreboard per day from November 1 through December 17, 2026, covering 47 dates. |
| [ESPN game summaries](https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/summary?event=401909691) | First pull December 13. We reused 205 summaries from December 15 and added 10 on December 18. | One box score for each of 215 finished games. |

We kept the four live CSVs in `raw/torvik/` and the original archive in `raw/torvik_archive/`. We store the two sources separately using the `source` column in `ratings`. An archived record appears to include games played on the printed date. We moved its effective date forward by one day and only used ratings dated strictly before each game in Q6.

We began saving our own snapshots on December 13. The higher-Barthag team won **9 of 11** eligible games (81.8%) using those snapshots. With archived ratings included, the favorite won **98 of 127** games (77.2%). The larger sample includes the 11 live-only games. We cannot verify the original publication time of the archived ratings.

## How to run

1. Clone the repository and open its root folder.

   ```bash
   git clone https://github.com/anhnbach/acc-reality-check-final.git
   cd acc-reality-check-final
   ```

2. Create a virtual environment and install the required packages.

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   python -m ipykernel install --user --name acc-reality-check --display-name "Python (ACC Reality Check)"
   ```

   On Windows PowerShell, use `.\.venv\Scripts\Activate.ps1` instead of `source .venv/bin/activate`.

3. Open [acc_reality_check.ipynb](acc_reality_check.ipynb) in Jupyter or VS Code and select the Python (ACC Reality Check) kernel. The notebook attempts to download the current Torvik CSV. If the request fails, download the CSV in a browser and save it as `raw/torvik/torvik_YYYY-MM-DD.csv`, using the actual download date.

4. Run Sections 0–5 from the repository root. The notebook downloads missing ESPN data through the previous Eastern date, cleans and transforms the data, loads `acc.db`, checks that repeated loads do not create duplicates, and runs the six SQL analyses.

5. Upload the updated `acc.db` to PythonAnywhere next to `main.py` and reload the site before running Section 6. This makes sure the notebook and the API use the same data. For the final submission, restart the kernel, run all cells from the top, and save the outputs.

## Database tables

| Table | One row per | Rows on December 18 |
|---|---|---:|
| `teams` | Team appearing in a game, identified by ESPN ID | 171 |
| `team_crosswalk` | Source and team spelling | 341 |
| `ratings` | Team and effective snapshot date | 10,585 |
| `games` | Finished game | 215 |
| `team_games` | Team in a game, with scores, site and estimated possessions | 430 |
| `player_games` | Player who appeared in a game | 4,665 |

## Analysis

All six questions are answered using SQL in Section 4 of the notebook.

1. Record versus rating
2. Strength of opponents
3. Close games and recent form
4. Pace and points per possession
5. Leading scorers and their share of team points
6. Whether the higher-rated team wins

The notebook includes four visualizations, three generated directly from SQL query results and one generated from JSON returned by our published FastAPI application. Section 5 contains a decision log documenting our cleaning and transformation decisions, including the number of rows affected by each decision.

## Live API

- Base URL: https://hyunderscore.pythonanywhere.com
- Interactive documentation: https://hyunderscore.pythonanywhere.com/docs

We built the API using FastAPI. It reads directly from `acc.db` and does not make additional requests to ESPN or Torvik. The source code and package requirements are in the [api/](api/) folder.

| Example request | Result |
|---|---|
| [`/teams`](https://hyunderscore.pythonanywhere.com/teams) | All 18 ACC teams with records, adjusted margins, average opponent Barthag and rank labels. |
| [`/teams/Pittsburgh`](https://hyunderscore.pythonanywhere.com/teams/Pittsburgh) | One team’s summary and last five games with opponents and margins. An unknown team returns 404. |
| [`/games?date=2026-12-17`](https://hyunderscore.pythonanywhere.com/games?date=2026-12-17) | All games on that Eastern date with both teams and scores. |
| [`/matchup?a=Virginia&b=Duke`](https://hyunderscore.pythonanywhere.com/matchup?a=Virginia&b=Duke) | Both teams’ latest ratings, the higher-Barthag favorite and the absolute gap in unrounded efficiency margins. |
| [`/leaders?stat=points`](https://hyunderscore.pythonanywhere.com/leaders?stat=points) | ACC players ranked by points, rebounds, assists, steals or blocks per game. An unsupported stat returns 400. |

The [API code and deployment requirements](api/) are in the repository. To test locally, run `python -m uvicorn api.main:app --reload --port 8000` from the root and open [the local documentation](http://127.0.0.1:8000/docs). The local app reads the root database when there is no copy next to `main.py`.

## Presentation

https://drive.google.com/file/d/162tJd_ybNVk2lFBzYP15PSRbmivUVJXZ/view?usp=drive_link