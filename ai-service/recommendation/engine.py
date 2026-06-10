"""
Recommendation Engine — Hybrid model:
  1. LSTM (PyTorch)          — sequence prediction từ lịch sử user
  2. Knowledge Graph (Neo4j) — collaborative filtering qua đồ thị thật
  3. Collaborative Filter    — in-memory user-item matrix (fallback)
  4. FAISS Vector Search     — similarity theo embedding (RAG)

  Final score = w1*lstm + w2*neo4j_graph + w3*collab + w4*vector
"""
import os
import math
import random
import sys
from collections import defaultdict
from motor.motor_asyncio import AsyncIOMotorClient

# Add parent dir so we can import knowledge_graph, vector_store, lstm_model
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from knowledge_graph import Neo4jKnowledgeGraph
from vector_store import get_vector_store

# ── Product catalog ────────────────────────────────────────────────────────────
PRODUCT_CATALOG = [
    {"id": "laptop_1",    "service": "laptop",    "name": "MacBook Air M3",           "price": 28990000, "emoji": "💻", "tags": ["apple","premium","lightweight"]},
    {"id": "laptop_2",    "service": "laptop",    "name": "Dell XPS 15 OLED",         "price": 42000000, "emoji": "🖥️", "tags": ["dell","oled","professional"]},
    {"id": "laptop_3",    "service": "laptop",    "name": "ASUS ROG Zephyrus G14",    "price": 35500000, "emoji": "🎮", "tags": ["gaming","asus","portable"]},
    {"id": "laptop_4",    "service": "laptop",    "name": "HP Pavilion Gaming",       "price": 18500000, "emoji": "🎯", "tags": ["gaming","budget","hp"]},
    {"id": "mobile_1",   "service": "mobile",    "name": "iPhone 15 Pro Max",        "price": 33990000, "emoji": "📱", "tags": ["apple","premium","5g"]},
    {"id": "mobile_2",   "service": "mobile",    "name": "Samsung Galaxy S24 Ultra", "price": 31990000, "emoji": "📱", "tags": ["samsung","flagship","5g"]},
    {"id": "mobile_3",   "service": "mobile",    "name": "Xiaomi 14 Ultra",          "price": 21990000, "emoji": "📱", "tags": ["xiaomi","camera","5g"]},
    {"id": "mobile_4",   "service": "mobile",    "name": "Samsung Galaxy A55",       "price":  9490000, "emoji": "📱", "tags": ["samsung","midrange","5g"]},
    {"id": "clothes_1",  "service": "clothes",   "name": "Áo Khoác Bomber Y2K",      "price":   450000, "emoji": "🧥", "tags": ["streetwear","unisex","bomber"]},
    {"id": "clothes_2",  "service": "clothes",   "name": "Áo Phông Oversize",        "price":   250000, "emoji": "👕", "tags": ["casual","cotton","nam"]},
    {"id": "clothes_3",  "service": "clothes",   "name": "Váy Midi Hoa Nhí",         "price":   380000, "emoji": "👗", "tags": ["feminine","nu","midi"]},
    {"id": "shoes_1",    "service": "shoes",     "name": "Nike Air Force 1",         "price":  2650000, "emoji": "👟", "tags": ["nike","classic","lifestyle"]},
    {"id": "shoes_2",    "service": "shoes",     "name": "Adidas Ultraboost 23",     "price":  3990000, "emoji": "🏃", "tags": ["adidas","running","boost"]},
    {"id": "shoes_3",    "service": "shoes",     "name": "Converse Chuck Taylor",    "price":  1490000, "emoji": "👟", "tags": ["converse","canvas","classic"]},
    {"id": "book_1",     "service": "book",      "name": "Đắc Nhân Tâm",            "price":    86000, "emoji": "📖", "tags": ["kynangsong","bestseller","vietnamese"]},
    {"id": "book_2",     "service": "book",      "name": "Atomic Habits",            "price":   118000, "emoji": "🔥", "tags": ["habits","productivity","bestseller"]},
    {"id": "book_3",     "service": "book",      "name": "Clean Code",              "price":   245000, "emoji": "💻", "tags": ["programming","tech","software"]},
    {"id": "beauty_1",   "service": "beauty",    "name": "Son Môi Velvet Rouge",     "price":   380000, "emoji": "💄", "tags": ["lipstick","mac","makeup"]},
    {"id": "beauty_2",   "service": "beauty",    "name": "Kem Chống Nắng SPF50",     "price":   485000, "emoji": "🧴", "tags": ["sunscreen","skincare","spf"]},
    {"id": "beauty_3",   "service": "beauty",    "name": "Serum Vitamin C 20%",      "price":  1890000, "emoji": "✨", "tags": ["serum","vitamin_c","brightening"]},
    {"id": "food_1",     "service": "food",      "name": "Mì Hảo Hảo",             "price":     5000, "emoji": "🍜", "tags": ["noodle","instant","vietnamese"]},
    {"id": "food_2",     "service": "food",      "name": "Cà Phê Trung Nguyên",      "price":    85000, "emoji": "☕", "tags": ["coffee","vietnamese","premium"]},
    {"id": "furniture_1","service": "furniture", "name": "Ghế Công Thái Học",        "price":  4500000, "emoji": "🪑", "tags": ["ergonomic","office","chair"]},
    {"id": "furniture_2","service": "furniture", "name": "Bàn Làm Việc Gỗ",         "price":  2800000, "emoji": "🪵", "tags": ["desk","wood","office"]},
    {"id": "sport_1",    "service": "sport",     "name": "Vợt Cầu Lông Yonex",      "price":  3200000, "emoji": "🏸", "tags": ["badminton","yonex","pro"]},
    {"id": "sport_2",    "service": "sport",     "name": "Thảm Yoga TPE 6mm",        "price":   380000, "emoji": "🧘", "tags": ["yoga","fitness","indoor"]},
    {"id": "tablet_1",   "service": "tablet",    "name": "iPad Pro M4 11\"",         "price": 22990000, "emoji": "📱", "tags": ["apple","ipad","pro"]},
    {"id": "tablet_2",   "service": "tablet",    "name": "Samsung Galaxy Tab S9+",  "price": 19990000, "emoji": "📱", "tags": ["samsung","android","tablet"]},
]

