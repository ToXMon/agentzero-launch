import sys
sys.path.insert(0, '.')

from app.services.sdl_generator import (
    SDLGenerator,
    ResourceProfile,
    AgentType,
    ImageValidator,
    ResourceValidator
)

print("=== Testing SDL Generator Anti-Fragile Features ===\n")

# Test 1: Image validation
print("Test 1: Image Validator - Reject :latest")
validator = ImageValidator()

valid, msg = validator.validate("ghcr.io/agent-zero/chatbot:1.0.0")
print(f"  Valid image with explicit tag: {valid} - {msg if not valid else 'OK'}")

valid, msg = validator.validate("ghcr.io/agent-zero/chatbot:latest")
print(f"  Invalid :latest tag: {not valid} - {msg if not valid else 'FAIL'}")

# Test 2: Resource validation
print("\nTest 2: Resource Validator - Enforce limits")
rv = ResourceValidator()

valid, msg = rv.validate_cpu(1.0)
print(f"  Valid CPU (1.0): {valid} - {msg if not valid else 'OK'}")

valid, msg = rv.validate_cpu(150.0)
print(f"  Invalid CPU (150.0): {not valid} - {msg if not valid else 'FAIL'}")

valid, msg = rv.validate_memory("2Gi")
print(f"  Valid memory (2Gi): {valid} - {msg if not valid else 'OK'}")

# Test 3: SDL Generation
print("\nTest 3: Generate SDL for different agent types")
generator = SDLGenerator()

agent_configs = [
    ("A chatbot for customer support", "test-chatbot", AgentType.CHATBOT),
    ("Web scraper for data collection", "test-scraper", AgentType.WEB_SCRAPER),
    ("Data analyzer for logs", "test-analyzer", AgentType.DATA_ANALYZER),
]

for desc, name, expected_type in agent_configs:
    try:
        sdl, config = generator.generate(desc, name)
        print(f"  ✓ {name}: Generated SDL for {config.agent_type}")
        
        # Check SDL contains key sections
        if "version" in sdl and "services" in sdl and "profiles" in sdl:
            print(f"    ✓ SDL structure valid")
        
        # Check for :latest (should not be present)
        if ":latest" in sdl:
            print(f"    ✗ ERROR: :latest tag found in generated SDL!")
        else:
            print(f"    ✓ No :latest tags (Akash compliant)")
            
        # Check for health checks
        if "health" in sdl or "liveness" in sdl or "readiness" in sdl:
            print(f"    ✓ Health checks present")
        else:
            print(f"    ✗ WARNING: No health checks found")
            
    except Exception as e:
        print(f"  ✗ {name}: Failed - {str(e)}")

# Test 4: Resource profiles
print("\nTest 4: Resource Profiles")
for profile in [ResourceProfile.LIGHT, ResourceProfile.MEDIUM, ResourceProfile.HEAVY]:
    try:
        sdl, config = generator.generate(
            description="Test agent",
            name=f"test-{profile.value}",
            resource_profile=profile
        )
        print(f"  ✓ {profile.value}: SDL generated")
    except Exception as e:
        print(f"  ✗ {profile.value}: Failed - {str(e)}")

print("\n=== Verification Complete ===")
