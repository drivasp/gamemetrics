from pydantic import BaseModel, Field


class DiscountConfigDTO(BaseModel):
    min_discount_pct: float
    max_discount_pct: float
    max_launch_discount_pct: float
    cooldown_days: int
    min_duration_days: int
    max_duration_days: int
    price_floor: float
    block_price_change_when_active: bool
    require_approval_all: bool
    auto_approve_below_pct: int
    updated_by: str = ""
    updated_at: int = 0


class DiscountConfigUpdateDTO(BaseModel):
    min_discount_pct: float | None = None
    max_discount_pct: float | None = None
    max_launch_discount_pct: float | None = None
    cooldown_days: int | None = None
    min_duration_days: int | None = None
    max_duration_days: int | None = None
    price_floor: float | None = None
    block_price_change_when_active: bool | None = None
    require_approval_all: bool | None = None
    auto_approve_below_pct: int | None = None


class ProposeDiscountDTO(BaseModel):
    coupon_code: str = Field(min_length=2, max_length=40)
    discount_type: str = Field(pattern="^(pct|fixed)$")
    discount_value: float = Field(gt=0)
    max_uses: int = Field(ge=0, default=0)
    valid_from: int = Field(ge=0)
    valid_until: int = Field(gt=0)
    product_scope: str = Field(default="", max_length=500)
    scope_type: str | None = Field(default=None, pattern="^(all|genre|platform|products)$")
    scope_value: str | None = Field(default=None, max_length=2000)
    audience_type: str | None = Field(default=None, pattern="^(public|new_users|assigned)$")
    is_launch_discount: bool = False


class ScopePreviewDTO(BaseModel):
    scope_type: str = Field(pattern="^(all|genre|platform|products)$")
    scope_value: str = Field(default="", max_length=2000)


class AssignCouponDTO(BaseModel):
    user_ref: str = Field(min_length=1, max_length=200)


class RejectDiscountDTO(BaseModel):
    reason: str = Field(min_length=3, max_length=500)
