# ACC Reality Check

DS2002 Fall 2026 capstone. Our goal is to find out which ACC men's basketball teams are as good as their records and which teams have built their records against easier opponents. We combine Torvik's team ratings with ESPN's game results and box scores, store the data in SQLite, answer six questions using SQL, and publish our results through an API.

## Team

- Anh Bach — data pipeline, SQLite database, SQL analysis, and charts
- Andrew Kim — API development, PythonAnywhere deployment, and reflections

## Data sources and pull dates

Data as of December 15, 2026:

| Source | Pull dates and coverage |
|---|---|
| [Torvik team ratings CSV](https://barttorvik.com/2027_team_results.csv) | Live snapshots saved on December 13, 14, and 15, 2026. |
| [Torvik daily ratings archive](https://barttorvik.com/timemachine/bundles/2027_team_results_daily.zip) | Downloaded December 13, 2026. We use archived snapshots dated November 18 through December 12 after adjusting their dates. |
| [ESPN scoreboard](https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard?groups=2&dates=20261214&limit=200) | First pulled December 13, 2026. The December 15 notebook run covers November 1 through December 14, with one request per date. |
| [ESPN game summaries](https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/summary?event=401920307) | First pulled December 13, 2026, with new summaries added as games finish. One summary per finished game. |

We save our live Torvik snapshots in `raw/torvik/` and the historical archive in `raw/torvik_archive/`. We started collecting our own snapshots on December 13, so earlier ratings come from the historical archive. We label the two sources separately and shift the archived dates forward by one day because the archived ratings appear to include games played on their original dates. This reduces the risk of using ratings that already include the result of a game being predicted. Q6 reports results with the archive included and with only the snapshots we saved ourselves. The archive is a historical estimate rather than a replacement for collecting daily snapshots.

ESPN responses are saved in `raw/espn/` and reused on later runs. These JSON files are not committed because the notebook can download them again.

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

The database is stored in [acc.db](acc.db). Each table has a primary key, and we use `INSERT OR REPLACE` so the pipeline can be run again without creating duplicate rows.

| Table | One row per | Rows as of December 15 |
|---|---|---:|
| `teams` | Team, including ESPN and Torvik names and ACC membership | 167 |
| `team_crosswalk` | Source and team name | 333 |
| `ratings` | Team per snapshot date | 10,220 |
| `games` | Finished game | 205 |
| `team_games` | Team per game, including scores, margin, box score totals, and possessions | 410 |
| `player_games` | Player per game, including minutes and individual statistics | 4,463 |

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

| Route | Returns |
|---|---|
| `/teams` | All 18 ACC teams with records, efficiency margins, average opponent Barthag, and labels. |
| `/teams/{team}` | One team's summary and last five games, including opponents and margins. Returns 404 for an unknown team. |
| `/games?date=YYYY-MM-DD` | All games in the database on that Eastern date, with both teams and scores. |
| `/matchup?a=Virginia&b=Duke` | Both teams' current ratings, the favorite by Barthag, and the difference between their efficiency margins. |
| `/leaders?stat=points` | ACC players ranked by points, rebounds, assists, steals, or blocks per game. Returns 400 for an unsupported statistic. |

We tested all five API routes and verified the expected 404 and 400 error responses in Section 6 of our notebook.

We compared records, winning percentages, efficiency margins, rankings, and average opponent Barthag values for all 18 ACC teams against our local SQL  results. We also verified that the API returned the correct game IDs for the latest game date and the newest ratings snapshot. All checks passed. 
The API assigns a Record ahead of rating or Rating ahead of record label when the two rankings differ by at least five positions. Teams with smaller differences receive the Similar ranks label.

Chart 4 uses JSON returned directly by the published /teams endpoint.

To test the API locally, run the following command from the repository root with the virtual environment active:

```bash
python -m uvicorn api.main:app --reload --port 8000
```

Open http://127.0.0.1:8000/docs to test the routes.

## Reflection

Our answers to all five reflection questions are in Section 7 of [acc_reality_check.ipynb](acc_reality_check.ipynb).

## Presentation

https://drive.google.com/file/d/162tJd_ybNVk2lFBzYP15PSRbmivUVJXZ/view?usp=drive_link