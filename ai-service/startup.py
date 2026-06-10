"""
Startup hook — chạy sau khi Neo4j sẵn sàng:
  1. Nếu behavior CSV tồn tại → build KB_Graph vào Neo4j
  2. Đảm bảo SIMILAR edges được seed

Gọi từ main.py lifespan (qua asyncio.create_task để không block startup).
"""
import asyncio
import os
import csv
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from knowledge_graph import Neo4jKnowledgeGraph
from datetime import datetime


async def maybe_build_graph(graph: Neo4jKnowledgeGraph):
    """
    If behavior CSV exists and Neo4j is empty, auto-populate the graph.
    """
    if not graph.available:
        return

    csv_path = os.path.join(os.path.dirname(__file__), "data", "behavior_events_500_users.csv")
    if not os.path.exists(csv_path):
        print("ℹ️  Startup: no behavior CSV found — skipping auto graph build")
        return

    # Check if graph already has data
    stats = await graph.get_graph_stats()
    if stats.get("interaction_edges", 0) > 0:
        print(f"ℹ️  Startup: graph already populated ({stats['interaction_edges']} INTERACTED edges) — skipping")
        return

    print(f"🔨 Startup: auto-building graph from {csv_path}...")
    try:
        rows = []
        with open(csv_path, "r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))

        user_steps: dict[str, int] = {}
        batch_events: list[dict] = []

        for r in rows:
            uid = str(r["user_id"])
            pid = r["product_id"]
            act = r["action"]
            ts  = r.get("timestamp") or datetime.utcnow().isoformat()
            user_steps[uid] = user_steps.get(uid, 0) + 1
            step = user_steps[uid]
            batch_events.append({
                "user_id": uid,
                "product_id": pid,
                "service": pid.rsplit("_", 1)[0],
                "action": act,
                "behavior_step": step,
                "timestamp": ts,
            })

        await graph.log_behavior_batch(batch_events)

        final_stats = await graph.get_graph_stats()
        print(f"✅ Startup: graph built — {final_stats}")
    except Exception as e:
        print(f"⚠️  Startup: auto graph build failed: {e}")
