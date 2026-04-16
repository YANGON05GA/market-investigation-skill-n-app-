"""市场分析 AI Agent - 数据库模块

使用 SQLite 存储历史报告，支持查询、导出。
"""
import json
import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "reports.db")


def get_db():
    """获取数据库连接"""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """初始化数据库表"""
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            brand TEXT NOT NULL,
            created_at TEXT NOT NULL,
            analysis_json TEXT NOT NULL,
            pdf_filename TEXT,
            status TEXT DEFAULT 'completed'
        )
    """)
    conn.commit()
    conn.close()


def save_report(brand: str, analysis: dict, pdf_filename: str = None) -> int:
    """保存报告到数据库"""
    conn = get_db()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur = conn.execute(
        "INSERT INTO reports (brand, created_at, analysis_json, pdf_filename) VALUES (?, ?, ?, ?)",
        (brand, now, json.dumps(analysis, ensure_ascii=False), pdf_filename),
    )
    report_id = cur.lastrowid
    conn.commit()
    conn.close()
    return report_id


def list_reports() -> list[dict]:
    """获取所有历史报告列表"""
    conn = get_db()
    rows = conn.execute(
        "SELECT id, brand, created_at, pdf_filename, status FROM reports ORDER BY created_at DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_report(report_id: int) -> dict:
    """获取单份报告详情"""
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM reports WHERE id = ?", (report_id,)
    ).fetchone()
    conn.close()
    if row is None:
        return None
    result = dict(row)
    result["analysis"] = json.loads(result["analysis_json"])
    return result


def delete_report(report_id: int) -> bool:
    """删除报告"""
    conn = get_db()
    cur = conn.execute("DELETE FROM reports WHERE id = ?", (report_id,))
    conn.commit()
    conn.close()
    return cur.rowcount > 0