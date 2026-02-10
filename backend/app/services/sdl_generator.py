"""SDL Generation Engine - Converts natural language to Akash SDL.

Core feature that abstracts Akash SDL complexity from users.
"""

import yaml
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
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


@dataclass
class AgentConfig:
    """Parsed agent configuration from user input."""
    agent_type: AgentType
    name: str
    description: str
    capabilities: List[str]
    resource_profile: ResourceProfile
    expected_load: str = "medium"
    env_vars: Dict[str, str] = None

    def __post_init__(self):
        if self.env_vars is None:
            self.env_vars = {}


@dataclass
class ResourceSpec:
    """Compute resource specifications."""
    cpu: float
    memory: str
    storage: str
    gpu: int = 0


class IntentParser:
    """Extracts agent requirements from natural language descriptions.
    
    MVP: Simple keyword-based matching
    Future: Use LLM for semantic understanding
    """
    
    KEYWORD_MAP = {
        AgentType.CHATBOT: ["chatbot", "chat", "conversation", "support", "assistant", "bot"],
        AgentType.WEB_SCRAPER: ["scraper", "scrape", "crawl", "web scraping", "extract web"],
        AgentType.DATA_ANALYZER: ["analyze", "data", "analytics", "processing", "pipeline"],
        AgentType.RAG_AGENT: ["rag", "retrieval", "knowledge base", "document search", "qa"],
    }
    
    CAPABILITY_KEYWORDS = {
        "web_scraping": ["scrape", "crawl", "web", "extract data"],
        "api_integration": ["api", "rest", "graphql", "integration"],
        "knowledge_base": ["knowledge", "rag", "documents", "qa"],
        "file_processing": ["file", "pdf", "image", "video"],
        "database": ["database", "sql", "postgres", "mongo"],
        "llm": ["llm", "openai", "claude", "gpt", "language model"],
    }
    
    @classmethod
    def parse(cls, description: str, name: str) -> AgentConfig:
        """Parse natural language description into agent config."""
        description_lower = description.lower()
        
        # Detect agent type
        agent_type = cls._detect_agent_type(description_lower)
        
        # Detect capabilities
        capabilities = cls._detect_capabilities(description_lower)
        
        # Detect resource profile
        resource_profile = cls._detect_resource_profile(description_lower)
        
        return AgentConfig(
            agent_type=agent_type,
            name=name,
            description=description,
            capabilities=capabilities,
            resource_profile=resource_profile,
        )
    
    @classmethod
    def _detect_agent_type(cls, text: str) -> AgentType:
        for agent_type, keywords in cls.KEYWORD_MAP.items():
            if any(keyword in text for keyword in keywords):
                return agent_type
        return AgentType.CUSTOM
    
    @classmethod
    def _detect_capabilities(cls, text: str) -> List[str]:
        capabilities = []
        for capability, keywords in cls.CAPABILITY_KEYWORDS.items():
            if any(keyword in text for keyword in keywords):
                capabilities.append(capability)
        return capabilities if capabilities else ["api_integration"]  # Default
    
    @classmethod
    def _detect_resource_profile(cls, text: str) -> ResourceProfile:
        if any(word in text for word in ["heavy", "large", "gpu", "high"]):
            return ResourceProfile.HEAVY
        elif any(word in text for word in ["light", "small", "minimal"]):
            return ResourceProfile.LIGHT
        return ResourceProfile.MEDIUM  # Default


class ResourceCalculator:
    """Maps resource profiles to Akash compute specifications."""
    
    PROFILES = {
        ResourceProfile.LIGHT: ResourceSpec(
            cpu=0.5,
            memory="1Gi",
            storage="5Gi"
        ),
        ResourceProfile.MEDIUM: ResourceSpec(
            cpu=1.0,
            memory="2Gi",
            storage="10Gi"
        ),
        ResourceProfile.HEAVY: ResourceSpec(
            cpu=2.0,
            memory="4Gi",
            storage="20Gi"
        ),
    }
    
    @classmethod
    def calculate(cls, profile: ResourceProfile) -> ResourceSpec:
        """Get resource spec for given profile."""
        return cls.PROFILES.get(profile, cls.PROFILES[ResourceProfile.MEDIUM])


class TemplateSelector:
    """Selects appropriate Agent Zero image and configuration template."""
    
    TEMPLATES = {
        AgentType.CHATBOT: {
            "image": "ghcr.io/agent-zero/chatbot:latest",
            "port": 8000,
            "default_capabilities": ["api_integration", "llm"],
        },
        AgentType.WEB_SCRAPER: {
            "image": "ghcr.io/agent-zero/scraper:latest",
            "port": 8000,
            "default_capabilities": ["web_scraping", "headless_browser"],
        },
        AgentType.DATA_ANALYZER: {
            "image": "ghcr.io/agent-zero/analyzer:latest",
            "port": 8000,
            "default_capabilities": ["database", "file_processing"],
        },
        AgentType.RAG_AGENT: {
            "image": "ghcr.io/agent-zero/rag:latest",
            "port": 8000,
            "default_capabilities": ["knowledge_base", "llm", "vector_db"],
        },
        AgentType.CUSTOM: {
            "image": "ghcr.io/agent-zero/framework:latest",
            "port": 8000,
            "default_capabilities": [],
        },
    }
    
    @classmethod
    def get_template(cls, agent_type: AgentType) -> Dict[str, Any]:
        """Get template for agent type."""
        return cls.TEMPLATES.get(agent_type, cls.TEMPLATES[AgentType.CUSTOM])


