"""
Bài B — Build Knowledge Graph vào Neo4j từ behavior CSV

Schema KB_Graph:
  Nodes: User, Product, Interaction, Category, ActionType
  Rels:  PERFORMED, ON_PRODUCT, HAS_ACTION, IN_CATEGORY, INTERACTED, NEXT, SIMILAR

Usage:
  python ml_pipeline/build_neo4j_graph.py \
      --input data/behavior_events_500_users.csv \
      --uri bolt://localhost:7687 \
      --user neo4j --password shopme123

Evidence outputs (auto):
  ml_pipeline/evidence/neo4j_preview_20_rows.csv
  ml_pipeline/evidence/neo4j_graph_stats.json
  ml_pipeline/evidence/neo4j_sample_queries.txt
"""
import argparse, csv, json, os, uuid
from datetime import datetime
from neo4j import GraphDatabase

PRODUCT_CATEGORIES = {
    "laptop":"Electronics","mobile":"Electronics","tablet":"Electronics",
    "clothes":"Fashion","shoes":"Fashion",
    "book":"Books","food":"Food","beauty":"Beauty",
    "furniture":"Furniture","sport":"Sports",
}
ACTION_WEIGHT = {"view":1,"click":2,"add_to_cart":3,"purchase":5}


def get_category(product_id: str) -> str:
    svc = product_id.rsplit("_",1)[0]
    return PRODUCT_CATEGORIES.get(svc, "General")


