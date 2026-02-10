from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum
from datetime import datetime


class SubscriptionStatus(str, Enum):
    TRIALING = "trialing"
    ACTIVE = "active"
    PAST_DUE = "past_due"
    CANCELLED = "cancelled"
    UNPAID = "unpaid"


class SubscriptionTier(str, Enum):
    FREE = "free"
    PRO = "pro"
    TEAM = "team"
    ENTERPRISE = "enterprise"


class SubscriptionPlan(BaseModel):
    """Subscription plan details."""
    tier: SubscriptionTier
    name: str
    monthly_price_usd: int
    included_deployments: int
    included_cpu_hours: int
    features: list[str] = Field(default_factory=list)

    class Config:
        json_schema_extra = {
            "example": {
                "tier": "pro",
                "name": "Pro Plan",
                "monthly_price_usd": 24,
                "included_deployments": 5,
                "included_cpu_hours": 720,
                "features": [
                    "Up to 5 deployments",
                    "720 CPU hours/month",
                    "Priority support",
                    "Advanced monitoring"
                ]
            }
        }


# Subscription plans from PRD
PLANS = {
    SubscriptionTier.FREE: SubscriptionPlan(
        tier=SubscriptionTier.FREE,
        name="Free Tier",
        monthly_price_usd=0,
        included_deployments=1,
        included_cpu_hours=100,  # Limited for trial
        features=["1 deployment", "100 CPU hours", "Community support"]
    ),
    SubscriptionTier.PRO: SubscriptionPlan(
        tier=SubscriptionTier.PRO,
        name="Pro Plan",
        monthly_price_usd=24,
        included_deployments=5,
        included_cpu_hours=720,  # 30 days * 24 hours
        features=["5 deployments", "720 CPU hours", "Priority support", "Advanced monitoring"]
    ),
    SubscriptionTier.TEAM: SubscriptionPlan(
        tier=SubscriptionTier.TEAM,
        name="Team Plan",
        monthly_price_usd=79,
        included_deployments=25,
        included_cpu_hours=1800,  # ~2x Pro
        features=["25 deployments", "1800 CPU hours", "Team collaboration", "SSO", "Priority support"]
    ),
    SubscriptionTier.ENTERPRISE: SubscriptionPlan(
        tier=SubscriptionTier.ENTERPRISE,
        name="Enterprise Plan",
        monthly_price_usd=199,
        included_deployments=100,
        included_cpu_hours=10000,  # Unlimited-ish
        features=["100+ deployments", "Unlimited CPU", "24/7 support", "SLA guarantee", "Custom integrations"]
    ),
}


class BillingResponse(BaseModel):
    """User billing information."""
    id: str
    user_id: str
    
    # Stripe subscription
    stripe_subscription_id: Optional[str] = None
    stripe_price_id: Optional[str] = None
    stripe_current_period_end: Optional[datetime] = None
    stripe_cancel_at_period_end: bool = False
    
    # Subscription
    status: SubscriptionStatus
    tier: SubscriptionTier
    
    # Pricing
    monthly_price_usd: int
    included_deployments: int
    included_cpu_hours: int
    
    # Usage
    cpu_hours_used: float
    deployments_count: int
    storage_used_mib: int
    
    # Billing cycle
    current_cycle_start: datetime
    current_cycle_end: Optional[datetime] = None
    
    # Payments
    total_paid_usd: float
    last_payment_at: Optional[datetime] = None
    next_payment_amount: float
    
    # Discounts
    promo_code: Optional[str] = None
    discount_percent: int
    
    # Billing contact
    billing_email: Optional[str] = None
    billing_name: Optional[str] = None

    class Config:
        from_attributes = True


class SubscriptionUpdate(BaseModel):
    """Update subscription request."""
    tier: SubscriptionTier
    promo_code: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "tier": "pro",
                "promo_code": "WELCOME20"
            }
        }
