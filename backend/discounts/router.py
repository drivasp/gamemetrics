from typing import Annotated

from fastapi import APIRouter, Header, HTTPException, Query

from discounts.config import get_discount_config, list_config_audit, update_discount_config
from discounts.governance import (
    approve_discount,
    deactivate_discount,
    delete_discount,
    list_all_discounts,
    list_my_discounts,
    list_pending_discounts,
    propose_discount,
    reject_discount,
)
from discounts.models import (
    AssignCouponDTO,
    DiscountConfigDTO,
    DiscountConfigUpdateDTO,
    ProposeDiscountDTO,
    RejectDiscountDTO,
    ScopePreviewDTO,
)
from shared.auth_deps import require_permission

router = APIRouter(prefix="/discounts", tags=["discounts"])


@router.get("/config", response_model=DiscountConfigDTO)
async def read_config(authorization: Annotated[str | None, Header()] = None):
    await require_permission(authorization, "discount.propose")
    cfg = await get_discount_config()
    return DiscountConfigDTO(**{k: cfg[k] for k in DiscountConfigDTO.model_fields if k in cfg})


@router.put("/config", response_model=DiscountConfigDTO)
async def write_config(
    body: DiscountConfigUpdateDTO,
    authorization: Annotated[str | None, Header()] = None,
):
    _, user_id, _ = await require_permission(authorization, "discount.config")
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    if not updates:
        raise HTTPException(400, "No hay cambios para guardar")
    try:
        cfg = await update_discount_config(updates, user_id)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return DiscountConfigDTO(**{k: cfg[k] for k in DiscountConfigDTO.model_fields if k in cfg})


@router.get("/config/audit")
async def config_audit(
    authorization: Annotated[str | None, Header()] = None,
    limit: int = Query(50, ge=1, le=200),
):
    await require_permission(authorization, "discount.config")
    return {"items": await list_config_audit(limit)}


@router.post("/propose", status_code=201)
async def propose(
    body: ProposeDiscountDTO,
    authorization: Annotated[str | None, Header()] = None,
):
    _, user_id, _ = await require_permission(authorization, "discount.propose")
    try:
        item = await propose_discount(
            user_id=user_id,
            coupon_code=body.coupon_code,
            discount_type=body.discount_type,
            discount_value=body.discount_value,
            max_uses=body.max_uses,
            valid_from=body.valid_from,
            valid_until=body.valid_until,
            product_scope=body.product_scope,
            is_launch_discount=body.is_launch_discount,
            scope_type=body.scope_type,
            scope_value=body.scope_value,
            audience_type=body.audience_type,
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return {"ok": True, "discount": item}


@router.post("/scope/preview")
async def scope_preview(
    body: ScopePreviewDTO,
    authorization: Annotated[str | None, Header()] = None,
):
    await require_permission(authorization, "discount.propose")
    from discounts import scope as scope_mod
    count = await scope_mod.preview_count(body.scope_type, body.scope_value)
    return {"scope_type": body.scope_type, "count": count}


@router.post("/{coupon_code}/assign")
async def assign(
    coupon_code: str,
    body: AssignCouponDTO,
    authorization: Annotated[str | None, Header()] = None,
):
    _, user_id, _ = await require_permission(authorization, "discount.approve")
    from discounts.assignments import assign_coupon
    try:
        res = await assign_coupon(coupon_code, body.user_ref, user_id)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return {"ok": True, "assignment": res}


@router.get("/pending")
async def pending(authorization: Annotated[str | None, Header()] = None):
    await require_permission(authorization, "discount.approve")
    return {"items": await list_pending_discounts()}


@router.get("/mine")
async def mine(authorization: Annotated[str | None, Header()] = None):
    _, user_id, _ = await require_permission(authorization, "discount.propose")
    return {"items": await list_my_discounts(user_id)}


@router.get("/all")
async def all_discounts(
    authorization: Annotated[str | None, Header()] = None,
    status: str | None = Query(None),
):
    await require_permission(authorization, "discount.approve")
    return {"items": await list_all_discounts(status)}


@router.post("/{coupon_code}/approve")
async def approve(
    coupon_code: str,
    authorization: Annotated[str | None, Header()] = None,
):
    _, user_id, _ = await require_permission(authorization, "discount.approve")
    try:
        item = await approve_discount(coupon_code, user_id)
    except PermissionError as exc:
        raise HTTPException(403, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return {"ok": True, "discount": item}


@router.post("/{coupon_code}/reject")
async def reject(
    coupon_code: str,
    body: RejectDiscountDTO,
    authorization: Annotated[str | None, Header()] = None,
):
    _, user_id, _ = await require_permission(authorization, "discount.approve")
    try:
        item = await reject_discount(coupon_code, user_id, body.reason)
    except PermissionError as exc:
        raise HTTPException(403, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return {"ok": True, "discount": item}


@router.post("/{coupon_code}/deactivate")
async def deactivate(
    coupon_code: str,
    authorization: Annotated[str | None, Header()] = None,
):
    _, user_id, _ = await require_permission(authorization, "discount.approve")
    try:
        item = await deactivate_discount(coupon_code, user_id)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return {"ok": True, "discount": item}


@router.delete("/{coupon_code}")
async def remove(
    coupon_code: str,
    authorization: Annotated[str | None, Header()] = None,
):
    _, user_id, _ = await require_permission(authorization, "discount.approve")
    try:
        item = await delete_discount(coupon_code, user_id)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return {"ok": True, "discount": item}
