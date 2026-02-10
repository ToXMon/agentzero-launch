"""SDL Generation Engine - Converts natural language to Akash SDL.

Core feature that abstracts Akash SDL complexity from users.
Anti-fragile implementation with validation, fallbacks, and error handling.
"""

import yaml
import re
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import time


class SDLGenerationError(Exception):
    """Base exception for SDL generation errors."""
    pass


class ImageValidationError(SDLGenerationError):
    """Raised when image validation fails."""
    pass


class ResourceValidationError(SDLGenerationError):
    """Raised when resource validation fails."""
    pass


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


class ImageValidator:
    """Validates container image references following Akash best practices."""
    
    @staticmethod
    def validate_image_reference(image: str) -> Tuple[bool, Optional[str]]:
        """Validate image reference has explicit tag (not :latest).
        
        Returns:
            tuple[is_valid, error_message]
        """
        if not image:
            return False, "Image reference cannot be empty"
        
        # Check for :latest tag (violates Akash best practices)
        if image.endswith(":latest"):
            return False, f"Image uses :latest tag which breaks reproducibility: {image}"
        
        # Check if image has any tag at all
        if ":" not in image:
            return False, f"Image reference must have explicit version tag: {image}"
        
        # Extract tag and validate it's not 'latest'
        parts = image.split(":")
        if len(parts) != 2:
            return False, f"Invalid image reference format: {image}"
        
        tag = parts[1]
        if tag.lower() == "latest":
            return False, f"Image uses :latest tag which breaks reproducibility: {image}"
        
        # Validate tag follows semantic versioning or reasonable format
        # Accept formats like: 1.0.0, v1.2.3, alpine3.18, etc.
        tag_pattern = r'^[a-zA-Z0-9._+-]+$'
        if not re.match(tag_pattern, tag):
            return False, f"Image tag contains invalid characters: {tag}"
        
        return True, None
    
    @staticmethod
    def validate_image_name(image: str) -> Tuple[bool, Optional[str]]:
        """Validate image name format (repository/image:tag)."""
        # Minimum format: image:tag
        if "/" not in image:
            # Single image name like nginx:1.25.3
            if ":" not in image:
                return False, f"Image must have tag: {image}"
            return True, None
        
        # Full format like registry/namespace/image:tag
        parts = image.split("/")
        if len(parts) < 2:
            return False, f"Invalid image format: {image}"
        
        # Check that last part has tag
        image_with_tag = parts[-1]
        if ":" not in image_with_tag:
            return False, f"Image must have explicit tag: {image}"
        
        return True, None
    
    @classmethod
    def validate(cls, image: str) -> Tuple[bool, Optional[str]]:
        """Full image validation."""
        # Validate format
        is_valid, error = cls.validate_image_name(image)
        if not is_valid:
            return False, error
        
        # Validate no :latest tag
        is_valid, error = cls.validate_image_reference(image)
        if not is_valid:
            return False, error
        
        return True, None


