from contextlib import closing
from datetime import date as CalendarDate
from pathlib import Path
import sqlite3

from fastapi import FastAPI, HTTPException


app = FastAPI(title='ACC Reality Check')
app_dir = Path(__file__).resolve().parent
db_path = app_dir / 'acc.db'  # PythonAnywhere uploads the database beside main.py.
if not db_path.is_file():
    db_path = app_dir.parent / 'acc.db'  # The shared repository keeps it at the root.


def query(sql, params=()):
    with closing(sqlite3.connect(db_path.as_uri() + '?mode=ro', uri=True)) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute(sql, params)]


# Rank all 18 teams before filtering to one. Rounding matches Q1 in the notebook.
SUMMARY = '''
WITH latest AS (
    SELECT * FROM ratings WHERE snapshot_date = (SELECT MAX(snapshot_date) FROM ratings)
), stats AS (
    SELECT t.espn_id AS team_id, t.espn_name AS team, t.torvik_name,
           COUNT(*) AS games_played, SUM(tg.win) AS wins, COUNT(*) - SUM(tg.win) AS losses,
           ROUND(AVG(tg.win), 3) AS win_pct, ROUND(r.adjoe - r.adjde, 1) AS eff_margin,
           ROUND(AVG(opp_r.barthag), 3) AS avg_opp_barthag
    FROM teams t
    JOIN team_games tg ON tg.team_id = t.espn_id
    JOIN latest r ON r.team = t.torvik_name
    JOIN teams opp ON opp.espn_id = tg.opp_id
    LEFT JOIN latest opp_r ON opp_r.team = opp.torvik_name
    WHERE t.is_acc = 1
    GROUP BY t.espn_id, t.espn_name, t.torvik_name, r.adjoe, r.adjde
), ranked AS (
    SELECT *, RANK() OVER (ORDER BY win_pct DESC) AS record_rank,
              RANK() OVER (ORDER BY eff_margin DESC) AS margin_rank
    FROM stats
)
SELECT *, wins || '-' || losses AS record,
       CASE WHEN margin_rank - record_rank >= 5 THEN 'Record ahead of rating'
            WHEN record_rank - margin_rank >= 5 THEN 'Rating ahead of record'
            ELSE 'Similar ranks' END AS label
FROM ranked
'''


@app.get('/')
def root():
    return {'message': 'ACC Reality Check API', 'docs': '/docs'}


@app.get('/teams')
def teams():
    return query(SUMMARY + ' ORDER BY team')


@app.get('/teams/{team}')
def team_detail(team: str):
    name = team.strip()
    rows = query(SUMMARY + '''
        WHERE team = ? COLLATE NOCASE OR torvik_name = ? COLLATE NOCASE
    ''', (name, name))
    if not rows:
        raise HTTPException(status_code=404, detail='Unknown ACC team')
    summary = rows[0]
    recent = query('''
        SELECT tg.game_date, opp.espn_name AS opponent, tg.site, tg.pts_for,
               tg.pts_against, tg.margin
        FROM team_games tg
        JOIN teams opp ON opp.espn_id = tg.opp_id
        JOIN games g ON g.game_id = tg.game_id
        WHERE tg.team_id = ?
        ORDER BY g.start_utc DESC, g.game_id DESC LIMIT 5
    ''', (summary['team_id'],))
    return {'summary': summary, 'last_five': recent}


@app.get('/games')
def games(date: CalendarDate):
    return query('''
        SELECT g.game_id, g.game_date, h.espn_name AS home_team, g.home_pts,
               a.espn_name AS away_team, g.away_pts, g.neutral_site
        FROM games g
        JOIN teams h ON h.espn_id = g.home_id
        JOIN teams a ON a.espn_id = g.away_id
        WHERE g.game_date = ? ORDER BY g.start_utc, g.game_id
    ''', (date.isoformat(),))


def latest_rating(name):
    name = name.strip()
    rows = query('''
        SELECT r.team, r.snapshot_date, r.barthag, r.adjoe, r.adjde,
               r.barthag_rank, r.adjt, r.adjoe - r.adjde AS eff_margin
        FROM ratings r LEFT JOIN teams t ON t.torvik_name = r.team
        WHERE r.snapshot_date = (SELECT MAX(snapshot_date) FROM ratings)
          AND (r.team = ? COLLATE NOCASE OR t.espn_name = ? COLLATE NOCASE)
    ''', (name, name))
    if not rows:
        raise HTTPException(status_code=404, detail='Unknown rated team')
    return rows[0]


@app.get('/matchup')
def matchup(a: str, b: str):
    first, second = latest_rating(a), latest_rating(b)
    favorite = None
    if first['barthag'] != second['barthag']:
        favorite = max((first, second), key=lambda t: t['barthag'])['team']
    gap = abs(first['eff_margin'] - second['eff_margin'])
    return {'a': first, 'b': second, 'favorite': favorite, 'eff_margin_gap': round(gap, 2)}


@app.get('/leaders')
def leaders(stat: str):
    if stat not in ('points', 'rebounds', 'assists', 'steals', 'blocks'):
        raise HTTPException(status_code=400, detail='Choose points, rebounds, assists, steals, or blocks')
    return query('''
        SELECT pg.athlete_id, pg.player_name, t.espn_name AS team, COUNT(*) AS games_played,
               AVG(CASE ? WHEN 'points' THEN pg.points WHEN 'rebounds' THEN pg.rebounds
                          WHEN 'assists' THEN pg.assists WHEN 'steals' THEN pg.steals
                          WHEN 'blocks' THEN pg.blocks END) AS per_game
        FROM player_games pg JOIN teams t ON t.espn_id = pg.team_id
        WHERE t.is_acc = 1
        GROUP BY pg.athlete_id, pg.player_name, t.espn_id, t.espn_name
        ORDER BY per_game DESC, games_played DESC, pg.player_name, pg.athlete_id
    ''', (stat,))
