"""
Neo4j Knowledge Graph — KB_Graph schema theo chuẩn kiemtra01

Nodes:
  User         {user_id, segment}
  Product      {product_id, name, category, price, service, emoji}
  Interaction  {interaction_id, timestamp, behavior_step}
  Category     {name}
  ActionType   {name}

Relationships:
  (User)-[:PERFORMED]->(Interaction)
  (Interaction)-[:ON_PRODUCT]->(Product)
  (Interaction)-[:HAS_ACTION]->(ActionType)
  (Product)-[:IN_CATEGORY]->(Category)
  (User)-[:INTERACTED {timestamp, behavior_step, action, weight}]->(Product)
  (Interaction)-[:NEXT {user_id, from_step, to_step}]->(Interaction)
  (Product)-[:SIMILAR]->(Product)
"""
import os
import uuid
from datetime import datetime
from typing import Optional
from neo4j import AsyncGraphDatabase, AsyncDriver

NEO4J_URI      = os.environ.get("NEO4J_URI",      "neo4j://db-neo4j:7687")
NEO4J_USERNAME = os.environ.get("NEO4J_USERNAME",  "neo4j")
NEO4J_PASSWORD = os.environ.get("NEO4J_PASSWORD",  "shopme123")
NEO4J_DATABASE = os.environ.get("NEO4J_DATABASE",  "neo4j")

ACTION_REL  = {"view":"VIEW","click":"CLICK","add_to_cart":"ADD_TO_CART","purchase":"BUY"}
REL_WEIGHT  = {"VIEW":1,"CLICK":2,"ADD_TO_CART":3,"BUY":5}

PRODUCT_CATEGORIES = {
    "laptop":"Electronics","mobile":"Electronics","tablet":"Electronics",
    "clothes":"Fashion","shoes":"Fashion",
    "book":"Books","food":"Food","beauty":"Beauty",
    "furniture":"Furniture","sport":"Sports",
}

SIMILAR_PAIRS = [
    ("laptop_1","laptop_2"),("laptop_1","laptop_4"),("laptop_1","mobile_1"),
    ("laptop_1","tablet_1"),("laptop_2","laptop_3"),("laptop_2","furniture_1"),
    ("laptop_3","laptop_4"),("laptop_4","book_3"),
    ("mobile_1","mobile_2"),("mobile_1","tablet_1"),("mobile_2","mobile_3"),
    ("mobile_3","mobile_4"),("mobile_4","clothes_2"),
    ("clothes_1","clothes_2"),("clothes_1","shoes_1"),("clothes_2","clothes_3"),
    ("clothes_3","beauty_1"),("shoes_1","shoes_2"),("shoes_1","shoes_3"),
    ("shoes_2","sport_2"),("book_1","book_2"),("book_2","book_3"),
    ("beauty_1","beauty_2"),("beauty_2","beauty_3"),
    ("furniture_1","furniture_2"),("furniture_1","laptop_1"),
    ("sport_1","sport_2"),("tablet_1","tablet_2"),("tablet_1","mobile_1"),
    ("food_1","food_2"),
]


