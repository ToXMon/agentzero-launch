from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from sqlalchemy.orm import selectinload
from typing import List, Optional
from datetime import datetime
import uuid

from ..core.database import get_db
from ..models.deployment import Deployment, DeploymentStage, AgentType, ResourceProfile
from ..models.user import User
from ..schemas.deployment import (
    DeploymentCreate, DeploymentResponse, DeploymentUpdate,
    DeploymentSummary, SDLPayload, DeploymentConfig
)
from ..services.sdl_generator import SDLGenerator
from .auth import get_current_user

router = APIRouter()
sdl_generator = SDLGenerator()


@router.post("/generate-sdl")
async def generate_sdl(payload: SDLPayload):
    """Generate Akash SDL from natural language description."""
    try:
        sdl, config = sdl_generator.generate(
            description=payload.description,
            name=payload.name,
            resource_profile=payload.resource_profile,
            env_vars=payload.env_vars
        )
        return {
            "sdl": sdl,
            "config": config,
            "status": "success"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"SDL generation failed: {str(e)}"
        )


@router.post("/deployments", response_model=DeploymentResponse, status_code=status.HTTP_201_CREATED)
async def create_deployment(
    deployment_data: DeploymentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new agent deployment."""
    # Check deployment limits
    if current_user.active_deployments >= current_user.max_deployments:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Deployment limit reached ({current_user.max_deployments}). Upgrade your plan."
        )
    
    # Calculate cost based on resource profile
    cost_map = {
        ResourceProfile.LIGHT: 8,
        ResourceProfile.MEDIUM: 24,
        ResourceProfile.HEAVY: 79
    }
    monthly_cost = cost_map.get(deployment_data.resource_profile, 24)
    
    # Resource specifications
    resource_map = {
        ResourceProfile.LIGHT: (500, 1024, 5120),  # 0.5 CPU, 1Gi RAM, 5Gi storage (in MiB)
        ResourceProfile.MEDIUM: (1000, 2048, 10240),  # 1 CPU, 2Gi RAM, 10Gi storage
        ResourceProfile.HEAVY: (2000, 4096, 20480),  # 2 CPU, 4Gi RAM, 20Gi storage
    }
    cpu, memory, storage = resource_map.get(deployment_data.resource_profile, (1000, 2048, 10240))
    
    # Create deployment
    deployment = Deployment(
        user_id=current_user.id,
        name=deployment_data.name,
        description=deployment_data.description,
        agent_type=deployment_data.agent_type,
        resource_profile=deployment_data.resource_profile,
        capabilities=deployment_data.capabilities,
        env_vars=deployment_data.env_vars,
        stage=DeploymentStage.CREATED,
        cpu_units=cpu // 1000,
        memory_mib=memory,
        storage_mib=storage,
        monthly_cost_usd=monthly_cost
    )
    
    db.add(deployment)
    
    # Update user deployment count
    current_user.active_deployments += 1
    await db.commit()
    await db.refresh(deployment)
    
    return deployment


@router.get("/deployments", response_model=List[DeploymentSummary])
async def list_deployments(
    skip: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List all deployments for current user."""
    result = await db.execute(
        select(Deployment)
        .where(Deployment.user_id == current_user.id)
        .order_by(Deployment.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    deployments = result.scalars().all()
    return deployments


@router.get("/deployments/{deployment_id}", response_model=DeploymentResponse)
async def get_deployment(
    deployment_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get deployment details."""
    result = await db.execute(
        select(Deployment)
        .where(Deployment.id == uuid.UUID(deployment_id))
        .where(Deployment.user_id == current_user.id)
    )
    deployment = result.scalar_one_or_none()
    
    if not deployment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deployment not found"
        )
    
    return deployment


@router.put("/deployments/{deployment_id}", response_model=DeploymentResponse)
async def update_deployment(
    deployment_id: str,
    update_data: DeploymentUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update deployment configuration."""
    result = await db.execute(
        select(Deployment)
        .where(Deployment.id == uuid.UUID(deployment_id))
        .where(Deployment.user_id == current_user.id)
    )
    deployment = result.scalar_one_or_none()
    
    if not deployment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deployment not found"
        )
    
    # Only allow updates if not deploying or running
    if deployment.stage in [DeploymentStage.DEPLOYING, DeploymentStage.RUNNING]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot update deployment while active. Stop it first."
        )
    
    # Update fields
    if update_data.name is not None:
        deployment.name = update_data.name
    if update_data.description is not None:
        deployment.description = update_data.description
    if update_data.capabilities is not None:
        deployment.capabilities = update_data.capabilities
    if update_data.env_vars is not None:
        deployment.env_vars = update_data.env_vars
    
    await db.commit()
    await db.refresh(deployment)
    
    return deployment


@router.post("/deployments/{deployment_id}/start")
async def start_deployment(
    deployment_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Start a deployment on Akash."""
    result = await db.execute(
        select(Deployment)
        .where(Deployment.id == uuid.UUID(deployment_id))
        .where(Deployment.user_id == current_user.id)
    )
    deployment = result.scalar_one_or_none()
    
    if not deployment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deployment not found"
        )
    
    if deployment.stage == DeploymentStage.RUNNING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Deployment is already running"
        )
    
    # Update stage to deploying
    deployment.stage = DeploymentStage.DEPLOYING
    await db.commit()
    
    # TODO: Integrate with Akash provider to deploy
    # This is a placeholder for the actual Akash integration
    # In production, this would:
    # 1. Generate SDL using SDL Generator
    # 2. Create deployment on Akash via SDK
    # 3. Monitor deployment status
    # 4. Update deployment with endpoint URL and lease info
    
    return {
        "status": "deploying",
        "message": "Deployment started on Akash network",
        "deployment_id": str(deployment.id)
    }


@router.post("/deployments/{deployment_id}/stop")
async def stop_deployment(
    deployment_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Stop a deployment on Akash."""
    result = await db.execute(
        select(Deployment)
        .where(Deployment.id == uuid.UUID(deployment_id))
        .where(Deployment.user_id == current_user.id)
    )
    deployment = result.scalar_one_or_none()
    
    if not deployment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deployment not found"
        )
    
    if deployment.stage != DeploymentStage.RUNNING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Deployment is not running"
        )
    
    # Update stage to stopped
    deployment.stage = DeploymentStage.STOPPED
    await db.commit()
    
    # TODO: Close Akash lease and clean up resources
    
    return {
        "status": "stopped",
        "message": "Deployment stopped",
        "deployment_id": str(deployment.id)
    }


@router.delete("/deployments/{deployment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_deployment(
    deployment_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a deployment."""
    result = await db.execute(
        select(Deployment)
        .where(Deployment.id == uuid.UUID(deployment_id))
        .where(Deployment.user_id == current_user.id)
    )
    deployment = result.scalar_one_or_none()
    
    if not deployment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deployment not found"
        )
    
    # Stop deployment if running
    if deployment.stage == DeploymentStage.RUNNING:
        await stop_deployment(deployment_id, current_user, db)
    
    # Delete from database
    await db.execute(
        delete(Deployment).where(Deployment.id == uuid.UUID(deployment_id))
    )
    
    # Update user deployment count
    current_user.active_deployments -= 1
    await db.commit()
    
    return None


@router.get("/deployments/{deployment_id}/logs")
async def get_deployment_logs(
    deployment_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get deployment logs."""
    result = await db.execute(
        select(Deployment)
        .where(Deployment.id == uuid.UUID(deployment_id))
        .where(Deployment.user_id == current_user.id)
    )
    deployment = result.scalar_one_or_none()
    
    if not deployment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deployment not found"
    )
    
    # TODO: Stream logs from Loki or S3
    # Return placeholder for now
    return {
        "deployment_id": deployment_id,
        "logs": [
            {"timestamp": datetime.utcnow().isoformat(), "level": "info", "message": "Starting agent..."},
            {"timestamp": datetime.utcnow().isoformat(), "level": "info", "message": "Agent initialized successfully"}
        ]
    }