CATALOG_BY_ID = {p["id"]: p for p in PRODUCT_CATALOG}

W_LSTM, W_NEO4J, W_COLLAB, W_VECTOR = 0.35, 0.30, 0.20, 0.15


class RecommendationEngine:
    def __init__(self):
        self.mongo_uri = os.environ.get("MONGO_URI", "mongodb://localhost:27017/shopme_ai")
        self.db = None
        self.user_item_matrix: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
        self.user_sequences:   dict[str, list[str]]        = defaultdict(list)
        self.graph  = Neo4jKnowledgeGraph()
        self.vector = get_vector_store()
        self._lstm  = None
        self._lstm_loaded = False

    def _get_lstm(self):
        if not self._lstm_loaded:
            self._lstm_loaded = True
            try:
                from lstm_model import LSTMInference
                lstm = LSTMInference()
                if lstm.load():
                    self._lstm = lstm
                    print("✅ LSTM model loaded for inference")
            except Exception as e:
                print(f"⚠️  LSTM inference unavailable: {e}")
        return self._lstm

    async def init(self):
        try:
            client = AsyncIOMotorClient(self.mongo_uri)
            self.db = client.get_default_database()
            await self._load_behaviors_from_mongo()
            print("✅ RecommendationEngine: MongoDB connected")
        except Exception as e:
            print(f"⚠️  MongoDB unavailable ({e}) — in-memory mode")
        await self.graph.connect()
        self._get_lstm()

    async def _load_behaviors_from_mongo(self):
        if not self.db:
            return
        try:
            async for doc in self.db.behaviors.find():
                uid = str(doc.get("user_id", "anon"))
                pid = doc.get("product_id", "")
                action = doc.get("action", "view")
                w = {"view": 1.0, "click": 2.0, "add_to_cart": 3.0, "purchase": 5.0}.get(action, 1.0)
                self.user_item_matrix[uid][pid] += w
                self.user_sequences[uid].append(pid)
        except Exception:
            pass

    async def log_behavior(self, user_id: str, product_id: str, service: str,
                           action: str, product_name: str = "",
                           product_price: float = 0, behavior_step: int = 0):
        w = {"view": 1.0, "click": 2.0, "add_to_cart": 3.0, "purchase": 5.0}.get(action, 1.0)
        self.user_item_matrix[user_id][product_id] += w
        seq = self.user_sequences[user_id]
        seq.append(product_id)
        if len(seq) > 50:
            seq.pop(0)
        if self.db:
            try:
                await self.db.behaviors.insert_one({
                    "user_id": user_id, "product_id": product_id,
                    "service": service, "action": action,
                    "behavior_step": behavior_step,
                })
            except Exception:
                pass
        # Enrich product info from catalog if not provided
        if not product_name:
            catalog_p = CATALOG_BY_ID.get(product_id)
            if catalog_p:
                product_name  = catalog_p["name"]
                product_price = catalog_p["price"]
        await self.graph.log_behavior(
            user_id, product_id, service, action,
            product_name=product_name,
            product_price=product_price,
            behavior_step=behavior_step,
        )

    # ── Score components ───────────────────────────────────────────────────────
    def _lstm_scores(self, user_id: str) -> dict[str, float]:
        lstm = self._get_lstm()
        seq = self.user_sequences.get(user_id, [])
        if lstm and seq:
            preds = lstm.predict(seq[-10:], top_k=15)
            return {pid: score for pid, score in preds}
        # Fallback: decay-weighted sequence
        scores: dict[str, float] = defaultdict(float)
        for i, pid in enumerate(seq):
            scores[pid] += math.exp(-(len(seq) - i - 1) * 0.3)
        return scores

    def _collab_scores(self, user_id: str) -> dict[str, float]:
        scores: dict[str, float] = defaultdict(float)
        own = self.user_item_matrix.get(user_id, {})
        for pid, w in own.items():
            scores[pid] += w
        for other_uid, other in self.user_item_matrix.items():
            if other_uid == user_id:
                continue
            shared = set(own) & set(other)
            if not shared:
                continue
            sim = len(shared) / (math.sqrt(len(own) + 1) * math.sqrt(len(other) + 1))
            for pid, w in other.items():
                if pid not in own:
                    scores[pid] += sim * w * 0.6
        return scores

    def _vector_scores(self, user_id: str) -> dict[str, float]:
        seq = self.user_sequences.get(user_id, [])
        if not seq:
            return {}
        tags = []
        for pid in seq[-5:]:
            p = CATALOG_BY_ID.get(pid)
            if p:
                tags.extend(p.get("tags", []))
                tags.append(p.get("service", ""))
        if not tags:
            return {}
        results = self.vector.search(" ".join(tags), top_k=10)
        return {r["id"]: r["vector_score"] for r in results}

    # ── Main ───────────────────────────────────────────────────────────────────
    async def recommend(
        self,
        user_id: str,
        limit: int = 8,
        category: str | None = None,
        exclude_ids: list[str] | None = None,
    ) -> list[dict]:
        neo4j_list   = await self.graph.recommend_for_user(user_id, limit=20)
        neo4j_scores = {pid: score for pid, score in neo4j_list}
        lstm_scores  = self._lstm_scores(user_id)
        collab_scores= self._collab_scores(user_id)
        vector_scores= self._vector_scores(user_id)

        def norm(d):
            if not d: return d
            mx = max(d.values()) or 1
            return {k: v/mx for k, v in d.items()}

        ln, nn, cn, vn = norm(lstm_scores), norm(neo4j_scores), norm(collab_scores), norm(vector_scores)

        results = []
        for pid in CATALOG_BY_ID:
            if exclude_ids and pid in exclude_ids:
                continue
            p = CATALOG_BY_ID[pid]
            if category and p["service"] != category:
                continue
            score = (W_LSTM*ln.get(pid,0) + W_NEO4J*nn.get(pid,0)
                     + W_COLLAB*cn.get(pid,0) + W_VECTOR*vn.get(pid,0)
                     + random.uniform(0, 0.05))
            reason = _pick_reason(pid, ln, nn, cn, vn)
            results.append((pid, score, reason))

        results.sort(key=lambda x: x[1], reverse=True)
        output = []
        for pid, score, reason in results[:limit]:
            item = CATALOG_BY_ID[pid].copy()
            item["score"]  = round(score, 4)
            item["reason"] = reason
            output.append(item)

        if len(output) < limit:
            output.extend(_popular_items(limit - len(output), [r["id"] for r in output]))
        return output

    async def similar(self, product_id: str, limit: int = 6) -> list[dict]:
        neo4j_ids = await self.graph.similar_products(product_id, limit=limit)
        results = []
        seen = {product_id}
        for nid in neo4j_ids:
            p = CATALOG_BY_ID.get(nid)
            if p and nid not in seen:
                results.append({**p, "reason": "Sản phẩm liên quan (Knowledge Graph)"})
                seen.add(nid)
        if len(results) < limit:
            p = CATALOG_BY_ID.get(product_id)
            if p:
                query = " ".join(p.get("tags", []) + [p.get("service", "")])
                for vr in self.vector.search(query, top_k=limit + 2):
                    if vr["id"] not in seen and len(results) < limit:
                        item = CATALOG_BY_ID.get(vr["id"])
                        if item:
                            results.append({**item, "reason": "Sản phẩm tương tự (Vector Search)"})
                            seen.add(vr["id"])
        return results


def _pick_reason(pid, ln, nn, cn, vn) -> str:
    scores = [
        (ln.get(pid,0), "Dựa trên lịch sử xem của bạn (LSTM)"),
        (nn.get(pid,0), "Người dùng tương tự cũng mua (Knowledge Graph)"),
        (cn.get(pid,0), "Phổ biến trong nhóm người dùng giống bạn"),
        (vn.get(pid,0), "Sản phẩm tương tự bạn đã xem (AI Vector)"),
    ]
    return max(scores, key=lambda x: x[0])[1]


def _popular_items(n, exclude):
    pool = [p for p in PRODUCT_CATALOG if p["id"] not in exclude]
    random.shuffle(pool)
    return [{**p, "score": 0.0, "reason": "Sản phẩm phổ biến"} for p in pool[:n]]