class SDLBuilder:
    """Builds Akash SDL manifests from configuration."""
    
    def build(self, config: AgentConfig, resources: ResourceSpec) -> str:
        """Generate Akash SDL v2.0 manifest."""
        template = TemplateSelector.get_template(config.agent_type)
        
        sdl = {
            "version": "2.0",
            "services": self._build_services(config, template, resources),
            "profiles": self._build_profiles(resources),
            "deployment": self._build_deployment(),
        }
        
        return yaml.dump(sdl, default_flow_style=False, sort_keys=False)
    
    def _build_services(self, config: AgentConfig, template: Dict, resources: ResourceSpec) -> Dict:
        """Build services section of SDL."""
        env_vars = {
            "AGENT_ID": config.name,
            "AGENT_TYPE": config.agent_type.value,
            "CAPABILITIES": ",".join(config.capabilities),
            "LOG_LEVEL": "info",
            **config.env_vars
        }
        
        return {
            "agent-zero": {
                "image": template["image"],
                "command": ["/app/start", "--config", "/.agent-zero/config.json"],
                "expose": [
                    {
                        "port": template["port"],
                        "as": 80,
                        "to": {"global": True}
                    }
                ],
                "env": [f"{k}={v}" for k, v in env_vars.items()],
                "resources": {
                    "cpu": {"units": resources.cpu},
                    "memory": {"size": resources.memory},
                    "storage": {"size": resources.storage},
                }
            }
        }
    
    def _build_profiles(self, resources: ResourceSpec) -> Dict:
        """Build compute and placement profiles."""
        return {
            "compute": {
                "agent-zero-profile": {
                    "resources": {
                        "cpu": {"units": resources.cpu},
                        "memory": {"size": resources.memory},
                        "storage": {"size": resources.storage},
                    }
                }
            },
            "placement": {
                "akash": {
                    "pricing": {
                        "agent-zero-profile": {
                            "denom": "uakt",
                            "amount": self._calculate_pricing(resources)
                        }
                    }
                }
            }
        }
    
    def _build_deployment(self) -> Dict:
        """Build deployment section."""
        return {
            "agent-zero": {
                "akash": {
                    "profile": "agent-zero-profile",
                    "count": 1
                }
            }
        }
    
    def _calculate_pricing(self, resources: ResourceSpec) -> int:
        """Calculate uakt amount per block based on resources."""
        # Sensible defaults: 1000 uakt per CPU, 500 per GiB memory, 100 per GiB storage
        cpu_cost = int(resources.cpu * 1000)
        mem_gib = float(resources.memory.replace("Gi", ""))
        storage_gib = float(resources.storage.replace("Gi", ""))
        memory_cost = int(mem_gib * 500)
        storage_cost = int(storage_gib * 100)
        
        return cpu_cost + memory_cost + storage_cost


class SDLValidator:
    """Validates generated SDL for correctness."""
    
    REQUIRED_KEYS = ["version", "services", "profiles", "deployment"]
    
    def validate(self, sdl: str) -> tuple[bool, Optional[str]]:
        """Validate SDL. Returns (is_valid, error_message)."""
        try:
            parsed = yaml.safe_load(sdl)
        except yaml.YAMLError as e:
            return False, f"Invalid YAML: {str(e)}"
        
        # Check required keys
        for key in self.REQUIRED_KEYS:
            if key not in parsed:
                return False, f"Missing required key: {key}"
        
        # Validate version
        if parsed["version"] != "2.0":
            return False, f"Unsupported SDL version: {parsed['version']}"
        
        # Validate services
        if not parsed["services"]:
            return False, "No services defined"
        
        # Validate profiles
        if not parsed.get("profiles", {}).get("compute"):
            return False, "No compute profile defined"
        
        return True, None


class SDLGenerator:
    """Main SDL generation orchestrator."""
    
    def __init__(self):
        self.intent_parser = IntentParser()
        self.resource_calculator = ResourceCalculator()
        self.template_selector = TemplateSelector()
        self.sdl_builder = SDLBuilder()
        self.validator = SDLValidator()
    
    def generate(
        self,
        description: str,
        name: str,
        resource_profile: Optional[ResourceProfile] = None,
        env_vars: Optional[Dict[str, str]] = None,
    ) -> tuple[str, AgentConfig]:
        """Generate SDL from natural language description.
        
        Returns:
            tuple[SDL string, Parsed AgentConfig]
        """
        # Parse user intent
        config = self.intent_parser.parse(description, name)
        
        # Override resource profile if specified
        if resource_profile:
            config.resource_profile = resource_profile
        
        # Add custom env vars
        if env_vars:
            config.env_vars.update(env_vars)
        
        # Calculate resources
        resources = self.resource_calculator.calculate(config.resource_profile)
        
        # Build SDL
        sdl = self.sdl_builder.build(config, resources)
        
        # Validate
        is_valid, error = self.validator.validate(sdl)
        if not is_valid:
            raise ValueError(f"SDL validation failed: {error}")
        
        return sdl, config
