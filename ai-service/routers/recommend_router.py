from fastapi import APIRouter, Request, Query

router = APIRouter()


@router.get("/recommend")
async def recommend(
    request: Request,
    user_id: str = Query(default="anon"),
    limit: int = Query(default=8, le=20),
    category: str = Query(default=None),
):
    engine = request.app.state.rec_engine
    results = await engine.recommend(user_id=user_id, limit=limit, category=category)
    return {"user_id": user_id, "results": results, "count": len(results)}


@router.get("/recommend/similar")
async def similar(
    request: Request,
    product_id: str = Query(...),
    limit: int = Query(default=6),
):
    engine = request.app.state.rec_engine
    results = await engine.similar(product_id=product_id, limit=limit)
    return {"product_id": product_id, "similar": results}
