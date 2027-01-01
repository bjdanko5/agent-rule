#!/usr/bin/env python3
"""Замер производительности T3 Code по statev2.sqlite.

Использование:
  python3 t3_perf_report.py [путь к statev2.sqlite]
  # по умолчанию: ~/.t3/userdata/statev2.sqlite

Открывает БД в read-only режиме, ничего не меняет.
"""
import json
import os
import sqlite3
import sys
from datetime import datetime, timezone

DB = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/.t3/userdata/statev2.sqlite")
if not os.path.exists(DB):
    sys.exit(f"нет файла: {DB}")

conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)


def rows(q, *a):
    return conn.execute(q, a).fetchall()


def ts(s):
    """ISO-8601 с Z -> datetime (utc). None если пусто/бито."""
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None


def dur_s(a, b):
    if a and b:
        return (b - a).total_seconds()
    return None


def fmt(v, unit="s"):
    if v is None:
        return "n/a"
    return f"{v:.1f}{unit}" if unit == "s" else str(v)


print("=" * 72)
print("T3 Code perf report —", DB)
print("=" * 72)

# ---------- 1. Размер БД ----------
print("\n[1] РАЗМЕР БД")
for f in (DB, DB + "-wal", DB + "-shm"):
    if os.path.exists(f):
        print(f"  {os.path.basename(f):30s} {os.path.getsize(f)/1e6:8.1f} MB")
wal = DB + "-wal"
if os.path.exists(wal):
    wal_mb = os.path.getsize(wal) / 1e6
    if wal_mb > 100:
        print(f"  ⚠ WAL разросся до {wal_mb:.0f} MB — checkpoint не проходит, запись тормозит")

# ---------- 2. Время run'ов (главная метрика) ----------
print("\n[2] ВРЕМЯ RUN'ОВ (по payload_json runs)")
runs = rows(
    """SELECT r.run_id, r.thread_id, r.status, r.payload_json, t.title
       FROM orchestration_v2_projection_runs r
       LEFT JOIN orchestration_v2_projection_threads t ON t.thread_id = r.thread_id
       ORDER BY r.requested_at"""
)
buckets = []  # (queue, start, gen, total, title, status)
for run_id, thread_id, status, pj, title in runs:
    p = json.loads(pj)
    req, st, done = ts(p.get("requestedAt")), ts(p.get("startedAt")), ts(p.get("completedAt"))
    if status == "running" and not done:
        continue  # текущий — не считаем
    queue = dur_s(req, st)
    gen = dur_s(st, done)
    total = dur_s(req, done)
    if total is not None:
        buckets.append((queue, gen, total, (title or thread_id)[:44], status))

if buckets:
    qs = sorted(b[0] for b in buckets if b[0] is not None)
    gs = sorted(b[1] for b in buckets if b[1] is not None)
    ts_ = sorted(b[2] for b in buckets if b[2] is not None)

    def pct(arr, p):
        if not arr:
            return None
        i = min(len(arr) - 1, int(len(arr) * p))
        return arr[i]

    print(f"  completed runs: {len(buckets)}")
    for name, arr in (("очередь (req→start)", qs), ("генерация (start→done)", gs), ("итого", ts_)):
        if arr:
            print(f"  {name:24s} med {pct(arr,0.5):6.1f}s  p90 {pct(arr,0.9):6.1f}s  max {arr[-1]:6.1f}s")
    print("\n  топ-5 медленных run'ов:")
    for q, g, t, title, status in sorted(
        (b for b in buckets if b[2] is not None), key=lambda b: -b[2]
    )[:5]:
        print(f"   {t:7.1f}s (gen {fmt(g)})  {status:9s}  {title}")
    # узкое место: очередь vs генерация
    if qs and gs:
        qm, gm = sorted(qs)[len(qs)//2], sorted(gs)[len(gs)//2]
        print(f"\n  медиана: очередь {qm:.1f}s vs генерация {gm:.1f}s → ", end="")
        print("узкое место — ОЧЕРЕДЬ (старт/подготовка)") if qm > gm else print("узкое место — ГЕНЕРАЦИЯ (модель)")
else:
    print("  нет завершённых run'ов")

# ---------- 3. Треды: размер = скорость открытия ----------
print("\n[3] ТРЕДЫ ПО РАЗМЕРУ (влияет на открытие/прокрутку UI)")
threads = rows(
    """SELECT t.thread_id, t.title, t.archived_at, ic.item_count,
              (SELECT count(*) FROM orchestration_v2_projection_messages m WHERE m.thread_id = t.thread_id)
       FROM orchestration_v2_projection_threads t
       LEFT JOIN orchestration_v2_projection_thread_item_counts ic ON ic.thread_id = t.thread_id
       ORDER BY ic.item_count DESC"""
)
for tid, title, arch, ic, msgs in threads[:8]:
    flag = "⚠" if (ic or 0) > 300 else " "
    print(f"  {flag} items {ic or 0:5d}  msgs {msgs:5d}  {'arch' if arch else 'ACT '}  {(title or tid)[:50]}")
big = [t for t in threads if (t[3] or 0) > 300]
if big:
    print(f"  ⚠ тредов >300 items: {len(big)} — UI-открытие и скролл будут лагать")

# ---------- 4. Сообщения: объём текста (тяжесть загрузки) ----------
print("\n[4] ОБЪЁМ ТЕКСТА СООБЩЕНИЙ (топ-5 тредов)")
rows_ = rows(
    """SELECT m.thread_id, count(*), sum(length(m.payload_json))/1024
       FROM orchestration_v2_projection_messages m
       GROUP BY m.thread_id ORDER BY 3 DESC LIMIT 5"""
)
for tid, n, kb in rows_:
    print(f"  {n:5d} msgs  {kb or 0:8.0f} KB  {tid[:60]}")

# ---------- 5. Статусы и зависшие ----------
print("\n[5] СТАТУСЫ RUN'ОВ")
for status, n in rows(
    "SELECT status, count(*) FROM orchestration_v2_projection_runs GROUP BY status"
):
    print(f"  {status:12s} {n}")
stuck = rows(
    """SELECT r.run_id, r.thread_id, r.requested_at FROM orchestration_v2_projection_runs r
       WHERE r.status IN ('running','queued') AND r.requested_at < datetime('now','-1 hour')"""
)
for run_id, tid, req in stuck:
    print(f"  ⚠ зависший run: {req}  {tid[:40]}  {run_id[:40]}")

# ---------- 6. Индексы и FTS ----------
print("\n[6] ИНДЕКСЫ / ПОИСК")
fts_n = rows(
    "SELECT count(*) FROM sqlite_master WHERE type='table' AND sql LIKE '%fts5%'"
)[0][0]
print(f"  fts5-таблиц: {fts_n}")
idx = rows(
    "SELECT count(*) FROM sqlite_master WHERE type='index' AND tbl_name LIKE 'orchestration_v2_projection_%'"
)[0][0]
print(f"  индексов на projection-таблицах: {idx}")

# ---------- 7. Сессии провайдера ----------
print("\n[7] ПРОВАЙДЕР-СЕССИИ")
for pid, tid, status, model in rows(
    "SELECT provider_session_id, thread_id, status, model FROM orchestration_v2_projection_provider_sessions"
):
    print(f"  {status:10s} {(model or '?'):20s} {tid[:50]}")

conn.close()
print("\nГотово.")