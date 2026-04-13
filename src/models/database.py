"""SQLite数据库管理"""
import sqlite3
import os
import json
from datetime import datetime


class Database:
    """数据库单例"""
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_db()
        return cls._instance

    def _init_db(self):
        """初始化数据库"""
        db_dir = os.path.expanduser('~/.stockradar')
        os.makedirs(db_dir, exist_ok=True)
        self.db_path = os.path.join(db_dir, 'stockradar.db')
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self):
        """创建数据表"""
        cursor = self.conn.cursor()
        # 自选股表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS watchlist (
                code TEXT PRIMARY KEY,
                name TEXT,
                added_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        # 选股历史表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS screener_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                conditions TEXT,
                results TEXT,
                count INTEGER,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        # 条件模板表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS condition_templates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE,
                conditions TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        # 设置表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        ''')
        self.conn.commit()

    # --- 自选股 ---
    def add_watchlist(self, code, name):
        try:
            self.conn.execute('INSERT OR REPLACE INTO watchlist (code, name) VALUES (?, ?)', (code, name))
            self.conn.commit()
            return True
        except Exception:
            return False

    def remove_watchlist(self, code):
        self.conn.execute('DELETE FROM watchlist WHERE code = ?', (code,))
        self.conn.commit()

    def get_watchlist(self):
        rows = self.conn.execute('SELECT * FROM watchlist ORDER BY added_at DESC').fetchall()
        return [dict(r) for r in rows]

    def is_in_watchlist(self, code):
        row = self.conn.execute('SELECT 1 FROM watchlist WHERE code = ?', (code,)).fetchone()
        return row is not None

    # --- 历史记录 ---
    def save_history(self, conditions, results):
        date = datetime.now().strftime('%Y-%m-%d %H:%M')
        self.conn.execute(
            'INSERT INTO screener_history (date, conditions, results, count) VALUES (?, ?, ?, ?)',
            (date, json.dumps(conditions, ensure_ascii=False),
             json.dumps(results, ensure_ascii=False), len(results))
        )
        self.conn.commit()

    def get_history(self, limit=50):
        rows = self.conn.execute(
            'SELECT * FROM screener_history ORDER BY id DESC LIMIT ?', (limit,)
        ).fetchall()
        return [dict(r) for r in rows]

    # --- 条件模板 ---
    def save_template(self, name, conditions):
        self.conn.execute(
            'INSERT OR REPLACE INTO condition_templates (name, conditions) VALUES (?, ?)',
            (name, json.dumps(conditions, ensure_ascii=False))
        )
        self.conn.commit()

    def get_templates(self):
        rows = self.conn.execute('SELECT * FROM condition_templates ORDER BY created_at DESC').fetchall()
        return [dict(r) for r in rows]

    def delete_template(self, name):
        self.conn.execute('DELETE FROM condition_templates WHERE name = ?', (name,))
        self.conn.commit()

    # --- 设置 ---
    def set_setting(self, key, value):
        self.conn.execute('INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)', (key, value))
        self.conn.commit()

    def get_setting(self, key, default=None):
        row = self.conn.execute('SELECT value FROM settings WHERE key = ?', (key,)).fetchone()
        return row['value'] if row else default
