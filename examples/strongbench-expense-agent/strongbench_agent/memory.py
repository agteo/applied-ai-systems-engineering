"""Opt-in, scoped SQLite fact history. Supply tools from a trusted session."""
import sqlite3


class Memory:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.execute("""CREATE TABLE IF NOT EXISTS facts(
            employee TEXT, fact TEXT, version INTEGER, value TEXT, source TEXT,
            effective INTEGER, expires INTEGER, recorded INTEGER, supersedes INTEGER,
            PRIMARY KEY(employee, fact, version))""")

    def save(self, employee, fact, value, source, effective, recorded, expires=None):
        if expires is not None and effective >= expires:
            raise ValueError("invalid effective interval")
        with self.db:
            last = self.db.execute("SELECT max(version) FROM facts WHERE employee=? AND fact=?",
                                   (employee, fact)).fetchone()[0]
            version = (last or 0)+1
            self.db.execute("INSERT INTO facts VALUES (?,?,?,?,?,?,?,?,?)",
                            (employee, fact, version, value, source, effective, expires, recorded, last))
            return version

    def read(self, employee, fact, date):
        row = self.db.execute("""SELECT * FROM facts WHERE employee=? AND fact=?
            AND effective<=? AND (expires IS NULL OR expires>?)
            ORDER BY version DESC LIMIT 1""", (employee, fact, date, date)).fetchone()
        return dict(row) if row else None

    def tools(self, employee):
        def recall(fact, date):
            return self.read(employee, fact, date)
        return {"recall": recall}

    def forget(self, employee, fact):
        with self.db:
            self.db.execute("DELETE FROM facts WHERE employee=? AND fact=?", (employee, fact))

    def close(self):
        self.db.close()
