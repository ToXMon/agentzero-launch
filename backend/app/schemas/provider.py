from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum
from datetime import datetime


class ProviderStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    VERIFIED = "verified"
    FLAGGED = "flagged"


class ProviderResponse(BaseModel):
    id: str
    akash_address: str
    name: Optional[str]
    
    # Capabilities
    cpu_available: int
    memory_available: int
    storage_available: int
    gpu_available: int
    
    # Pricing
    price_per_cpu_uakt: int
    price_per_memory_uakt: int
    price_per_storage_uakt: int
    
    # Region
    region: str
    
    # Performance
    uptime_percent: float
    avg_deploy_time_sec: int
    total_deployments: int
    active_leases: int
    
    # Status
    status: ProviderStatus
    is_verified: bool
    reputation_score: float
    
    # Metadata
    website: Optional[str]
    description: Optional[str]
    
    created_at: datetime
    last_heartbeat: Optional[datetime]

    class Config:
        from_attributes = True


class ProviderStats(BaseModel):
    """Aggregated provider statistics."""
    total_providers: int
    active_providers: int
    verified_providers: int
    avg_uptime: float
    avg_deploy_time_sec: float
    total_cpu_available: int
    total_memory_available: int
    total_storage_available: int