def build_graph(uri, user, password, database, csv_path, evidence_dir):
    driver = GraphDatabase.driver(uri, auth=(user, password))
    with driver.session(database=database) as s:
        # ── 1. Clear old data ─────────────────────────────────────────────
        print("🗑️  Clearing old graph data...")
        s.run("MATCH (n) DETACH DELETE n")

        # ── 2. Constraints ────────────────────────────────────────────────
        print("🔒 Creating constraints...")
        for cql in [
            "CREATE CONSTRAINT user_uid IF NOT EXISTS FOR (u:User) REQUIRE u.user_id IS UNIQUE",
            "CREATE CONSTRAINT product_pid IF NOT EXISTS FOR (p:Product) REQUIRE p.product_id IS UNIQUE",
            "CREATE CONSTRAINT cat_nm IF NOT EXISTS FOR (c:Category) REQUIRE c.name IS UNIQUE",
            "CREATE CONSTRAINT act_nm IF NOT EXISTS FOR (a:ActionType) REQUIRE a.name IS UNIQUE",
            "CREATE CONSTRAINT iid IF NOT EXISTS FOR (i:Interaction) REQUIRE i.interaction_id IS UNIQUE",
        ]:
            try: s.run(cql)
            except: pass

        # ── 3. Seed Category + ActionType ─────────────────────────────────
        for cat in set(PRODUCT_CATEGORIES.values()):
            s.run("MERGE (c:Category {name:$n})", n=cat)
        for act in ["view","click","add_to_cart","purchase"]:
            s.run("MERGE (a:ActionType {name:$n})", n=act)

        # ── 4. Load CSV ───────────────────────────────────────────────────
        print(f"📂 Loading CSV: {csv_path}")
        rows = []
        with open(csv_path, "r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        print(f"   Rows loaded: {len(rows)}")

        # ── 5. Upsert User + Product nodes ────────────────────────────────
        print("🔷 Upserting User + Product nodes...")
        users = {r["user_id"] for r in rows}
        products = {r["product_id"] for r in rows}
        for uid in users:
            s.run("MERGE (u:User {user_id:$uid})", uid=uid)
        for pid in products:
            cat = get_category(pid)
            svc = pid.rsplit("_",1)[0]
            s.run("""
                MERGE (p:Product {product_id:$pid})
                SET p.category=$cat, p.service=$svc
                MERGE (c:Category {name:$cat})
                MERGE (p)-[:IN_CATEGORY]->(c)
            """, pid=pid, cat=cat, svc=svc)

        # ── 6. Create Interaction nodes + all edges ───────────────────────
        print("🔶 Creating Interaction nodes + edges...")
        # Group by user to build NEXT edges
        user_interactions: dict[str, list[str]] = {}
        for r in rows:
            uid = r["user_id"]
            pid = r["product_id"]
            act = r["action"]
            ts  = r.get("timestamp", datetime.utcnow().isoformat())
            step = len(user_interactions.get(uid, [])) + 1
            iid = str(uuid.uuid4())
            w   = ACTION_WEIGHT.get(act, 1)

            # Interaction node
            s.run("""
                CREATE (i:Interaction {interaction_id:$iid, timestamp:$ts, behavior_step:$step})
                WITH i
                MATCH (u:User {user_id:$uid})
                MATCH (p:Product {product_id:$pid})
                MATCH (a:ActionType {name:$act})
                CREATE (u)-[:PERFORMED]->(i)
                CREATE (i)-[:ON_PRODUCT]->(p)
                CREATE (i)-[:HAS_ACTION]->(a)
            """, iid=iid, ts=ts, step=step, uid=uid, pid=pid, act=act)

            # INTERACTED shortcut
            s.run("""
                MATCH (u:User {user_id:$uid})
                MATCH (p:Product {product_id:$pid})
                MERGE (u)-[r:INTERACTED {action:$act}]->(p)
                ON CREATE SET r.timestamp=$ts, r.behavior_step=$step, r.weight=$w, r.count=1
                ON MATCH  SET r.weight=r.weight+$w, r.count=r.count+1, r.timestamp=$ts
            """, uid=uid, pid=pid, act=act, ts=ts, step=step, w=w)

            # NEXT edge
            if uid in user_interactions and user_interactions[uid]:
                prev_iid = user_interactions[uid][-1]
                s.run("""
                    MATCH (prev:Interaction {interaction_id:$prev})
                    MATCH (cur:Interaction  {interaction_id:$cur})
                    MERGE (prev)-[:NEXT {user_id:$uid, from_step:prev.behavior_step, to_step:$step}]->(cur)
                """, prev=prev_iid, cur=iid, uid=uid, step=step)

            user_interactions.setdefault(uid, []).append(iid)

        # ── 7. Export evidence ────────────────────────────────────────────
        os.makedirs(evidence_dir, exist_ok=True)

        # 7a. Preview 20 rows
        res   = s.run("MATCH (u:User)-[r:INTERACTED]->(p:Product) RETURN u.user_id AS user_id, p.product_id AS product_id, r.action AS action, r.behavior_step AS step, r.weight AS weight LIMIT 20")
        preview = [dict(rec) for rec in res]
        preview_path = os.path.join(evidence_dir, "neo4j_preview_20_rows.csv")
        with open(preview_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["user_id","product_id","action","step","weight"])
            writer.writeheader()
            writer.writerows(preview)
        print(f"✅ Evidence: {preview_path}")

        # 7b. Graph stats JSON
        stats = {}
        for label in ["User","Product","Interaction","Category","ActionType"]:
            r = s.run(f"MATCH (n:{label}) RETURN count(n) AS cnt").single()
            stats[label.lower()+"_count"] = r["cnt"] if r else 0
        r = s.run("MATCH ()-[r:INTERACTED]->() RETURN count(r) AS cnt").single()
        stats["interaction_edges"] = r["cnt"] if r else 0
        r = s.run("MATCH ()-[r:NEXT]->()     RETURN count(r) AS cnt").single()
        stats["next_edges"] = r["cnt"] if r else 0
        stats_path = os.path.join(evidence_dir, "neo4j_graph_stats.json")
        with open(stats_path, "w") as f:
            json.dump(stats, f, indent=2)
        print(f"✅ Evidence: {stats_path}")
        print(f"   Stats: {json.dumps(stats, indent=2)}")

        # 7c. Sample queries
        queries_path = os.path.join(evidence_dir, "neo4j_sample_queries.txt")
        with open(queries_path, "w", encoding="utf-8") as f:
            f.write("-- Sample Cypher Queries for Neo4j Browser\n\n")
            f.write("-- 1. Top 10 sản phẩm được tương tác nhiều nhất\n")
            f.write("MATCH (p:Product)<-[r:INTERACTED]-() WITH p.product_id AS pid, sum(r.weight) AS w ORDER BY w DESC RETURN pid, w LIMIT 10;\n\n")
            f.write("-- 2. Gợi ý collaborative filtering cho user 1\n")
            f.write("MATCH (u:User {user_id:'1'})-[:INTERACTED]->(p:Product)<-[:INTERACTED]-(other:User)-[r:INTERACTED]->(rec:Product) WHERE NOT EXISTS {MATCH (u)-[:INTERACTED]->(rec)} WITH rec.product_id AS pid, sum(r.weight) AS score ORDER BY score DESC RETURN pid, score LIMIT 10;\n\n")
            f.write("-- 3. Chuỗi NEXT events của user 1\n")
            f.write("MATCH path=(u:User {user_id:'1'})-[:PERFORMED]->(i1:Interaction)-[:NEXT*1..5]->(i2:Interaction) RETURN path LIMIT 5;\n\n")
            f.write("-- 4. Phân bố Category\n")
            f.write("MATCH (c:Category)<-[:IN_CATEGORY]-(p:Product)<-[r:INTERACTED]-() RETURN c.name AS category, count(DISTINCT p) AS products, count(r) AS interactions ORDER BY interactions DESC;\n\n")
            f.write("-- 5. Graph stats\n")
            f.write("MATCH (n) RETURN labels(n)[0] AS label, count(n) AS count;\n")
        print(f"✅ Evidence: {queries_path}")

    driver.close()
    print("\n🎉 KB_Graph build complete!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build Neo4j KB_Graph from behavior CSV")
    parser.add_argument("--input",    default="data/behavior_events_500_users.csv")
    parser.add_argument("--uri",      default="bolt://localhost:7687")
    parser.add_argument("--user",     default="neo4j")
    parser.add_argument("--password", default="shopme123")
    parser.add_argument("--database", default="neo4j")
    parser.add_argument("--evidence-dir", default="ml_pipeline/evidence")
    args = parser.parse_args()

    # Resolve relative to this script's parent dir
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    csv_path     = os.path.join(base, args.input)
    evidence_dir = os.path.join(base, args.evidence_dir)

    build_graph(args.uri, args.user, args.password, args.database, csv_path, evidence_dir)
