from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # App
    APP_NAME: str = "AgentZero Launch"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://agentzero:password@localhost:5432/agentzero"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Security
    SECRET_KEY: str = "your-super-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # OAuth
    GOOGLE_CLIENT_ID: Optional[str] = None
    GOOGLE_CLIENT_SECRET: Optional[str] = None
    GITHUB_CLIENT_ID: Optional[str] = None
    GITHUB_CLIENT_SECRET: Optional[str] = None
    
    # Stripe
    STRIPE_SECRET_KEY: Optional[str] = None
    STRIPE_WEBHOOK_SECRET: Optional[str] = None
    STRIPE_PUBLISHABLE_KEY: Optional[str] = None
    
    # Akash
    AKASH_NETWORK: str = "mainnet"  # sandbox, mainnet
    AKASH_KEYRING_BACKEND: str = "test"  # test, file, os
    AKASH_WALLET_KEY: Optional[str] = None
    
    # Pricing (USD per month from PRD)
    FREE_PRICE: int = 0
    PRO_PRICE: int = 24
    TEAM_PRICE: int = 79
    ENTERPRISE_PRICE: int = 199
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
