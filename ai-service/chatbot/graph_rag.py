"""
GraphRAGChatbot — Chatbot RAG dựa trên Knowledge Graph (Neo4j)
Ưu tiên truy vấn đồ thị tri thức; fallback sang Vector RAG khi graph không sẵn sàng.

Query types:
  graph_popularity       — top products by interaction weight
  graph_related_products — co-interaction based related products
  graph_user_based       — collaborative via graph
  graph_unavailable      — graph not ready → caller should fallback
"""
import os
import sys
import re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import httpx
from recommendation.engine import PRODUCT_CATALOG, CATALOG_BY_ID

OLLAMA_URL   = os.environ.get("OLLAMA_URL",   "http://host.docker.internal:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "phi3")

CATEGORY_KEYWORDS = {
    "laptop":    ["laptop","macbook","dell","asus","lenovo","máy tính","notebook","gaming pc","máy xách tay"],
    "mobile":    ["điện thoại","iphone","samsung","xiaomi","oppo","phone","mobile","smartphone"],
    "tablet":    ["tablet","ipad","máy tính bảng","galaxy tab"],
    "clothes":   ["áo","quần","váy","hoodie","thời trang","outfit","quần áo","dress"],
    "shoes":     ["giày","sneaker","dép","nike","adidas","converse","giày thể thao"],
    "book":      ["sách","book","đọc","tiểu thuyết","lập trình","novel"],
    "food":      ["đồ ăn","thực phẩm","mì","cà phê","coffee","snack","ăn"],
    "beauty":    ["mỹ phẩm","son","kem","serum","skincare","làm đẹp","chống nắng"],
    "furniture": ["nội thất","ghế","bàn","sofa","tủ","kệ","đồ gỗ"],
    "sport":     ["thể thao","sport","gym","yoga","bóng","vợt","fitness"],
}


class GraphRAGChatbot:
    def __init__(self, graph=None):
        self.graph = graph   # Neo4jKnowledgeGraph instance (injected)
        self.ready = False

    def set_graph(self, graph):
        self.graph = graph
        self.ready = graph is not None and graph.available

    # ── Detect intent from message ─────────────────────────────────────────────
    def _detect_categories(self, msg: str) -> list[str]:
        msg_lower = msg.lower()
        matched = []
        for svc, kws in CATEGORY_KEYWORDS.items():
            if any(kw in msg_lower for kw in kws):
                matched.append(svc)
        return matched

    def _detect_product_ref(self, msg: str) -> str | None:
        """Try to match a specific product name in catalog."""
        msg_lower = msg.lower()
        for p in PRODUCT_CATALOG:
            if p["name"].lower() in msg_lower:
                return p["id"]
        return None

    # ── Graph retrieval ────────────────────────────────────────────────────────
    async def _graph_products(self, msg: str, user_id: str = "anon") -> tuple[list[dict], str]:
        """
        Returns (products, query_type).
        query_type: graph_popularity | graph_related_products | graph_user_based | graph_unavailable
        """
        if not self.ready:
            return [], "graph_unavailable"

        # Case 1: user asks about a specific product → related via co-interaction
        ref_id = self._detect_product_ref(msg)
        if ref_id:
            related = await self.graph.get_related_products(ref_id, limit=8)
            if related:
                prods = [CATALOG_BY_ID[pid] for pid, _ in related if pid in CATALOG_BY_ID][:5]
                if prods:
                    return prods, "graph_related_products"

        # Case 2: user-specific recommendation
        if user_id != "anon":
            user_recs = await self.graph.recommend_for_user(user_id, limit=10)
            if user_recs:
                cats = self._detect_categories(msg)
                prods = []
                for pid, _ in user_recs:
                    p = CATALOG_BY_ID.get(pid)
                    if p:
                        if not cats or p["service"] in cats:
                            prods.append(p)
                if prods:
                    return prods[:5], "graph_user_based"

        # Case 3: popularity-based (category filtered if possible)
        popular = await self.graph.get_popular_products(limit=20)
        cats = self._detect_categories(msg)
        prods = []
        for pid, _ in popular:
            p = CATALOG_BY_ID.get(pid)
            if p:
                if not cats or p["service"] in cats:
                    prods.append(p)
        if prods:
            return prods[:5], "graph_popularity"

        # Case 4: graph has no data yet → return empty (caller falls back)
        return [], "graph_unavailable"

    # ── Format context ─────────────────────────────────────────────────────────
    def _format_context(self, products: list[dict]) -> str:
        lines = []
        for p in products:
            lines.append(
                f"- {p['emoji']} **{p['name']}** ({p['service']}) — "
                f"Giá: {p['price']:,.0f}đ | tags: {', '.join(p.get('tags',[]))}"
            )
        return "\n".join(lines)

    def _rule_based_reply(self, msg: str, products: list[dict], query_type: str) -> str:
        if not products:
            return "Xin lỗi, mình chưa tìm được sản phẩm phù hợp từ đồ thị tri thức. Bạn mô tả thêm nhu cầu nhé?"
        source = {
            "graph_popularity":       "sản phẩm được tương tác nhiều nhất",
            "graph_related_products": "sản phẩm liên quan (đồ thị hành vi)",
            "graph_user_based":       "gợi ý cá nhân hóa từ đồ thị",
        }.get(query_type, "đồ thị tri thức")
        lines = [f"Dựa trên {source}, mình gợi ý:"]
        for p in products[:3]:
            lines.append(f"• {p['emoji']} {p['name']} — {p['price']:,.0f}đ")
        lines.append("\nBạn muốn biết thêm về sản phẩm nào không?")
        return "\n".join(lines)

    # ── Main respond ───────────────────────────────────────────────────────────
    async def respond_to_query(self, message: str, user_id: str = "anon",
                                history: list[dict] | None = None) -> dict:
        history = history or []
        products, query_type = await self._graph_products(message, user_id)

        if query_type == "graph_unavailable":
            return {
                "response": "",
                "products": [],
                "query_type": "graph_unavailable",
            }

        # Try Ollama for natural language response
        reply = await self._ollama_generate(message, products, history, query_type)
        if not reply:
            reply = self._rule_based_reply(message, products, query_type)

        return {
            "response": reply,
            "products": products[:4],
            "query_type": query_type,
        }

    async def _ollama_generate(self, message: str, products: list[dict],
                                history: list[dict], query_type: str) -> str:
        context = self._format_context(products)
        source_label = {
            "graph_popularity":       "Knowledge Graph (popularity)",
            "graph_related_products": "Knowledge Graph (co-interaction)",
            "graph_user_based":       "Knowledge Graph (personalized)",
        }.get(query_type, "Knowledge Graph")

        system_prompt = f"""Bạn là trợ lý tư vấn mua sắm của ShopMe, sử dụng {source_label}.

Dữ liệu từ đồ thị tri thức:
{context}

Quy tắc:
- Trả lời tiếng Việt, thân thiện, ngắn gọn (tối đa 120 từ)
- Giới thiệu 2-3 sản phẩm từ danh sách trên, giải thích ngắn
- Không bịa thêm thông tin ngoài danh sách"""

        messages = []
        for turn in history[-4:]:
            messages.append({"role": turn.get("role","user"), "content": turn.get("content","")})
        messages.append({"role": "user", "content": message})

        try:
            async with httpx.AsyncClient(timeout=25) as client:
                resp = await client.post(
                    f"{OLLAMA_URL}/api/chat",
                    json={
                        "model": OLLAMA_MODEL,
                        "messages": [{"role":"system","content":system_prompt}] + messages,
                        "stream": False,
                    },
                )
                if resp.status_code == 200:
                    data = resp.json()
                    return data.get("message",{}).get("content","")
        except Exception as e:
            print(f"Ollama GraphRAG error: {e}")
        return ""
