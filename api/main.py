"""ACC Reality Check API. Reads only acc.db, which sits next to this file."""
import os
import sqlite3

from fastapi import FastAPI, HTTPException

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'acc.db')
app = FastAPI(title='ACC Reality Check')


def query(sql, params=()):
    """Run a read-only query with ? placeholders and return a list of dicts."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(r) for r in conn.execute(sql, params).fetchall()]


@app.get('/')
def root():
    return {'message': 'ACC Reality Check API', 'docs': '/docs'}

# TODO: /teams, /teams/{team}, /games?date=, /matchup?a=&b=, /leaders?stat=
