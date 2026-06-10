"""
Chatbot Advisor — RAG pipeline:
  1. FAISS Vector Search  — tìm sản phẩm liên quan theo semantic similarity
  2. Keyword filter       — lọc thêm theo category/price
  3. Ollama LLM           — sinh câu trả lời tự nhiên
  Fallback: rule-based nếu Ollama không có
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import httpx
from recommendation.engine import PRODUCT_CATALOG, CATALOG_BY_ID
from vector_store import get_vector_store

OLLAMA_URL   = os.environ.get("OLLAMA_URL",   "http://host.docker.internal:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3")

PRICE_PATTERNS = [
    (r"dưới\s*([\d,.]+)\s*triệu", "max", 1_000_000),
    (r"dưới\s*([\d,.]+)k",        "max", 1_000),
    (r"trên\s*([\d,.]+)\s*triệu", "min", 1_000_000),
    (r"khoảng\s*([\d,.]+)\s*triệu","around", 1_000_000),
    (r"giá\s*rẻ|budget|rẻ",       "cheap",   1),
    (r"cao cấp|premium|luxury",    "premium", 1),
]

CATEGORY_KEYWORDS = {
    "laptop":    ["laptop","macbook","dell","asus","lenovo","máy tính","notebook","gaming pc"],
    "mobile":    ["điện thoại","iphone","samsung","xiaomi","oppo","phone","mobile"],
    "tablet":    ["tablet","ipad","máy tính bảng"],
    "clothes":   ["áo","quần","váy","hoodie","thời trang","outfit","quần áo"],
    "shoes":     ["giày","sneaker","dép","nike","adidas","converse"],
    "book":      ["sách","book","đọc","tiểu thuyết","lập trình"],
    "food":      ["đồ ăn","thực phẩm","mì","cà phê","coffee","snack","vitamin","sức khỏe"],
    "beauty":    ["mỹ phẩm","son","kem","serum","skincare","làm đẹp","vitamin","supplement"],
    "furniture": ["nội thất","ghế","bàn","sofa","tủ","kệ"],
    "sport":     ["thể thao","sport","gym","yoga","bóng","vợt"],
}

BRAND_KEYWORDS = ["asus", "apple", "samsung", "xiaomi", "oppo", "nike", "adidas", "converse", "yonex"]


class ChatbotAdvisor:
    def __init__(self):
        self.ollama_available = False
        self.vector_store = None

    async def init(self):
        # Init FAISS vector store
        self.vector_store = get_vector_store()

        # Check Ollama
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                resp = await client.get(f"{OLLAMA_URL}/api/tags")
                if resp.status_code == 200:
                    self.ollama_available = True
                    models = resp.json().get("models", [])
                    model_names = [m["name"] for m in models]
                    print(f"✅ Ollama connected. Models: {model_names}")
                    global OLLAMA_MODEL
                    for preferred in ["phi3","llama3","mistral","llama2","gemma","qwen"]:
                        if any(preferred in m for m in model_names):
                            OLLAMA_MODEL = preferred
                            break
        except Exception as e:
            print(f"⚠️  Ollama unavailable ({e}) — rule-based fallback")

    def _parse_price_constraint(self, msg: str):
        price_min, price_max = 0, float("inf")
        for pattern, kind, mult in PRICE_PATTERNS:
            m = re.search(pattern, msg)
            if m:
                if kind in ("max", "min", "around"):
                    val = float(m.group(1).replace(",","").replace(".","")) * mult
                    if kind == "max":    price_max = min(price_max, val)
                    elif kind == "min":  price_min = max(price_min, val)
                    elif kind == "around":
                        price_min, price_max = val * 0.7, val * 1.3
                elif kind == "cheap":   price_max = 5_000_000
                elif kind == "premium": price_min = 20_000_000
        return price_min, price_max

    def _retrieve_products(self, message: str, top_k: int = 5) -> list[dict]:
        msg_lower = message.lower()

        # Step 1: FAISS semantic search
        vector_results = []
        if self.vector_store:
            raw = self.vector_store.search(msg_lower, top_k=top_k * 2)
            vector_results = [CATALOG_BY_ID[r["id"]] for r in raw if r["id"] in CATALOG_BY_ID]

        # Step 2: Keyword category detection
        matched_services = set()
        for service, keywords in CATEGORY_KEYWORDS.items():
            if any(kw in msg_lower for kw in keywords):
                matched_services.add(service)

        # Step 3: Price constraints
        price_min, price_max = self._parse_price_constraint(msg_lower)

        # Step 3.5: Brand constraints
        matched_brands = [b for b in BRAND_KEYWORDS if b in msg_lower]

        # Step 4: Filter
        pool = vector_results if vector_results else PRODUCT_CATALOG
        if matched_services:
            pool = [p for p in pool if p["service"] in matched_services]
        if matched_brands:
            pool = [
                p for p in pool
                if any(b in p["name"].lower() or any(b in t.lower() for t in p.get("tags", [])) for b in matched_brands)
            ]
        if price_min > 0 or price_max < float("inf"):
            pool = [p for p in pool if price_min <= p["price"] <= price_max]

        # If still empty, use full catalog filtered by category/price
        if not pool:
            pool = PRODUCT_CATALOG
            if matched_services:
                pool = [p for p in pool if p["service"] in matched_services]
            if matched_brands:
                pool = [
                    p for p in pool
                    if any(b in p["name"].lower() or any(b in t.lower() for t in p.get("tags", [])) for b in matched_brands)
                ]
            if price_min > 0 or price_max < float("inf"):
                pool = [p for p in pool if price_min <= p["price"] <= price_max]

        # Step 5: Rank by lexical overlap to avoid repeating unrelated top picks.
        if pool:
            query_terms = [t for t in re.findall(r"[a-z0-9_]+", msg_lower) if len(t) >= 3]

            def _score(prod: dict) -> tuple[int, float]:
                text = f"{prod['name']} {' '.join(prod.get('tags', []))} {prod.get('service', '')}".lower()
                overlap = sum(1 for t in query_terms if t in text)
                # Lower price as light tiebreaker when semantic signal is similar.
                return overlap, -float(prod.get("price", 0))

            pool = sorted(pool, key=_score, reverse=True)

        return pool[:top_k]

    def _format_products_for_llm(self, products: list[dict]) -> str:
        lines = []
        for p in products:
            lines.append(f"- {p['emoji']} **{p['name']}** ({p['service']}) — Giá: {p['price']:,.0f}đ")
        return "\n".join(lines)

    def _rule_based_response(self, message: str, products: list[dict]) -> str:
        import random
        if not products:
            return "Xin lỗi, mình chưa tìm thấy sản phẩm phù hợp. Bạn có thể mô tả thêm ngân sách hoặc mục đích sử dụng không?"
        intros = [
            "Dựa trên yêu cầu của bạn, mình gợi ý:",
            "Mình tìm được một số lựa chọn phù hợp:",
            "Đây là các sản phẩm mình nghĩ bạn sẽ thích:",
        ]
        product_list = "\n".join(f"• {p['emoji']} {p['name']} — {p['price']:,.0f}đ" for p in products[:3])
        return f"{random.choice(intros)}\n\n{product_list}\n\nBạn muốn biết thêm về sản phẩm nào không?"

    async def chat(self, message: str, user_id: str, history: list[dict] | None = None) -> dict:
        history = history or []
        products = self._retrieve_products(message, top_k=5)

        if self.ollama_available:
            reply = await self._ollama_generate(message, products, history)
        else:
            reply = self._rule_based_response(message, products)

        return {"reply": reply, "suggested_products": products[:4]}

    async def _ollama_generate(self, message: str, products: list[dict], history: list[dict]) -> str:
        product_context = self._format_products_for_llm(products)
        system_prompt = f"""Bạn là trợ lý tư vấn mua sắm thông minh của ShopMe — sàn TMĐT Việt Nam.
Nhiệm vụ: tư vấn sản phẩm phù hợp với nhu cầu khách hàng.

Sản phẩm phù hợp (từ AI Vector Search):
{product_context}

Quy tắc:
- Trả lời bằng tiếng Việt, thân thiện
- Giới thiệu 2-3 sản phẩm phù hợp nhất từ danh sách trên
- Giải thích ngắn gọn vì sao phù hợp
- Không bịa thông tin ngoài danh sách
- Tối đa 150 từ"""

        messages = []
        for turn in history[-4:]:
            messages.append({"role": turn.get("role","user"), "content": turn.get("content","")})
        messages.append({"role": "user", "content": message})

        try:
            async with httpx.AsyncClient(timeout=30) as client:
                resp = await client.post(
                    f"{OLLAMA_URL}/api/chat",
                    json={
                        "model": OLLAMA_MODEL,
                        "messages": [{"role": "system", "content": system_prompt}] + messages,
                        "stream": False,
                    },
                )
                if resp.status_code == 200:
                    data = resp.json()
                    return data.get("message", {}).get("content", self._rule_based_response(message, products))
        except Exception as e:
            print(f"Ollama error: {e}")
        return self._rule_based_response(message, products)
