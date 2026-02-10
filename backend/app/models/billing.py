from sqlalchemy import Column, String, DateTime, Enum as SQLEnum, Integer, Float, JSON, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
import enum

from ..core.database import Base


class SubscriptionStatus(str, enum.Enum):
    TRIALING = "trialing"
    ACTIVE = "active"
    PAST_DUE = "past_due"
    CANCELLED = "cancelled"
    UNPAID = "unpaid"


class Billing(Base):
    __tablename__ = "billing"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True, unique=True)
    
    # Stripe subscription details
    stripe_subscription_id = Column(String(50), unique=True, index=True, nullable=True)
    stripe_price_id = Column(String(50), nullable=True)
    stripe_current_period_end = Column(DateTime(timezone=True), nullable=True)
    stripe_cancel_at_period_end = Column(Boolean, default=False)
    
    # Subscription details
    status = Column(SQLEnum(SubscriptionStatus), default=SubscriptionStatus.TRIALING)
    tier = Column(String(20), default="free")  # free, pro, team, enterprise
    
    # Pricing (from PRD)
    monthly_price_usd = Column(Integer, default=0)
    included_deployments = Column(Integer, default=1)  # Number of deployments included
    included_cpu_hours = Column(Integer, default=720)  # 30 days * 24 hours
    
    # Usage tracking
    cpu_hours_used = Column(Float, default=0.0)
    deployments_count = Column(Integer, default=0)
    storage_used_mib = Column(Integer, default=0)
    
    # Billing cycle
    current_cycle_start = Column(DateTime(timezone=True), server_default=func.now())
    current_cycle_end = Column(DateTime(timezone=True), nullable=True)
    
    # Payments
    total_paid_usd = Column(Float, default=0.0)
    last_payment_at = Column(DateTime(timezone=True), nullable=True)
    next_payment_amount = Column(Float, default=0.0)
    
    # Discounts and promotions
    promo_code = Column(String(20), nullable=True)
    discount_percent = Column(Integer, default=0)  # 0-100
    
    # Billing contact
    billing_email = Column(String, nullable=True)
    billing_name = Column(String(100), nullable=True)
    billing_address = Column(JSON, nullable=True)  # Address object
    
    # Metadata
    billing_metadata = Column(JSON, default=dict)  # Additional billing info
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<Billing {self.tier} (${self.monthly_price_usd}/mo)>"
