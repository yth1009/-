from __future__ import annotations
import asyncio, os, sqlite3, time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from .provider import fetch_listings, ProviderNotConfigured

BASE = Path(__file__).resolve().parent.parent
load_dotenv(BASE / ".env")
DB_PATH = Path(os.getenv("DATABASE_PATH", "./data/coa_market.db"))
if not DB_PATH.is_absolute():
    DB_PATH = BASE / DB_PATH
POLL_SECONDS = max(60, int(os.getenv("POLL_INTERVAL_SECONDS", "60")))
stop_event = asyncio.Event()
collector_task: Optional[asyncio.Task] = None
state = {"configured": bool(os.getenv("MARKET_API_URL", "").strip()), "running": False,
         "last_attempt": None, "last_success": None, "last_count": 0, "last_error": None}

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS listings (
          id INTEGER PRIMARY KEY AUTOINCREMENT, item_id TEXT NOT NULL, name TEXT NOT NULL,
          category TEXT NOT NULL, price REAL NOT NULL, quantity INTEGER NOT NULL,
          currency TEXT NOT NULL, market_type TEXT NOT NULL, listed_at TEXT,
          observed_at INTEGER NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_listings_item_time ON listings(item_id, observed_at);
        CREATE INDEX IF NOT EXISTS idx_listings_time ON listings(observed_at);
        """)

async def collect_once():
    state["last_attempt"] = int(time.time())
    state["configured"] = bool(os.getenv("MARKET_API_URL", "").strip())
    try:
        rows = await fetch_listings()
        now = int(time.time())
        with connect() as db:
            db.executemany("""INSERT INTO listings
              (item_id,name,category,price,quantity,currency,market_type,listed_at,observed_at)
              VALUES (:item_id,:name,:category,:price,:quantity,:currency,:market_type,:listed_at,:observed_at)""",
              [{**r, "observed_at": now} for r in rows])
        state.update(running=True, last_success=now, last_count=len(rows), last_error=None)
        return {"count": len(rows), "observed_at": now}
    except ProviderNotConfigured as exc:
        state["last_error"] = str(exc)
        raise
    except Exception as exc:
        state["last_error"] = f"{type(exc).__name__}: {exc}"
        raise

async def collector_loop():
    state["running"] = True
    while not stop_event.is_set():
        try:
            await collect_once()
        except Exception:
            pass
        try:
            await asyncio.wait_for(stop_event.wait(), timeout=POLL_SECONDS)
        except asyncio.TimeoutError:
            continue
    state["running"] = False

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    global collector_task
    collector_task = asyncio.create_task(collector_loop())
    yield
    stop_event.set()
    if collector_task:
        await collector_task

app = FastAPI(title="CoA International Market Monitor", version="0.1.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=BASE / "app" / "static"), name="static")

@app.get("/")
def home():
    return FileResponse(BASE / "app" / "static" / "index.html")

@app.get("/health")
def health():
    return {"ok": True, "region": os.getenv("MARKET_REGION", "asia")}

@app.get("/api/status")
def status():
    return {"game": "Crystal of Atlan", "region": os.getenv("MARKET_REGION", "asia"),
            "poll_interval_seconds": POLL_SECONDS, **state}

@app.get("/api/items")
def items(q: str = "", category: str = "", limit: int = Query(500, ge=1, le=2000)):
    sql = """SELECT l.* FROM listings l JOIN
      (SELECT item_id, MAX(observed_at) t FROM listings GROUP BY item_id) x
      ON l.item_id=x.item_id AND l.observed_at=x.t WHERE 1=1"""
    args = []
    if q:
        sql += " AND l.name LIKE ?"; args.append(f"%{q}%")
    if category:
        sql += " AND l.category = ?"; args.append(category)
    sql += " ORDER BY l.name LIMIT ?"; args.append(limit)
    with connect() as db:
        rows = [dict(r) for r in db.execute(sql, args).fetchall()]
    return {"items": rows, "count": len(rows)}

@app.get("/api/history/{item_id}")
def history(item_id: str, limit: int = Query(500, ge=1, le=5000)):
    with connect() as db:
        rows = [dict(r) for r in db.execute(
            "SELECT price,quantity,currency,market_type,observed_at FROM listings WHERE item_id=? ORDER BY observed_at DESC LIMIT ?",
            (item_id, limit)).fetchall()]
    return {"item_id": item_id, "history": list(reversed(rows))}

@app.post("/api/collector/run")
async def run_collector():
    try:
        return await collect_once()
    except ProviderNotConfigured as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))
