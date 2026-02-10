from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from typing import List
from datetime import datetime, timedelta

from ..core.database import get_db
from ..models.user import User, SubscriptionTier
from ..models.billing import Billing, SubscriptionStatus
from ..schemas.billing import BillingResponse, SubscriptionPlan, SubscriptionUpdate, PLANS
from .auth import get_current_user

router = APIRouter()


@router.get("/billing", response_model=BillingResponse)
async def get_billing(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current user billing information."""
    result = await db.execute(
        select(Billing).where(Billing.user_id == current_user.id)
    )
    billing = result.scalar_one_or_none()
    
    if not billing:
        # Create default billing record
        plan = PLANS[SubscriptionTier.FREE]
        billing = Billing(
            user_id=current_user.id,
            tier=SubscriptionTier.FREE,
            status=SubscriptionStatus.TRIALING,
            monthly_price_usd=plan.monthly_price_usd,
            included_deployments=plan.included_deployments,
            included_cpu_hours=plan.included_cpu_hours
        )
        db.add(billing)
        await db.commit()
        await db.refresh(billing)
    
    return billing


@router.get("/billing/plans", response_model=List[SubscriptionPlan])
async def list_plans():
    """List available subscription plans."""
    return list(PLANS.values())


@router.post("/billing/subscribe", response_model=BillingResponse)
async def subscribe_to_plan(
    subscription_update: SubscriptionUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Subscribe to a new plan."""
    # Get plan details
    plan = PLANS[subscription_update.tier]
    
    # Get or create billing record
    result = await db.execute(
        select(Billing).where(Billing.user_id == current_user.id)
    )
    billing = result.scalar_one_or_none()
    
    if not billing:
        billing = Billing(user_id=current_user.id)
        db.add(billing)
    
    # Check for promo code
    discount_percent = 0
    if subscription_update.promo_code:
        # TODO: Validate promo code in database
        # For MVP, apply 20% discount for "WELCOME20"
        if subscription_update.promo_code.upper() == "WELCOME20":
            discount_percent = 20
    
    # Calculate discounted price
    monthly_price = plan.monthly_price_usd
    if discount_percent > 0:
        monthly_price = int(monthly_price * (1 - discount_percent / 100))
    
    # Update billing
    billing.tier = subscription_update.tier
    billing.status = SubscriptionStatus.ACTIVE
    billing.monthly_price_usd = monthly_price
    billing.included_deployments = plan.included_deployments
    billing.included_cpu_hours = plan.included_cpu_hours
    billing.discount_percent = discount_percent
    billing.current_cycle_end = datetime.utcnow() + timedelta(days=30)
    billing.next_payment_amount = float(monthly_price)
    
    # Update user deployment limits
    tier_limits = {
        SubscriptionTier.FREE: 1,
        SubscriptionTier.PRO: 5,
        SubscriptionTier.TEAM: 25,
        SubscriptionTier.ENTERPRISE: 100
    }
    current_user.subscription_tier = subscription_update.tier
    current_user.max_deployments = tier_limits[subscription_update.tier]
    
    await db.commit()
    await db.refresh(billing)
    
    # TODO: Create Stripe subscription
    # In production:
    # stripe.Subscription.create(
    #     customer=current_user.stripe_customer_id,
    #     items=[{"price": plan.stripe_price_id}]
    # )
    
    return billing


@router.post("/billing/cancel")
async def cancel_subscription(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Cancel subscription at period end."""
    result = await db.execute(
        select(Billing).where(Billing.user_id == current_user.id)
    )
    billing = result.scalar_one_or_none()
    
    if not billing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Billing record not found"
        )
    
    if billing.tier == SubscriptionTier.FREE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot cancel free plan"
        )
    
    billing.stripe_cancel_at_period_end = True
    await db.commit()
    
    # TODO: Cancel Stripe subscription
    # In production:
    # stripe.Subscription.modify(
    #     billing.stripe_subscription_id,
    #     cancel_at_period_end=True
    # )
    
    return {
        "status": "cancelled",
        "message": "Subscription will be cancelled at the end of the billing period",
        "current_cycle_end": billing.current_cycle_end
    }


@router.get("/billing/usage")
async def get_usage(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current usage statistics."""
    result = await db.execute(
        select(Billing).where(Billing.user_id == current_user.id)
    )
    billing = result.scalar_one_or_none()
    
    if not billing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Billing record not found"
        )
    
    # Calculate usage percentages
    cpu_percent = (billing.cpu_hours_used / billing.included_cpu_hours) * 100 if billing.included_cpu_hours > 0 else 0
    deployment_percent = (billing.deployments_count / billing.included_deployments) * 100 if billing.included_deployments > 0 else 0
    
    return {
        "cpu_hours": {
            "used": billing.cpu_hours_used,
            "included": billing.included_cpu_hours,
            "remaining": max(0, billing.included_cpu_hours - billing.cpu_hours_used),
            "percent_used": round(cpu_percent, 2)
        },
        "deployments": {
            "used": billing.deployments_count,
            "included": billing.included_deployments,
            "remaining": max(0, billing.included_deployments - billing.deployments_count),
            "percent_used": round(deployment_percent, 2)
        },
        "storage_mib": {
            "used": billing.storage_used_mib,
            "included": billing.storage_used_mib or 10240,  # Default 10GiB
            "remaining": max(0, (billing.storage_used_mib or 10240) - billing.storage_used_mib)
        },
        "current_cycle_start": billing.current_cycle_start,
        "current_cycle_end": billing.current_cycle_end
    }


@router.post("/billing/webhook")
async def stripe_webhook():
    """Handle Stripe webhook events."""
    # TODO: Implement Stripe webhook handling
    # Events to handle:
    # - invoice.paid: Mark payment successful
    # - invoice.payment_failed: Mark as past_due
    # - customer.subscription.deleted: Cancel subscription
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Stripe webhook not implemented in MVP"
    )