class Neo4jKnowledgeGraph:
    def __init__(self):
        self.driver: Optional[AsyncDriver] = None
        self.available = False

    async def connect(self):
        try:
            self.driver = AsyncGraphDatabase.driver(
                NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD),
            )
            await self.driver.verify_connectivity()
            self.available = True
            print(f"✅ Neo4j connected: {NEO4J_URI}")
            await self._create_constraints()
            await self._seed_base_nodes()
            await self._seed_similar_edges()
        except Exception as e:
            print(f"⚠️  Neo4j unavailable ({e}) — graph features disabled")
            self.available = False

    async def close(self):
        if self.driver:
            await self.driver.close()

    async def _create_constraints(self):
        stmts = [
            "CREATE CONSTRAINT user_uid IF NOT EXISTS FOR (u:User) REQUIRE u.user_id IS UNIQUE",
            "CREATE CONSTRAINT product_pid IF NOT EXISTS FOR (p:Product) REQUIRE p.product_id IS UNIQUE",
            "CREATE CONSTRAINT category_nm IF NOT EXISTS FOR (c:Category) REQUIRE c.name IS UNIQUE",
            "CREATE CONSTRAINT action_nm IF NOT EXISTS FOR (a:ActionType) REQUIRE a.name IS UNIQUE",
            "CREATE CONSTRAINT interaction_iid IF NOT EXISTS FOR (i:Interaction) REQUIRE i.interaction_id IS UNIQUE",
        ]
        async with self.driver.session(database=NEO4J_DATABASE) as s:
            for stmt in stmts:
                try:
                    await s.run(stmt)
                except Exception:
                    pass

    async def _seed_base_nodes(self):
        cats    = list(set(PRODUCT_CATEGORIES.values()))
        actions = ["view","click","add_to_cart","purchase"]
        async with self.driver.session(database=NEO4J_DATABASE) as s:
            for c in cats:
                await s.run("MERGE (c:Category {name:$n})", n=c)
            for a in actions:
                await s.run("MERGE (a:ActionType {name:$n})", n=a)
        print("✅ Neo4j: seeded Category + ActionType nodes")

    async def _seed_similar_edges(self):
        async with self.driver.session(database=NEO4J_DATABASE) as s:
            for a, b in SIMILAR_PAIRS:
                sa = a.rsplit("_",1)[0]
                sb = b.rsplit("_",1)[0]
                ca = PRODUCT_CATEGORIES.get(sa,"General")
                cb = PRODUCT_CATEGORIES.get(sb,"General")
                await s.run("""
                    MERGE (a:Product {product_id:$a}) SET a.service=$sa
                    MERGE (b:Product {product_id:$b}) SET b.service=$sb
                    MERGE (ca:Category {name:$ca})
                    MERGE (cb:Category {name:$cb})
                    MERGE (a)-[:IN_CATEGORY]->(ca)
                    MERGE (b)-[:IN_CATEGORY]->(cb)
                    MERGE (a)-[:SIMILAR]->(b)
                    MERGE (b)-[:SIMILAR]->(a)
                """, a=a, b=b, sa=sa, sb=sb, ca=ca, cb=cb)
        print(f"✅ Neo4j: seeded {len(SIMILAR_PAIRS)} SIMILAR pairs")

    # ── Write behavior ─────────────────────────────────────────────────────────
    async def log_behavior(self, user_id:str, product_id:str, service:str,
                           action:str, product_name:str="", product_price:float=0,
                           behavior_step:int=0, timestamp:str=""):
        if not self.available:
            return
        weight    = REL_WEIGHT.get(ACTION_REL.get(action,"VIEW"), 1)
        timestamp = timestamp or datetime.utcnow().isoformat()
        iid       = str(uuid.uuid4())
        category  = PRODUCT_CATEGORIES.get(service, "General")
        try:
            async with self.driver.session(database=NEO4J_DATABASE) as s:
                # Upsert User, Product, Category, ActionType
                await s.run("""
                    MERGE (u:User {user_id:$uid})
                    ON CREATE SET u.segment='new'
                    MERGE (p:Product {product_id:$pid})
                    ON CREATE SET p.name=$pname, p.service=$svc,
                                  p.price=$price, p.category=$cat
                    MERGE (cat:Category {name:$cat})
                    MERGE (act:ActionType {name:$action})
                    MERGE (p)-[:IN_CATEGORY]->(cat)
                """, uid=str(user_id), pid=product_id,
                    pname=product_name or product_id,
                    svc=service, price=product_price,
                    cat=category, action=action)

                # Create Interaction node + connect
                await s.run("""
                    CREATE (i:Interaction {
                        interaction_id:$iid, timestamp:$ts, behavior_step:$step
                    })
                    WITH i
                    MATCH (u:User {user_id:$uid})
                    MATCH (p:Product {product_id:$pid})
                    MATCH (act:ActionType {name:$action})
                    CREATE (u)-[:PERFORMED]->(i)
                    CREATE (i)-[:ON_PRODUCT]->(p)
                    CREATE (i)-[:HAS_ACTION]->(act)
                """, iid=iid, ts=timestamp, step=behavior_step,
                    uid=str(user_id), pid=product_id, action=action)

                # INTERACTED shortcut edge
                await s.run("""
                    MATCH (u:User {user_id:$uid})
                    MATCH (p:Product {product_id:$pid})
                    MERGE (u)-[r:INTERACTED {action:$action}]->(p)
                    ON CREATE SET r.timestamp=$ts, r.behavior_step=$step,
                                  r.weight=$w, r.count=1
                    ON MATCH  SET r.weight=r.weight+$w, r.count=r.count+1,
                                  r.timestamp=$ts
                """, uid=str(user_id), pid=product_id,
                    action=action, ts=timestamp, step=behavior_step, w=weight)

                # NEXT edge (link to previous interaction of same user)
                await s.run("""
                    MATCH (u:User {user_id:$uid})-[:PERFORMED]->(prev:Interaction)
                    WHERE prev.interaction_id <> $iid
                    WITH prev ORDER BY prev.behavior_step DESC LIMIT 1
                    MATCH (cur:Interaction {interaction_id:$iid})
                    MERGE (prev)-[:NEXT {user_id:$uid,
                                        from_step:prev.behavior_step,
                                        to_step:$step}]->(cur)
                """, uid=str(user_id), iid=iid, step=behavior_step)
        except Exception as e:
            print(f"Neo4j write error: {e}")

    async def log_behavior_batch(self, events: list[dict]) -> None:
        if not self.available or not events:
            return

        normalized_events = []
        next_pairs = []
        last_by_user: dict[str, dict[str, str | int]] = {}

        for row in events:
            uid = str(row.get("user_id", "anon"))
            pid = str(row.get("product_id", ""))
            if not pid:
                continue

            service = str(row.get("service") or pid.rsplit("_", 1)[0])
            action = str(row.get("action", "view"))
            behavior_step = int(row.get("behavior_step") or 0)
            timestamp = str(row.get("timestamp") or datetime.utcnow().isoformat())
            product_name = str(row.get("product_name") or row.get("name") or pid)
            product_price = float(row.get("product_price") or row.get("price") or 0)
            category = str(row.get("category") or PRODUCT_CATEGORIES.get(service, "General"))
            interaction_id = str(row.get("interaction_id") or uuid.uuid4())

            normalized_events.append({
                "user_id": uid,
                "product_id": pid,
                "service": service,
                "action": action,
                "behavior_step": behavior_step,
                "timestamp": timestamp,
                "product_name": product_name,
                "product_price": product_price,
                "category": category,
                "interaction_id": interaction_id,
            })

            prev = last_by_user.get(uid)
            if prev:
                next_pairs.append({
                    "user_id": uid,
                    "from_id": prev["interaction_id"],
                    "to_id": interaction_id,
                    "from_step": prev["behavior_step"],
                    "to_step": behavior_step,
                })
            last_by_user[uid] = {
                "interaction_id": interaction_id,
                "behavior_step": behavior_step,
            }

        if not normalized_events:
            return

        async with self.driver.session(database=NEO4J_DATABASE) as s:
            result = await s.run("""
                UNWIND $events AS row
                MERGE (u:User {user_id: row.user_id})
                ON CREATE SET u.segment = 'new'
                MERGE (p:Product {product_id: row.product_id})
                SET p.name = coalesce(p.name, row.product_name, row.product_id),
                    p.service = coalesce(p.service, row.service),
                    p.price = CASE
                        WHEN p.price IS NULL OR p.price = 0 THEN row.product_price
                        ELSE p.price
                    END,
                    p.category = coalesce(p.category, row.category),
                    p.emoji = coalesce(p.emoji, '')
                MERGE (cat:Category {name: row.category})
                MERGE (act:ActionType {name: row.action})
                MERGE (p)-[:IN_CATEGORY]->(cat)
                MERGE (i:Interaction {interaction_id: row.interaction_id})
                ON CREATE SET i.timestamp = row.timestamp,
                              i.behavior_step = row.behavior_step
                MERGE (u)-[:PERFORMED]->(i)
                MERGE (i)-[:ON_PRODUCT]->(p)
                MERGE (i)-[:HAS_ACTION]->(act)
                MERGE (u)-[r:INTERACTED {action: row.action}]->(p)
                ON CREATE SET r.timestamp = row.timestamp,
                              r.behavior_step = row.behavior_step,
                              r.weight = CASE
                                  WHEN row.action = 'click' THEN 2
                                  WHEN row.action = 'add_to_cart' THEN 3
                                  WHEN row.action = 'purchase' THEN 5
                                  ELSE 1
                              END,
                              r.count = 1
                ON MATCH SET r.timestamp = row.timestamp,
                             r.behavior_step = row.behavior_step,
                             r.weight = r.weight + CASE
                                 WHEN row.action = 'click' THEN 2
                                 WHEN row.action = 'add_to_cart' THEN 3
                                 WHEN row.action = 'purchase' THEN 5
                                 ELSE 1
                             END,
                             r.count = coalesce(r.count, 0) + 1
            """, events=normalized_events)
            await result.consume()

            if next_pairs:
                result = await s.run("""
                    UNWIND $pairs AS pair
                    MATCH (prev:Interaction {interaction_id: pair.from_id})
                    MATCH (cur:Interaction {interaction_id: pair.to_id})
                    MERGE (prev)-[r:NEXT {user_id: pair.user_id,
                                          from_step: pair.from_step,
                                          to_step: pair.to_step}]->(cur)
                """, pairs=next_pairs)
                await result.consume()

    # ── Read ───────────────────────────────────────────────────────────────────
    async def recommend_for_user(self, user_id:str, limit:int=10) -> list[tuple[str,float]]:
        if not self.available:
            return []
        try:
            async with self.driver.session(database=NEO4J_DATABASE) as s:
                r = await s.run("""
                    MATCH (u:User {user_id:$uid})-[r1:INTERACTED]->(p:Product)
                          <-[r2:INTERACTED]-(other:User)
                    WHERE other.user_id <> $uid
                    WITH other, count(p) AS shared ORDER BY shared DESC LIMIT 20
                    MATCH (other)-[r3:INTERACTED]->(rec:Product)
                    WHERE NOT EXISTS {
                        MATCH (u:User {user_id:$uid})-[:INTERACTED]->(rec)
                    }
                    WITH rec.product_id AS pid, sum(r3.weight*shared) AS score
                    ORDER BY score DESC
                    RETURN pid, score LIMIT $lim
                """, uid=str(user_id), lim=limit)
                return [(rec["pid"], float(rec["score"])) async for rec in r]
        except Exception as e:
            print(f"Neo4j recommend error: {e}")
            return []

    async def get_popular_products(self, limit:int=10) -> list[tuple[str,float]]:
        if not self.available:
            return []
        try:
            async with self.driver.session(database=NEO4J_DATABASE) as s:
                r = await s.run("""
                    MATCH (p:Product)<-[r:INTERACTED]-()
                    WITH p.product_id AS pid, sum(r.weight) AS w
                    ORDER BY w DESC RETURN pid, w LIMIT $lim
                """, lim=limit)
                return [(rec["pid"], float(rec["w"])) async for rec in r]
        except Exception as e:
            print(f"Neo4j popular error: {e}")
            return []

    async def get_related_products(self, product_id:str, limit:int=10) -> list[tuple[str,float]]:
        if not self.available:
            return []
        try:
            async with self.driver.session(database=NEO4J_DATABASE) as s:
                r = await s.run("""
                    MATCH (p:Product {product_id:$pid})<-[:INTERACTED]-(u:User)
                          -[r:INTERACTED]->(other:Product)
                    WHERE other.product_id <> $pid
                    WITH other.product_id AS rpid, sum(r.weight) AS score
                    ORDER BY score DESC RETURN rpid AS pid, score LIMIT $lim
                """, pid=product_id, lim=limit)
                return [(rec["pid"], float(rec["score"])) async for rec in r]
        except Exception as e:
            print(f"Neo4j related error: {e}")
            return []

    async def similar_products(self, product_id:str, limit:int=6) -> list[str]:
        if not self.available:
            return []
        try:
            async with self.driver.session(database=NEO4J_DATABASE) as s:
                r = await s.run("""
                    MATCH (p:Product {product_id:$pid})-[:SIMILAR]->(rec:Product)
                    RETURN rec.product_id AS pid LIMIT $lim
                """, pid=product_id, lim=limit)
                return [rec["pid"] async for rec in r]
        except Exception as e:
            print(f"Neo4j similar error: {e}")
            return []

    async def user_history(self, user_id:str) -> list[str]:
        if not self.available:
            return []
        try:
            async with self.driver.session(database=NEO4J_DATABASE) as s:
                r = await s.run("""
                    MATCH (u:User {user_id:$uid})-[r:INTERACTED]->(p:Product)
                    WITH p.product_id AS pid, sum(r.weight) AS w
                    ORDER BY w DESC RETURN pid LIMIT 50
                """, uid=str(user_id))
                return [rec["pid"] async for rec in r]
        except Exception as e:
            print(f"Neo4j history error: {e}")
            return []

    async def get_graph_stats(self) -> dict:
        if not self.available:
            return {"available": False}
        try:
            stats = {"available": True}
            async with self.driver.session(database=NEO4J_DATABASE) as s:
                for label in ["User","Product","Interaction","Category","ActionType"]:
                    r  = await s.run(f"MATCH (n:{label}) RETURN count(n) AS cnt")
                    rec = await r.single()
                    stats[label.lower()+"_count"] = rec["cnt"] if rec else 0
                r   = await s.run("MATCH ()-[r:INTERACTED]->() RETURN count(r) AS cnt")
                rec = await r.single()
                stats["interaction_edges"] = rec["cnt"] if rec else 0
                r   = await s.run("MATCH ()-[r:SIMILAR]->() RETURN count(r) AS cnt")
                rec = await r.single()
                stats["similar_edges"] = rec["cnt"] if rec else 0
                r   = await s.run("MATCH ()-[r:NEXT]->() RETURN count(r) AS cnt")
                rec = await r.single()
                stats["next_edges"] = rec["cnt"] if rec else 0
            return stats
        except Exception as e:
            return {"available": False, "error": str(e)}
