# ACC Reality Check

DS2002 Fall 2026 capstone. Which ACC men's basketball teams are as good as their records?

## Team
- Anh — TODO role
- TODO partner — TODO role

## Sources and pull dates
- Torvik ratings: https://barttorvik.com/2027_team_results.csv — snapshots saved on: TODO (see `raw/torvik/`)
- ESPN scoreboard and summary JSON: https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/ — games from 2026-11-01 through TODO, pulled on TODO

## How to run
1. `python -m venv .venv`, activate it, then `pip install -r requirements.txt`
2. Save today's Torvik CSV as `raw/torvik/torvik_YYYY-MM-DD.csv`
3. Open `acc_reality_check.ipynb`, choose the `.venv` kernel, and Run All

## Database tables (`acc.db`)
| Table | One row per |
|---|---|
| teams | team |
| team_crosswalk | source name |
| ratings | team per snapshot date |
| games | game |
| team_games | team per game |
| player_games | player per game |

## Live API
TODO: https://USERNAME.pythonanywhere.com

| Route | Returns |
|---|---|
| `/teams` | All 18 ACC teams with record, efficiency margin, avg opponent Barthag, label |
| `/teams/{team}` | One team's summary and last five games (404 if unknown) |
| `/games?date=YYYY-MM-DD` | Every game on that Eastern date |
| `/matchup?a=...&b=...` | Both teams' ratings, the favorite, and the margin gap |
| `/leaders?stat=...` | ACC players per game in points, rebounds, assists, steals, or blocks (400 otherwise) |

## Presentation
TODO: video link (test in a private window)

## Reflection
TODO: in section 7 of `acc_reality_check.ipynb`, or here.
