from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional
from datetime import datetime

from ..core.database import get_db
from ..models.provider import Provider, ProviderStatus
from ..schemas.provider import ProviderResponse, ProviderStats

router = APIRouter()


@router.get("/providers", response_model=List[ProviderResponse])
async def list_providers(
    status: Optional[ProviderStatus] = None,
    region: Optional[str] = None,
    verified_only: bool = False,
    min_cpu: Optional[int] = None,
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db)
):
    """List available Akash providers."""
    query = select(Provider)
    
    if status:
        query = query.where(Provider.status == status)
    
    if verified_only:
        query = query.where(Provider.is_verified == True)
    
    if region:
        query = query.where(Provider.region == region)
    
    if min_cpu:
        query = query.where(Provider.cpu_available >= min_cpu)
    
    query = query.order_by(Provider.reputation_score.desc()).offset(skip).limit(limit)
    
    result = await db.execute(query)
    providers = result.scalars().all()
    
    return providers


@router.get("/providers/{provider_id}", response_model=ProviderResponse)
async def get_provider(
    provider_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get detailed provider information."""
    # In production, this would fetch from Akash network
    # For MVP, we'll return mock data or database entry
    result = await db.execute(
        select(Provider).where(Provider.id == provider_id)
    )
    provider = result.scalar_one_or_none()
    
    if not provider:
        # Return mock provider for demo
        return ProviderResponse(
            id=provider_id,
            akash_address="akash1...",
            name="Demo Provider",
            cpu_available=1000,
            memory_available=8192,
            storage_available=102400,
            gpu_available=0,
            price_per_cpu_uakt=1000,
            price_per_memory_uakt=500,
            price_per_storage_uakt=100,
            region="us-east",
            uptime_percent=99.5,
            avg_deploy_time_sec=60,
            total_deployments=1000,
            active_leases=50,
            status=ProviderStatus.ACTIVE,
            is_verified=True,
            reputation_score=4.8,
            website="https://provider.example.com",
            description="High-performance Akash provider",
            created_at=datetime.utcnow()
        )
    
    return provider


@router.get("/providers/stats", response_model=ProviderStats)
async def get_provider_stats(db: AsyncSession = Depends(get_db)):
    """Get aggregated provider statistics."""
    # Count providers
    total_result = await db.execute(select(func.count(Provider.id)))
    total_providers = total_result.scalar() or 0
    
    active_result = await db.execute(
        select(func.count(Provider.id)).where(Provider.status == ProviderStatus.ACTIVE)
    )
    active_providers = active_result.scalar() or 0
    
    verified_result = await db.execute(
        select(func.count(Provider.id)).where(Provider.is_verified == True)
    )
    verified_providers = verified_result.scalar() or 0
    
    # Calculate averages
    result = await db.execute(
        select(
            func.avg(Provider.uptime_percent),
            func.avg(Provider.avg_deploy_time_sec),
            func.sum(Provider.cpu_available),
            func.sum(Provider.memory_available),
            func.sum(Provider.storage_available)
        )
    )
    row = result.one()
    avg_uptime = row[0] or 0
    avg_deploy_time = int(row[1]) if row[1] else 0
    total_cpu = int(row[2]) if row[2] else 0
    total_memory = int(row[3]) if row[3] else 0
    total_storage = int(row[4]) if row[4] else 0
    
    # Return mock data if no providers in DB
    if total_providers == 0:
        return ProviderStats(
            total_providers=150,
            active_providers=120,
            verified_providers=80,
            avg_uptime=99.5,
            avg_deploy_time_sec=60,
            total_cpu_available=100000,
            total_memory_available=800000,
            total_storage_available=10000000
        )
    
    return ProviderStats(
        total_providers=total_providers,
        active_providers=active_providers,
        verified_providers=verified_providers,
        avg_uptime=avg_uptime,
        avg_deploy_time_sec=avg_deploy_time,
        total_cpu_available=total_cpu,
        total_memory_available=total_memory,
        total_storage_available=total_storage
    )


@router.post("/providers/sync")
async def sync_providers():
    """Sync providers from Akash network."""
    # TODO: Implement Akash provider discovery
    # This would:
    # 1. Query Akash network for active providers
    # 2. Fetch provider attributes, pricing, and performance
    # 3. Update database with latest info
    # 4. Calculate reputation scores
    
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Provider sync not implemented in MVP"
    )
