from sqlalchemy import Column, String, DateTime, Enum as SQLEnum, JSON, ForeignKey, Integer, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
import enum

from ..core.database import Base


class DeploymentStage(str, enum.Enum):
    CREATED = "created"
    CONFIGURING = "configuring"
    DEPLOYING = "deploying"
    RUNNING = "running"
    STOPPED = "stopped"
    FAILED = "failed"


class AgentType(str, enum.Enum):
    CHATBOT = "chatbot"
    WEB_SCRAPER = "web_scraper"
    DATA_ANALYZER = "data_analyzer"
    RAG_AGENT = "rag_agent"
    CUSTOM = "custom"


class ResourceProfile(str, enum.Enum):
    LIGHT = "light"      # 0.5 CPU, 1Gi RAM, 5Gi storage
    MEDIUM = "medium"    # 1 CPU, 2Gi RAM, 10Gi storage
    HEAVY = "heavy"      # 2 CPU, 4Gi RAM, 20Gi storage
    CUSTOM = "custom"


class Deployment(Base):
    __tablename__ = "deployments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    
    # Agent configuration
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    agent_type = Column(SQLEnum(AgentType), default=AgentType.CUSTOM)
    resource_profile = Column(SQLEnum(ResourceProfile), default=ResourceProfile.MEDIUM)
    
    # Agent capabilities (from PRD)
    capabilities = Column(JSON, default=list)  # e.g., ["web_scraping", "knowledge_base"]
    
    # Configuration
    config = Column(JSON, default=dict)  # Full agent configuration
    env_vars = Column(JSON, default=dict)  # Environment variables
    
    # Akash deployment details
    akash_dseq = Column(String, nullable=True, index=True)  # Deployment sequence
    akash_gseq = Column(Integer, nullable=True)  # Group sequence
    akash_oseq = Column(Integer, nullable=True)  # Order sequence
    provider_uri = Column(String, nullable=True)  # Selected provider
    lease_status = Column(String, nullable=True)  # Akash lease status
    
    # Deployment state
    stage = Column(SQLEnum(DeploymentStage), default=DeploymentStage.CREATED)
    endpoint_url = Column(String, nullable=True)  # Public URL when running
    health_status = Column(String, default="unknown")  # health, unhealthy, unknown
    
    # Resource allocation
    cpu_units = Column(Integer, default=1)
    memory_mib = Column(Integer, default=2048)
    storage_mib = Column(Integer, default=10240)
    
    # Billing
    cost_uakt_per_hour = Column(Integer, nullable=True)  # Akash cost
    monthly_cost_usd = Column(Integer, default=8)  # Estimated monthly cost
    
    # Logs and metrics
    log_stream_url = Column(String, nullable=True)
    metrics_url = Column(String, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    deployed_at = Column(DateTime(timezone=True), nullable=True)
    last_heartbeat = Column(DateTime(timezone=True), nullable=True)

    def __repr__(self):
        return f"<Deployment {self.name} ({self.stage})>"
