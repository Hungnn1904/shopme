from fastapi import FastAPI, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio
import os

from recommendation.engine import RecommendationEngine, PRODUCT_CATALOG, CATALOG_BY_ID
from chatbot.advisor import ChatbotAdvisor
from chatbot.graph_rag import GraphRAGChatbot
from routers import recommend_router, chatbot_router, behavior_router

GRAPH_RAG_ENABLED = os.environ.get("GRAPH_RAG_ENABLED", "true").lower() == "true"

rec_engine   = RecommendationEngine()
chatbot      = ChatbotAdvisor()
graph_chatbot = GraphRAGChatbot()


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 AI Service starting up...")
    await rec_engine.init()
    await chatbot.init()
    # Wire graph into graph_chatbot
    graph_chatbot.set_graph(rec_engine.graph)
    print(f"✅ Graph RAG enabled={GRAPH_RAG_ENABLED}, ready={graph_chatbot.ready}")
    # Auto-build graph from CSV in background (non-blocking)
    from startup import maybe_build_graph
    asyncio.create_task(maybe_build_graph(rec_engine.graph))
    print("✅ AI Service ready")
    yield
    await rec_engine.graph.close()
    print("👋 AI Service shutting down")


app = FastAPI(
    title="ShopMe AI Service",
    description="Recommendation Engine + Chatbot tư vấn sản phẩm (Graph RAG + Vector RAG)",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.state.rec_engine    = rec_engine
app.state.chatbot       = chatbot
app.state.graph_chatbot = graph_chatbot

app.include_router(recommend_router.router,  tags=["Recommendation"])
app.include_router(chatbot_router.router,    tags=["Chatbot"])
app.include_router(behavior_router.router,   tags=["Behavior"])


# ── Health ─────────────────────────────────────────────────────────────────────
@app.get("/health")
async def health():
    graph_stats = await rec_engine.graph.get_graph_stats()
    return {
        "status": "ok",
        "service": "ShopMe AI Service",
        "version": "2.0.0",
        "graph_rag_enabled": GRAPH_RAG_ENABLED,
        "graph_rag_ready": graph_chatbot.ready,
        "neo4j_available": rec_engine.graph.available,
        "graph_stats": graph_stats,
        "catalog_size": len(PRODUCT_CATALOG),
    }

@app.get("/")
async def root():
    return {"status": "ok", "service": "ShopMe AI Service", "version": "2.0.0"}


# ── Stats ──────────────────────────────────────────────────────────────────────
@app.get("/stats")
async def stats():
    graph_stats = await rec_engine.graph.get_graph_stats()
    return {
        "graph": graph_stats,
        "catalog_size": len(PRODUCT_CATALOG),
        "services": list({p["service"] for p in PRODUCT_CATALOG}),
    }


# ── Search Products (semantic) ────────────────────────────────────────────────
@app.get("/search-products")
async def search_products(
    q: str = Query(..., description="Search query"),
    limit: int = Query(default=8, le=20),
    service: str = Query(default=None),
):
    results = rec_engine.vector.search(q, top_k=limit * 2)
    products = []
    seen = set()
    for r in results:
        p = CATALOG_BY_ID.get(r["id"])
        if p and r["id"] not in seen:
            if service and p["service"] != service:
                continue
            item = p.copy()
            item["score"] = round(r.get("vector_score", 0), 4)
            item["reason"] = "Vector semantic search"
            products.append(item)
            seen.add(r["id"])
        if len(products) >= limit:
            break
    return {"query": q, "results": products, "count": len(products)}


# ── Chat-Graph (force graph RAG) ──────────────────────────────────────────────
from pydantic import BaseModel

class ChatRequest(BaseModel):
    message: str
    user_id: str = "anon"
    history: list[dict] = []

@app.post("/chat-graph")
async def chat_graph(body: ChatRequest):
    if not graph_chatbot.ready:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=503,
            detail={
                "error": "graph_unavailable",
                "message": "Neo4j Knowledge Graph chưa sẵn sàng. Vui lòng thử /chatbot.",
            }
        )
    result = await graph_chatbot.respond_to_query(
        message=body.message,
        user_id=body.user_id,
        history=body.history,
    )
    return {
        "reply": result["response"],
        "suggested_products": result["products"],
        "query_type": result["query_type"],
        "source": "graph_rag",
    }


# ── /categories  ──────────────────────────────────────────────────────────────
@app.get("/categories")
async def get_categories():
    """
    Trả danh mục cho frontend. Đếm số sản phẩm từ PRODUCT_CATALOG.
    """
    category_meta = {
        "laptop":    {"emoji": "💻", "name": "Laptop"},
        "mobile":    {"emoji": "📱", "name": "Điện thoại"},
        "tablet":    {"emoji": "📱", "name": "Máy tính bảng"},
        "clothes":   {"emoji": "👕", "name": "Thời trang"},
        "shoes":     {"emoji": "👟", "name": "Giày dép"},
        "book":      {"emoji": "📚", "name": "Sách"},
        "food":      {"emoji": "🍜", "name": "Thực phẩm"},
        "beauty":    {"emoji": "💄", "name": "Làm đẹp"},
        "furniture": {"emoji": "🪑", "name": "Nội thất"},
        "sport":     {"emoji": "🏸", "name": "Thể thao"},
    }
    counts: dict[str, int] = {}
    for p in PRODUCT_CATALOG:
        svc = p["service"]
        counts[svc] = counts.get(svc, 0) + 1

    result = []
    for svc, meta in category_meta.items():
        result.append({
            "id":    svc,
            "emoji": meta["emoji"],
            "name":  meta["name"],
            "count": counts.get(svc, 0),
        })
    return result


# ── /products  ────────────────────────────────────────────────────────────────
@app.get("/products")
async def get_products(
    category: str = None,
    q: str = None,
    limit: int = 80,
):
    """
    Tổng hợp tất cả sản phẩm từ PRODUCT_CATALOG cho frontend.
    Mỗi product được làm phong phú thêm field rating/reviews/badge.
    """
    import hashlib, random as _rnd

    def _stable_rand(seed: str, lo: float, hi: float) -> float:
        h = int(hashlib.md5(seed.encode()).hexdigest(), 16)
        _rnd.seed(h)
        return round(_rnd.uniform(lo, hi), 1)

    BADGE_MAP = {
        "laptop_1": "Hot", "laptop_4": "Sale",
        "mobile_1": "Hot", "mobile_4": "Sale",
        "clothes_1": "New", "shoes_1": "Hot",
        "book_1": "Bestseller", "beauty_3": "New",
        "furniture_1": "Hot", "sport_1": "Sale",
        "tablet_1": "Hot",
    }

    products = []
    for p in PRODUCT_CATALOG:
        if category and p["service"] != category:
            continue
        if q and q.lower() not in p["name"].lower():
            continue
        item = {
            "id":       p["id"],
            "category": p["service"],
            "name":     p["name"],
            "price":    p["price"],
            "oldPrice": int(p["price"] * _stable_rand(p["id"]+"old", 1.08, 1.25)),
            "emoji":    p["emoji"],
            "rating":   _stable_rand(p["id"]+"rating", 4.1, 4.9),
            "reviews":  int(_stable_rand(p["id"]+"rev", 50, 2000)),
            "badge":    BADGE_MAP.get(p["id"], ""),
        }
        products.append(item)
        if len(products) >= limit:
            break
    return products
