from fastapi import APIRouter, Request
from pydantic import BaseModel
import os

router = APIRouter()
GRAPH_RAG_ENABLED = os.environ.get("GRAPH_RAG_ENABLED", "true").lower() == "true"


class ChatRequest(BaseModel):
    message: str
    user_id: str = "anon"
    history: list[dict] = []


@router.post("/chatbot")
async def chatbot(request: Request, body: ChatRequest):
    """
    Graph-first RAG: tries Neo4j Knowledge Graph first.
    Falls back to Vector RAG (FAISS + Ollama) if graph unavailable or returns nothing.
    """
    graph_chatbot = request.app.state.graph_chatbot
    advisor       = request.app.state.chatbot
    source        = "vector_rag"
    query_type    = "vector"

    # Try Graph RAG first
    if GRAPH_RAG_ENABLED and graph_chatbot.ready:
        graph_result = await graph_chatbot.respond_to_query(
            message=body.message,
            user_id=body.user_id,
            history=body.history,
        )
        if graph_result["query_type"] != "graph_unavailable" and graph_result["response"]:
            return {
                "reply": graph_result["response"],
                "suggested_products": graph_result["products"],
                "query_type": graph_result["query_type"],
                "source": "graph_rag",
            }

    # Fallback: Vector RAG
    result = await advisor.chat(
        message=body.message,
        user_id=body.user_id,
        history=body.history,
    )
    return {
        "reply": result["reply"],
        "suggested_products": result.get("suggested_products", []),
        "query_type": "vector_rag",
        "source": "vector_rag",
    }
