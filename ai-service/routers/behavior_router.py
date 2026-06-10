from fastapi import APIRouter, Request
from pydantic import BaseModel
from datetime import datetime
from collections import defaultdict

router = APIRouter()

# In-memory step counter per user (behavior_step for NEXT edges)
_user_step: defaultdict[str, int] = defaultdict(int)


class BehaviorEvent(BaseModel):
    user_id: str = "anon"
    product_id: str
    service: str
    action: str = "view"          # view | click | add_to_cart | purchase
    product_name: str = ""
    product_price: float = 0
    timestamp: str = ""


@router.post("/behavior")
async def log_behavior(request: Request, event: BehaviorEvent):
    engine = request.app.state.rec_engine
    _user_step[event.user_id] += 1
    step = _user_step[event.user_id]

    await engine.log_behavior(
        user_id=event.user_id,
        product_id=event.product_id,
        service=event.service,
        action=event.action,
        product_name=event.product_name,
        product_price=event.product_price,
        behavior_step=step,
    )
    return {
        "ok": True,
        "logged": event.action,
        "behavior_step": step,
        "user_id": event.user_id,
    }
