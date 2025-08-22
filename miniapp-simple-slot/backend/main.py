import sqlite3, os, json, urllib.parse, random
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

DB_PATH = os.path.join(os.path.dirname(__file__), "data.db")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS players (user_id INTEGER PRIMARY KEY, points INTEGER DEFAULT 100)")
    return conn

def get_or_create(conn, user_id: int):
    cur = conn.execute("SELECT points FROM players WHERE user_id=?", (user_id,))
    row = cur.fetchone()
    if row is None:
        conn.execute("INSERT INTO players(user_id, points) VALUES(?, ?)", (user_id, 100))
        conn.commit()
        return 100
    return row[0]

def set_points(conn, user_id: int, points: int):
    conn.execute("INSERT INTO players(user_id, points) VALUES(?, ?) ON CONFLICT(user_id) DO UPDATE SET points=excluded.points", (user_id, points))
    conn.commit()

def parse_init_data(init_data: str | None) -> int:
    # For local testing: if no initData, use user_id=1
    if not init_data:
        return 1
    try:
        data = dict(urllib.parse.parse_qsl(init_data, keep_blank_values=True))
        user = json.loads(data.get("user", "{}"))
        return int(user.get("id", 1))
    except Exception:
        return 1

class Body(BaseModel):
    initData: str | None = None

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SYMBOLS = ["🍒","🍋","⭐","💎","7️⃣","🍇","🔔"]
SPIN_COST = 10
REWARDS = {"🍒":30, "🍋":40, "⭐":60, "💎":120, "7️⃣":300, "🍇":50, "🔔":80}

@app.post("/api/state")
def state(body: Body):
    user_id = parse_init_data(body.initData)
    conn = db()
    try:
        pts = get_or_create(conn, user_id)
        return {"points": pts}
    finally:
        conn.close()

@app.post("/api/spin")
def spin(body: Body):
    user_id = parse_init_data(body.initData)
    conn = db()
    try:
        pts = get_or_create(conn, user_id)
        if pts < SPIN_COST:
            raise HTTPException(400, "Poin tidak cukup. Gunakan tombol Refill Demo atau tambahkan Stars nanti.")
        pts -= SPIN_COST
        reels = [random.choice(SYMBOLS) for _ in range(3)]
        win = 0
        if reels[0] == reels[1] == reels[2]:
            win = REWARDS.get(reels[0], 0)
            pts += win
        set_points(conn, user_id, pts)
        return {"reels": reels, "win": win, "points": pts, "message": "Jackpot!" if win>0 else "Coba lagi!"}
    finally:
        conn.close()

@app.post("/api/refill_demo")
def refill_demo(body: Body):
    user_id = parse_init_data(body.initData)
    conn = db()
    try:
        pts = get_or_create(conn, user_id) + 50
        set_points(conn, user_id, pts)
        return {"ok": True, "points": pts}
    finally:
        conn.close()

@app.get("/")
def root():
    return {"ok": True, "msg": "Mini Slots simple backend running"}