class ResourceValidator:
    """Validates resource specifications are reasonable."""
    
    MAX_CPU_UNITS = 100.0
    MAX_MEMORY_GIB = 1024.0  # 1 TiB max
    MAX_STORAGE_GIB = 10240.0  # 10 TiB max
    MIN_CPU_UNITS = 0.1
    MIN_MEMORY_GIB = 0.1  # 100MiB min
    MIN_STORAGE_GIB = 1.0  # 1GiB min
    
    @classmethod
    def validate_cpu(cls, cpu: float) -> Tuple[bool, Optional[str]]:
        """Validate CPU units are within reasonable bounds."""
        if not isinstance(cpu, (int, float)):
            return False, f"CPU must be numeric, got {type(cpu)}"
        
        if cpu < cls.MIN_CPU_UNITS:
            return False, f"CPU units {cpu} below minimum {cls.MIN_CPU_UNITS}"
        
        if cpu > cls.MAX_CPU_UNITS:
            return False, f"CPU units {cpu} exceeds maximum {cls.MAX_CPU_UNITS}"
        
        return True, None
    
    @classmethod
    def _parse_memory_size(cls, size_str: str) -> float:
        """Parse memory/storage size string to GiB."""
        size_str = size_str.strip()
        
        # Handle different units
        if size_str.endswith("Gi"):
            return float(size_str[:-2])
        elif size_str.endswith("Mi"):
            return float(size_str[:-2]) / 1024.0
        elif size_str.endswith("Ti"):
            return float(size_str[:-2]) * 1024.0
        else:
            # Assume numeric (invalid but for parsing)
            return float(size_str)
    
    @classmethod
    def validate_memory(cls, memory: str) -> Tuple[bool, Optional[str]]:
        """Validate memory is within reasonable bounds."""
        try:
            memory_gib = cls._parse_memory_size(memory)
        except (ValueError, TypeError) as e:
            return False, f"Invalid memory format '{memory}': {str(e)}"
        
        if memory_gib < cls.MIN_MEMORY_GIB:
            return False, f"Memory {memory} below minimum {cls.MIN_MEMORY_GIB}Gi"
        
        if memory_gib > cls.MAX_MEMORY_GIB:
            return False, f"Memory {memory} exceeds maximum {cls.MAX_MEMORY_GIB}Gi"
        
        return True, None
    
    @classmethod
    def validate_storage(cls, storage: str) -> Tuple[bool, Optional[str]]:
        """Validate storage is within reasonable bounds."""
        try:
            storage_gib = cls._parse_memory_size(storage)
        except (ValueError, TypeError) as e:
            return False, f"Invalid storage format '{storage}': {str(e)}"
        
        if storage_gib < cls.MIN_STORAGE_GIB:
            return False, f"Storage {storage} below minimum {cls.MIN_STORAGE_GIB}Gi"
        
        if storage_gib > cls.MAX_STORAGE_GIB:
            return False, f"Storage {storage} exceeds maximum {cls.MAX_STORAGE_GIB}Gi"
        
        return True, None
    
    @classmethod
    def validate_resources(cls, resources: ResourceSpec) -> Tuple[bool, Optional[str]]:
        """Validate all resources."""
        # Validate CPU
        is_valid, error = cls.validate_cpu(resources.cpu)
        if not is_valid:
            return False, f"CPU validation failed: {error}"
        
        # Validate memory
        is_valid, error = cls.validate_memory(resources.memory)
        if not is_valid:
            return False, f"Memory validation failed: {error}"
        
        # Validate storage
        is_valid, error = cls.validate_storage(resources.storage)
        if not is_valid:
            return False, f"Storage validation failed: {error}"
        
        return True, None


class TemplateSelector:
    """Selects appropriate Agent Zero image and configuration template.
    
    Anti-fragile implementation with fallback images and validation.
    NEVER uses :latest tags per Akash best practices.
    """
    
    # Template definitions with primary and fallback images
    # All images use explicit version tags for reproducibility
    TEMPLATES = {
        AgentType.CHATBOT: {
            "image": "ghcr.io/agent-zero/chatbot:1.0.0",
            "fallback_images": ["ghcr.io/agent-zero/chatbot:v1.0.0", "ghcr.io/agent-zero/framework:1.0.0"],
            "port": 8000,
            "default_capabilities": ["api_integration", "llm"],
        },
        AgentType.WEB_SCRAPER: {
            "image": "ghcr.io/agent-zero/scraper:1.0.0",
            "fallback_images": ["ghcr.io/agent-zero/scraper:v1.0.0", "ghcr.io/agent-zero/framework:1.0.0"],
            "port": 8000,
            "default_capabilities": ["web_scraping", "headless_browser"],
        },
        AgentType.DATA_ANALYZER: {
            "image": "ghcr.io/agent-zero/analyzer:1.0.0",
            "fallback_images": ["ghcr.io/agent-zero/analyzer:v1.0.0", "ghcr.io/agent-zero/framework:1.0.0"],
            "port": 8000,
            "default_capabilities": ["database", "file_processing"],
        },
        AgentType.RAG_AGENT: {
            "image": "ghcr.io/agent-zero/rag:1.0.0",
            "fallback_images": ["ghcr.io/agent-zero/rag:v1.0.0", "ghcr.io/agent-zero/framework:1.0.0"],
            "port": 8000,
            "default_capabilities": ["knowledge_base", "llm", "vector_db"],
        },
        AgentType.CUSTOM: {
            "image": "ghcr.io/agent-zero/framework:1.0.0",
            "fallback_images": ["ghcr.io/agent-zero/framework:v1.0.0"],
            "port": 8000,
            "default_capabilities": [],
        },
    }
    
    def __init__(self):
        self.image_validator = ImageValidator()
        self.resource_validator = ResourceValidator()
    
    def get_template(self, agent_type: AgentType) -> Dict[str, Any]:
        """Get template for agent type."""
        template = self.TEMPLATES.get(agent_type, self.TEMPLATES[AgentType.CUSTOM])
        
        # Validate primary image
        is_valid, error = self.image_validator.validate(template["image"])
        if not is_valid:
            raise ImageValidationError(f"Invalid primary image: {error}")
        
        # Validate fallback images
        for fallback_image in template.get("fallback_images", []):
            is_valid, error = self.image_validator.validate(fallback_image)
            if not is_valid:
                raise ImageValidationError(f"Invalid fallback image {fallback_image}: {error}")
        
        return template
    
    def get_fallback_image(self, agent_type: AgentType, failed_image: str) -> Optional[str]:
        """Get a fallback image for the given agent type.
        
        Returns:
            First fallback image that differs from failed_image, or None.
        """
        template = self.TEMPLATES.get(agent_type, self.TEMPLATES[AgentType.CUSTOM])
        
        for fallback_image in template.get("fallback_images", []):
            if fallback_image != failed_image:
                return fallback_image
        
        return None


