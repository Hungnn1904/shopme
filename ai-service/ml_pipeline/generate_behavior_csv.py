"""
Bài A — Sinh dữ liệu hành vi người dùng (500 users × 8 events)
Output: ai-service/data/behavior_events_500_users.csv

Columns: user_id, product_id, action, timestamp

Usage:
  python ml_pipeline/generate_behavior_csv.py
"""
import csv, random, os
from datetime import datetime, timedelta

PRODUCT_IDS = [
    "laptop_1","laptop_2","laptop_3","laptop_4",
    "mobile_1","mobile_2","mobile_3","mobile_4",
    "tablet_1","tablet_2",
    "clothes_1","clothes_2","clothes_3",
    "shoes_1","shoes_2","shoes_3",
    "book_1","book_2","book_3",
    "beauty_1","beauty_2","beauty_3",
    "food_1","food_2",
    "furniture_1","furniture_2",
    "sport_1","sport_2",
]

ACTIONS   = ["view", "click", "add_to_cart", "purchase"]
# Realistic weights — most are views, few are purchases
ACTION_W  = [0.50, 0.25, 0.15, 0.10]
N_USERS   = 500
EVENTS_PER_USER = 8
BASE_DATE = datetime(2025, 1, 1)


def generate(output_path: str):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    random.seed(42)
    rows = []
    for uid in range(1, N_USERS + 1):
        ts = BASE_DATE + timedelta(days=random.randint(0, 364))
        # Each user has a preferred product segment
        pref_pool = random.sample(PRODUCT_IDS, k=min(6, len(PRODUCT_IDS)))
        all_pool  = PRODUCT_IDS
        for step in range(EVENTS_PER_USER):
            # 70% pick from preferred pool, 30% random
            pool   = pref_pool if random.random() < 0.7 else all_pool
            pid    = random.choice(pool)
            action = random.choices(ACTIONS, weights=ACTION_W)[0]
            ts    += timedelta(minutes=random.randint(1, 60))
            rows.append({
                "user_id":    uid,
                "product_id": pid,
                "action":     action,
                "timestamp":  ts.strftime("%Y-%m-%d %H:%M:%S"),
            })
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["user_id","product_id","action","timestamp"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"✅ Generated {len(rows)} events → {output_path}")
    print(f"   Users: {N_USERS}, Events/user: {EVENTS_PER_USER}")
    print(f"   Action distribution: {', '.join(a+':'+str(round(w*100))+'%' for a,w in zip(ACTIONS,ACTION_W))}")


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "..", "data", "behavior_events_500_users.csv")
    generate(os.path.abspath(out))
