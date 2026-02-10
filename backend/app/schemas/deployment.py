from pydantic import BaseModel, Field, HttpUrl
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum


class AgentType(str, Enum):
    CHATBOT = "chatbot"
    WEB_SCRAPER = "web_scraper"
    DATA_ANALYZER = "data_analyzer"
    RAG_AGENT = "rag_agent"
    CUSTOM = "custom"


class ResourceProfile(str, Enum):
    LIGHT = "light"      # 0.5 CPU, 1Gi RAM, 5Gi storage
    MEDIUM = "medium"    # 1 CPU, 2Gi RAM, 10Gi storage
    HEAVY = "heavy"      # 2 CPU, 4Gi RAM, 20Gi storage
    CUSTOM = "custom"


class DeploymentStage(str, Enum):
    CREATED = "created"
    CONFIGURING = "configuring"
    DEPLOYING = "deploying"
    RUNNING = "running"
    STOPPED = "stopped"
    FAILED = "failed"


class DeploymentConfig(BaseModel):
    """Agent-specific configuration."""
    agent_type: AgentType
    capabilities: List[str] = Field(default_factory=list)
    env_vars: Dict[str, str] = Field(default_factory=dict)
    custom_config: Dict[str, Any] = Field(default_factory=dict)


class DeploymentCreate(BaseModel):
    """Request to create a new deployment."""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    agent_type: AgentType = AgentType.CUSTOM
    resource_profile: ResourceProfile = ResourceProfile.MEDIUM
    capabilities: List[str] = Field(default_factory=list)
    env_vars: Dict[str, str] = Field(default_factory=dict)
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "customer-support-bot",
                "description": "AI customer support agent with web scraping",
                "agent_type": "chatbot",
                "resource_profile": "medium",
                "capabilities": ["web_scraping", "knowledge_base"],
                "env_vars": {"OPENAI_API_KEY": "sk-..."}
            }
        }


class DeploymentUpdate(BaseModel):
    """Update existing deployment."""
    name: Optional[str] = None
    description: Optional[str] = None
    capabilities: Optional[List[str]] = None
    env_vars: Optional[Dict[str, str]] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "updated-name",
                "capabilities": ["web_scraping", "knowledge_base", "api_integration"]
            }
        }


class DeploymentResponse(BaseModel):
    """Full deployment details."""
    id: str
    user_id: str
    name: str
    description: Optional[str]
    agent_type: AgentType
    resource_profile: ResourceProfile
    capabilities: List[str]
    
    # Akash details
    akash_dseq: Optional[str] = None
    provider_uri: Optional[str] = None
    
    # State
    stage: DeploymentStage
    endpoint_url: Optional[HttpUrl] = None
    health_status: str
    
    # Resources
    cpu_units: int
    memory_mib: int
    storage_mib: int
    
    # Cost
    monthly_cost_usd: int
    
    # Timestamps
    created_at: datetime
    updated_at: datetime
    deployed_at: Optional[datetime] = None
    last_heartbeat: Optional[datetime] = None

    class Config:
        from_attributes = True


class DeploymentSummary(BaseModel):
    """Lightweight deployment list item."""
    id: str
    name: str
    agent_type: AgentType
    stage: DeploymentStage
    health_status: str
    monthly_cost_usd: int
    created_at: datetime

    class Config:
        from_attributes = True


class SDLPayload(BaseModel):
    """Request to generate SDL from natural language."""
    description: str
    name: str
    resource_profile: Optional[ResourceProfile] = None
    env_vars: Optional[Dict[str, str]] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "description": "Customer support bot with web scraping and knowledge base capabilities",
                "name": "support-bot"
            }
        }
