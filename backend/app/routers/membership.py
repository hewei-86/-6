from datetime import timedelta
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..db import get_db
from ..deps import get_current_user
from ..membership_service import (
    MEMBERSHIP_DAYS, MEMBERSHIP_PRICE_CENTS, MEMBERSHIP_TRYONS, active_order, lock_account, utcnow,
)
from ..models import MembershipOrder, User
from ..serializers import iso

router = APIRouter(prefix=f"{settings.api_prefix}/membership", tags=["membership"])


def order_view(order: MembershipOrder) -> dict:
    return {
        "id": order.id,
        "status": "paid" if order.paid_at else "pending",
        "price_cents": order.price_cents,
        "created_at": iso(order.created_at),
        "paid_at": iso(order.paid_at),
        "expires_at": iso(order.expires_at),
        "payment_method": "simulation",
    }


@router.get("/me")
def get_membership(current: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    order = active_order(db, current.id, utcnow())
    orders = []
    if settings.membership_simulation_enabled:
        orders = [
            order_view(item) for item in db.scalars(
                select(MembershipOrder).where(MembershipOrder.user_id == current.id)
                .order_by(MembershipOrder.created_at.desc()).limit(15)
            )
        ]
    member_remaining = order.remaining_tryons if order else 0
    return {
        "plan": {"price_cents": MEMBERSHIP_PRICE_CENTS, "duration_days": MEMBERSHIP_DAYS, "tryons": MEMBERSHIP_TRYONS},
        "active": order is not None,
        "expires_at": iso(order.expires_at) if order else None,
        "free_remaining": current.generation_quota,
        "member_remaining": member_remaining,
        "remaining_quota": current.generation_quota + member_remaining,
        "simulation_enabled": settings.membership_simulation_enabled,
        "orders": orders,
    }


def require_simulation() -> None:
    if not settings.membership_simulation_enabled:
        raise HTTPException(404, detail="本环境未开放会员购买")


@router.post("/orders")
def create_order(current: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    require_simulation()
    lock_account(db, current.id)
    now = utcnow()
    if active_order(db, current.id, now, lock=True):
        raise HTTPException(409, detail="会员有效期内暂不能重复购买")
    order = db.scalar(
        select(MembershipOrder)
        .where(MembershipOrder.user_id == current.id, MembershipOrder.paid_at.is_(None))
        .order_by(MembershipOrder.created_at.desc()).limit(1).with_for_update()
    )
    if order is None:
        order = MembershipOrder(
            id=uuid4().hex, user_id=current.id,
            price_cents=MEMBERSHIP_PRICE_CENTS, duration_days=MEMBERSHIP_DAYS,
            tryon_allowance=MEMBERSHIP_TRYONS, created_at=now,
        )
        db.add(order)
    db.commit()
    return order_view(order)


@router.post("/orders/{order_id}/simulate-payment")
def simulate_payment(
    order_id: str, current: User = Depends(get_current_user), db: Session = Depends(get_db),
) -> dict:
    require_simulation()
    lock_account(db, current.id)
    order = db.scalar(
        select(MembershipOrder)
        .where(MembershipOrder.id == order_id, MembershipOrder.user_id == current.id).with_for_update()
    )
    if order is None:
        raise HTTPException(404, detail="会员订单不存在")
    if order.paid_at is None:
        now = utcnow()
        if active_order(db, current.id, now, lock=True):
            raise HTTPException(409, detail="会员有效期内暂不能重复购买")
        order.paid_at = now
        order.expires_at = now + timedelta(days=order.duration_days)
        order.remaining_tryons = order.tryon_allowance
    db.commit()
    return order_view(order)
