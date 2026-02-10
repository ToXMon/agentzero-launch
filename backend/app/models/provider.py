from sqlalchemy import Column, String, DateTime, Enum as SQLEnum, Integer, Float, Boolean, JSON, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
import enum

from ..core.database import Base


class ProviderStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    VERIFIED = "verified"
    FLAGGED = "flagged"


class Provider(Base):
    __tablename__ = "providers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Akash provider details
    akash_address = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=True)
    
    # Provider capabilities
    cpu_available = Column(Integer, default=0)  # Total CPU units
    memory_available = Column(Integer, default=0)  # MiB
    storage_available = Column(Integer, default=0)  # MiB
    gpu_available = Column(Integer, default=0)  # GPU units
    
    # Pricing
    price_per_cpu_uakt = Column(Integer, default=1000)  # uakt per CPU unit/hour
    price_per_memory_uakt = Column(Integer, default=500)  # uakt per MiB/hour
    price_per_storage_uakt = Column(Integer, default=100)  # uakt per MiB/hour
    
    # Region and attributes
    region = Column(String(20), default="us-east")
    attributes = Column(JSON, default=dict)  # e.g., {"arch": "amd64", "host": "gpu"}
    
    # Performance metrics
    uptime_percent = Column(Float, default=99.5)
    avg_deploy_time_sec = Column(Integer, default=60)  # Target < 60 seconds
    total_deployments = Column(Integer, default=0)
    active_leases = Column(Integer, default=0)
    
    # Status
    status = Column(SQLEnum(ProviderStatus), default=ProviderStatus.ACTIVE)
    is_verified = Column(Boolean, default=False)
    reputation_score = Column(Float, default=5.0)  # 0-5 stars
    
    # Metadata
    website = Column(String(200), nullable=True)
    description = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_heartbeat = Column(DateTime(timezone=True), nullable=True)

    def __repr__(self):
        return f"<Provider {self.akash_address} ({self.region})>"
