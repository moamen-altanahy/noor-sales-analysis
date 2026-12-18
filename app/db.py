"""One small database layer: Postgres in production, SQLite for local runs and tests.

The same SQL is written with `?` placeholders and rewritten to `%s` on Postgres, so the queries
read the same in both places. Every query returns plain dicts.
"""
import os
import sqlite3


class Database:
    def __init__(self, url=None, sqlite_path=None):
        self.url = url if url is not None else os.environ.get("DATABASE_URL", "")
        self.pg = self.url.startswith(("postgres://", "postgresql://"))
        self.sqlite_path = sqlite_path or os.environ.get("SQLITE_PATH", "noor_sales.db")

    def _connect(self):
        if self.pg:
            import psycopg
            from psycopg.rows import dict_row

            return psycopg.connect(self.url, row_factory=dict_row, connect_timeout=15)
        con = sqlite3.connect(self.sqlite_path)
        con.row_factory = sqlite3.Row
        return con

    def query(self, sql, params=()):
        if self.pg:
            sql = sql.replace("?", "%s")
        con = self._connect()
        try:
            cur = con.execute(sql, params)
            if cur.description is None:
                con.commit()
                return []
            rows = [dict(r) for r in cur.fetchall()]
            con.commit()
            return rows
        finally:
            con.close()

    def executescript(self, script):
        con = self._connect()
        try:
            if self.pg:
                cur = con.cursor()
                try:
                    for statement in [s.strip() for s in script.split(";") if s.strip()]:
                        cur.execute(statement)
                finally:
                    cur.close()
                con.commit()
            else:
                con.executescript(script)
                con.commit()
        finally:
            con.close()
