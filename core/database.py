import sqlite3
import os

class Database:
    def __init__(self, db_file="settings.db"):
        self.db_file = db_file
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alarm_settings (
                metal TEXT PRIMARY KEY,
                high REAL,
                low REAL,
                pct REAL
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS time_rules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                metal TEXT,
                duration_minutes INTEGER,

                drop_percent REAL
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS app_config (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        ''')
        conn.commit()
        conn.close()

    def save_setting(self, metal, high, low, pct):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO alarm_settings (metal, high, low, pct)
            VALUES (?, ?, ?, ?)
        ''', (metal, high, low, pct))
        conn.commit()
        conn.close()

    def load_settings(self):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute('SELECT metal, high, low, pct FROM alarm_settings')
        rows = cursor.fetchall()
        conn.close()
        
        settings = {}
        for row in rows:
            settings[row[0]] = {
                "high": row[1],
                "low": row[2],
                "pct": row[3]
            }
        return settings

    def add_time_rule(self, metal, duration, percent):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute('INSERT INTO time_rules (metal, duration_minutes, drop_percent) VALUES (?, ?, ?)', (metal, duration, percent))
        conn.commit()
        conn.close()

    def delete_time_rule(self, rule_id):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM time_rules WHERE id = ?', (rule_id,))
        conn.commit()
        conn.close()

    def update_time_rule(self, rule_id, metal, duration, percent):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute('UPDATE time_rules SET metal = ?, duration_minutes = ?, drop_percent = ? WHERE id = ?', (metal, duration, percent, rule_id))
        conn.commit()
        conn.close()

    def get_time_rules(self):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute('SELECT id, metal, duration_minutes, drop_percent FROM time_rules')
        rows = cursor.fetchall()
        conn.close()
        return rows

    def save_config(self, key, value):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute('INSERT OR REPLACE INTO app_config (key, value) VALUES (?, ?)', (key, value))
        conn.commit()
        conn.close()

    def get_config(self, key):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute('SELECT value FROM app_config WHERE key = ?', (key,))
        row = cursor.fetchone()
        conn.close()
        return row[0] if row else None