class SDLBuilder:
    """Builds Akash SDL manifests from configuration.
    
    Anti-fragile implementation with health checks and validation.
    """
    
    def __init__(self):
        self.template_selector = TemplateSelector()
    
    def build(self, config: AgentConfig, resources: ResourceSpec) -> str:
        """Generate Akash SDL v2.0 manifest with health checks."""
        template = self.template_selector.get_template(config.agent_type)
        
        # Validate resources before building
        is_valid, error = ResourceValidator.validate_resources(resources)
        if not is_valid:
            raise ResourceValidationError(error)
        
        sdl = {
            "version": "2.0",
            "services": self._build_services(config, template, resources),
            "profiles": self._build_profiles(resources),
            "deployment": self._build_deployment(),
        }
        
        return yaml.dump(sdl, default_flow_style=False, sort_keys=False)
    
    def _build_services(self, config: AgentConfig, template: Dict, resources: ResourceSpec) -> Dict:
        """Build services section of SDL with health checks."""
        env_vars = {
            "AGENT_ID": config.name,
            "AGENT_TYPE": config.agent_type.value,
            "CAPABILITIES": ",".join(config.capabilities),
            "LOG_LEVEL": "info",
            **config.env_vars
        }
        
        service_def = {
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
        
        # Add health check based on agent type
        health_check = self._build_health_check(config, template)
        if health_check:
            service_def["params"] = {"health": health_check}
        
        return {
            "agent-zero": service_def
        }
    
    def _build_health_check(self, config: AgentConfig, template: Dict) -> Optional[Dict]:
        """Build appropriate health check based on agent type."""
        port = template["port"]
        
        # Health check strategy based on agent type
        if config.agent_type in [AgentType.CHATBOT, AgentType.RAG_AGENT]:
            # HTTP health check for API-based agents
            return {
                "test": {
                    "http": {
                        "url": f"http://localhost:{port}/health",
                        "headers": {"Content-Type": "application/json"}
                    }
                },
                "interval": "30s",
                "timeout": "10s",
                "failure_threshold": 3,
                "success_threshold": 1
            }
        elif config.agent_type == AgentType.WEB_SCRAPER:
            # TCP check for web scraper (may not have HTTP endpoint)
            return {
                "test": {
                    "tcp": {
                        "port": port
                    }
                },
                "interval": "30s",
                "timeout": "10s",
                "failure_threshold": 3,
                "success_threshold": 1
            }
        elif config.agent_type == AgentType.DATA_ANALYZER:
            # Exec-based check for batch processing agents
            return {
                "test": {
                    "exec": {
                        "command": ["pgrep", "-f", "agent-zero"]
                    }
                },
                "interval": "60s",
                "timeout": "10s",
                "failure_threshold": 3,
                "success_threshold": 1
            }
        else:
            # Default: HTTP health check for custom agents
            return {
                "test": {
                    "http": {
                        "url": f"http://localhost:{port}/health",
                        "headers": {"Content-Type": "application/json"}
                    }
                },
                "interval": "30s",
                "timeout": "10s",
                "failure_threshold": 3,
                "success_threshold": 1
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
    """Validates generated SDL for correctness.
    
    Enhanced validation with image and resource checks.
    """
    
    REQUIRED_KEYS = ["version", "services", "profiles", "deployment"]
    
    def __init__(self):
        self.image_validator = ImageValidator()
        self.resource_validator = ResourceValidator()
    
    def validate(self, sdl: str) -> Tuple[bool, Optional[str]]:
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
        
        # Validate images in services (anti-fragile: check for :latest tags)
        for service_name, service_def in parsed["services"].items():
            image = service_def.get("image")
            if image:
                is_valid, error = self.image_validator.validate(image)
                if not is_valid:
                    return False, f"Service '{service_name}': {error}"
        
        # Validate profiles
        if not parsed.get("profiles", {}).get("compute"):
            return False, "No compute profile defined"
        
        # Validate resources in compute profiles (anti-fragile: check resource limits)
        for profile_name, profile_def in parsed["profiles"].get("compute", {}).items():
            resources = profile_def.get("resources", {})
            if resources:
                cpu = resources.get("cpu", {}).get("units", 0)
                memory = resources.get("memory", {}).get("size", "0Gi")
                storage = resources.get("storage", {}).get("size", "0Gi")
                
                # Create temp ResourceSpec for validation
                resource_spec = ResourceSpec(cpu=cpu, memory=memory, storage=storage)
                is_valid, error = self.resource_validator.validate_resources(resource_spec)
                if not is_valid:
                    return False, f"Profile '{profile_name}': {error}"
        
        return True, None


class SDLGenerator:
    """Main SDL generation orchestrator.
    
    Anti-fragile implementation with:
    - Image validation and fallback mechanisms
    - Resource limit checks
    - Health check validation
    - Comprehensive error handling
    - Retry logic for transient failures
    """
    
    def __init__(self):
        self.intent_parser = IntentParser()
        self.resource_calculator = ResourceCalculator()
        self.template_selector = TemplateSelector()
        self.sdl_builder = SDLBuilder()
        self.validator = SDLValidator()
        self._max_retries = 3
        self._retry_delay = 0.5  # seconds
    
    def generate(
        self,
        description: str,
        name: str,
        resource_profile: Optional[ResourceProfile] = None,
        env_vars: Optional[Dict[str, str]] = None,
    ) -> Tuple[str, AgentConfig]:
        """Generate SDL from natural language description.
        
        Anti-fragile implementation with validation and error handling.
        
        Args:
            description: Natural language description of agent requirements
            name: Name for the agent deployment
            resource_profile: Optional explicit resource profile
            env_vars: Optional additional environment variables
        
        Returns:
            tuple[SDL string, Parsed AgentConfig]
        
        Raises:
            SDLGenerationError: If SDL generation fails
            ImageValidationError: If image validation fails
            ResourceValidationError: If resource validation fails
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
        
        # Validate resources before building (anti-fragile pre-check)
        is_valid, error = ResourceValidator.validate_resources(resources)
        if not is_valid:
            raise ResourceValidationError(f"Resource validation failed: {error}")
        
        # Validate image tags (anti-fragile pre-check)
        template = self.template_selector.get_template(config.agent_type)
        is_valid, error = ImageValidator().validate(template["image"])
        if not is_valid:
            raise ImageValidationError(f"Image validation failed: {error}")
        
        # Build SDL with retry logic for transient failures
        last_error = None
        for attempt in range(self._max_retries):
            try:
                sdl = self.sdl_builder.build(config, resources)
                
                # Validate generated SDL
                is_valid, error = self.validator.validate(sdl)
                if not is_valid:
                    raise SDLGenerationError(f"SDL validation failed: {error}")
                
                # If we get here, success!
                return sdl, config
                
            except (SDLGenerationError, ImageValidationError, ResourceValidationError) as e:
                # These are validation errors - no point retrying
                raise
            except Exception as e:
                # Transient errors - retry with exponential backoff
                last_error = e
                if attempt < self._max_retries - 1:
                    time.sleep(self._retry_delay * (2 ** attempt))
                else:
                    raise SDLGenerationError(
                        f"Failed to generate SDL after {self._max_retries} attempts: {str(last_error)}"
                    ) from last_error
        
        # Should never reach here
        raise SDLGenerationError("Unexpected error in SDL generation")
    
    def generate_with_fallback(
        self,
        description: str,
        name: str,
        resource_profile: Optional[ResourceProfile] = None,
        env_vars: Optional[Dict[str, str]] = None,
    ) -> Tuple[str, AgentConfig, bool]:
        """Generate SDL with automatic fallback image selection.
        
        This method will try alternative images if the primary image fails validation.
        
        Returns:
            tuple[SDL string, AgentConfig, used_fallback: bool]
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
        
        # Try primary image first
        try:
            sdl, config = self.generate(description, name, resource_profile, env_vars)
            return sdl, config, False
        except ImageValidationError as e:
            # Try fallback images
            template = self.template_selector.get_template(config.agent_type)
            primary_image = template["image"]
            
            for fallback_image in template.get("fallback_images", []):
                if fallback_image != primary_image:
                    try:
                        # Temporarily replace the image
                        template["image"] = fallback_image
                        sdl, config = self.generate(description, name, resource_profile, env_vars)
                        # Restore original image
                        template["image"] = primary_image
                        return sdl, config, True
                    except Exception:
                        # Continue to next fallback
                        template["image"] = primary_image
                        continue
            
            # No fallback worked
            raise SDLGenerationError(
                f"Primary and all fallback images failed: {str(e)}"
            ) from e
