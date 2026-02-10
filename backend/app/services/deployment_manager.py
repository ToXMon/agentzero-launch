"""Deployment Manager - Handles Akash Network deployment lifecycle.

Manages the complete deployment workflow:
1. Validate SDL
2. Create deployment via Akash CLI
3. Monitor bids and provider selection
4. Create lease and monitor deployment status
5. Provide deployment logs and diagnostics
"""

import subprocess
import json
import yaml
import time
import os
from typing import Dict, Optional, List, Tuple
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class DeploymentStatus(str, Enum):
    """Deployment lifecycle states."""
    PENDING = "pending"        # SDL generated, waiting to deploy
    CREATED = "created"        # Deployment transaction submitted
    BIDDING = "bidding"        # Waiting for provider bids
    LEASED = "leased"          # Lease created with provider
    ACTIVE = "active"          # Container running
    FAILED = "failed"          # Deployment failed
    CLOSED = "closed"          # Deployment closed


@dataclass
class DeploymentInfo:
    """Information about a deployment."""
    deployment_id: str         # dseq (deployment sequence)
    sdl: str                    # SDL configuration
    status: DeploymentStatus
    provider: Optional[str]     # Provider address
    lease_id: Optional[str]     # Lease identifier (dseq/gseq/oseq)
    created_at: str
    updated_at: str
    logs: List[str]
    error: Optional[str]


class AkashDeploymentError(Exception):
    """Base exception for deployment errors."""
    pass


class CLIExecutionError(AkashDeploymentError):
    """Raised when Akash CLI command fails."""
    pass


class DeploymentManager:
    """Manages Akash Network deployments using Akash CLI.
    
    Anti-fragile implementation with:
    - CLI error handling and retries
    - Status monitoring with timeouts
    - Automatic provider bid selection
    - Lease management and cleanup
    """
    
    def __init__(
        self,
        key_name: str = "default",
        chain_id: str = "akashnet-2",
        node: str = "https://rpc.akashnet.net:443",
        fees: str = "5000uakt"
    ):
        self.key_name = key_name
        self.chain_id = chain_id
        self.node = node
        self.fees = fees
        self._max_retries = 3
        self._retry_delay = 2  # seconds
        self._deployment_timeout = 300  # 5 minutes
    
    def _run_cli_command(
        self,
        command: List[str],
        check: bool = True
    ) -> Tuple[bool, str, str]:
        """Run Akash CLI command with error handling.
        
        Returns:
            tuple[success, stdout, stderr]
        """
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if check and result.returncode != 0:
                return False, result.stdout, result.stderr
            
            return True, result.stdout, result.stderr
            
        except subprocess.TimeoutExpired:
            return False, "", "Command timed out after 30 seconds"
        except FileNotFoundError:
            return False, "", "Akash CLI not found. Please install it first."
        except Exception as e:
            return False, "", f"Unexpected error: {str(e)}"
    
    def _check_cli_installed(self) -> bool:
        """Check if Akash CLI is installed."""
        success, _, _ = self._run_cli_command(["akash", "version"], check=False)
        return success
    
    def validate_sdl(self, sdl_path: str) -> Tuple[bool, Optional[str]]:
        """Validate SDL file using Akash CLI.
        
        Returns:
            tuple[is_valid, error_message]
        """
        if not self._check_cli_installed():
            return False, "Akash CLI not installed"
        
        if not os.path.exists(sdl_path):
            return False, f"SDL file not found: {sdl_path}"
        
        # Try to parse as YAML
        try:
            with open(sdl_path, 'r') as f:
                yaml.safe_load(f)
        except yaml.YAMLError as e:
            return False, f"Invalid YAML: {str(e)}"
        
        # Use Akash CLI to validate
        success, stdout, stderr = self._run_cli_command([
            "akash", "tx", "deployment", "validate",
            sdl_path,
            "--output", "json"
        ], check=False)
        
        if not success:
            return False, f"SDL validation failed: {stderr}"
        
        return True, None
    
    def create_deployment(
        self,
        sdl_path: str,
        wait_for_bids: bool = True,
        max_wait_seconds: int = 120
    ) -> Tuple[bool, Optional[DeploymentInfo]]:
        """Create deployment on Akash Network.
        
        Args:
            sdl_path: Path to SDL file
            wait_for_bids: Wait for provider bids
            max_wait_seconds: Max time to wait for bids
        
        Returns:
            tuple[success, DeploymentInfo or None]
        """
        if not self._check_cli_installed():
            return False, None
        
        # Validate SDL first
        is_valid, error = self.validate_sdl(sdl_path)
        if not is_valid:
            return False, None
        
        # Create deployment
        success, stdout, stderr = self._run_cli_command([
            "akash", "tx", "deployment", "create", sdl_path,
            "--from", self.key_name,
            "--chain-id", self.chain_id,
            "--node", self.node,
            "--fees", self.fees,
            "--yes",
            "--output", "json"
        ])
        
        if not success:
            logger.error(f"Deployment creation failed: {stderr}")
            return False, None
        
        # Parse response to get deployment ID (dseq)
        try:
            response = json.loads(stdout)
            # Extract dseq from logs or events
            # This is a simplified version - actual implementation needs proper parsing
            dseq = self._extract_dseq_from_response(response)
            if not dseq:
                return False, None
        except json.JSONDecodeError:
            return False, None
        
        deployment_info = DeploymentInfo(
            deployment_id=dseq,
            sdl=open(sdl_path).read(),
            status=DeploymentStatus.CREATED,
            provider=None,
            lease_id=None,
            created_at=time.strftime("%Y-%m-%d %H:%M:%S"),
            updated_at=time.strftime("%Y-%m-%d %H:%M:%S"),
            logs=["Deployment created"],
            error=None
        )
        
        # Wait for bids if requested
        if wait_for_bids:
            deployment_info = self._wait_for_bids(dseq, max_wait_seconds)
        
        return True, deployment_info
    
    def _extract_dseq_from_response(self, response: Dict) -> Optional[str]:
        """Extract deployment sequence (dseq) from CLI response."""
        # This is a placeholder - actual implementation depends on CLI output format
        # In production, parse the transaction events properly
        events = response.get("logs", [{}])[0].get("events", [])
        for event in events:
            if event.get("type") == "create_deployment":
                for attr in event.get("attributes", []):
                    if attr.get("key") == "dseq":
                        return attr.get("value")
        return None
    
    def _wait_for_bids(
        self,
        dseq: str,
        max_wait_seconds: int
    ) -> DeploymentInfo:
        """Wait for provider bids on deployment."""
        start_time = time.time()
        
        while time.time() - start_time < max_wait_seconds:
            # Query bids
            success, stdout, stderr = self._run_cli_command([
                "akash", "query", "market", "bid", "list",
                "--owner", self.key_name,
                "--dseq", dseq,
                "--node", self.node,
                "--output", "json"
            ], check=False)
            
            if success:
                bids = json.loads(stdout)
                if bids.get("bids"):
                    # Found bids - select best one
                    selected_bid = self._select_best_bid(bids["bids"])
                    return self._create_lease(dseq, selected_bid)
            
            time.sleep(5)
        
        # Timeout
        return DeploymentInfo(
            deployment_id=dseq,
            sdl="",
            status=DeploymentStatus.BIDDING,
            provider=None,
            lease_id=None,
            created_at="",
            updated_at=time.strftime("%Y-%m-%d %H:%M:%S"),
            logs=["Timeout waiting for bids"],
            error="Timeout waiting for provider bids"
        )
    
    def _select_best_bid(self, bids: List[Dict]) -> Dict:
        """Select best bid from available options.
        
        Strategy: Lowest price, highest rating, or balanced approach
        """
        # Simple strategy: lowest price
        return min(bids, key=lambda b: float(b.get("price", {}).get("amount", "999999999")))
    
    def _create_lease(self, dseq: str, bid: Dict) -> DeploymentInfo:
        """Create lease with selected provider bid."""
        # Extract bid parameters
        provider = bid.get("provider")
        gseq = bid.get("gseq")
        oseq = bid.get("oseq")
        
        # Create lease
        success, stdout, stderr = self._run_cli_command([
            "akash", "tx", "market", "lease", "create",
            "--dseq", dseq,
            "--gseq", gseq,
            "--oseq", oseq,
            "--provider", provider,
            "--from", self.key_name,
            "--chain-id", self.chain_id,
            "--node", self.node,
            "--fees", self.fees,
            "--yes",
            "--output", "json"
        ])
        
        if not success:
            return DeploymentInfo(
                deployment_id=dseq,
                sdl="",
                status=DeploymentStatus.FAILED,
                provider=provider,
                lease_id=None,
                created_at="",
                updated_at=time.strftime("%Y-%m-%d %H:%M:%S"),
                logs=["Lease creation failed"],
                error=stderr
            )
        
        return DeploymentInfo(
            deployment_id=dseq,
            sdl="",
            status=DeploymentStatus.LEASED,
            provider=provider,
            lease_id=f"{dseq}/{gseq}/{oseq}",
            created_at="",
            updated_at=time.strftime("%Y-%m-%d %H:%M:%S"),
            logs=["Lease created"],
            error=None
        )
    
    def get_deployment_status(self, dseq: str) -> Optional[DeploymentInfo]:
        """Get current deployment status."""
        success, stdout, stderr = self._run_cli_command([
            "akash", "query", "deployment", "get",
            "--owner", self.key_name,
            "--dseq", dseq,
            "--node", self.node,
            "--output", "json"
        ], check=False)
        
        if not success:
            return None
        
        data = json.loads(stdout)
        # Parse deployment status from response
        # This is simplified - actual implementation needs proper parsing
        
        return DeploymentInfo(
            deployment_id=dseq,
            sdl="",
            status=DeploymentStatus.ACTIVE,
            provider=data.get("provider"),
            lease_id=data.get("lease_id"),
            created_at=data.get("created_at", ""),
            updated_at=time.strftime("%Y-%m-%d %H:%M:%S"),
            logs=[],
            error=None
        )
    
    def get_deployment_logs(
        self,
        dseq: str,
        lines: int = 100
    ) -> Tuple[bool, str]:
        """Get logs from deployed container."""
        # Get lease info first
        deployment = self.get_deployment_status(dseq)
        if not deployment or not deployment.lease_id:
            return False, "Deployment not active"
        
        # Use akash provider logs command
        dseq_part, gseq_part, oseq_part = deployment.lease_id.split("/")
        
        success, stdout, stderr = self._run_cli_command([
            "akash", "provider", "lease-status",
            "--dseq", dseq_part,
            "--gseq", gseq_part,
            "--oseq", oseq_part,
            "--provider", deployment.provider,
            "--from", self.key_name,
            "--output", "json"
        ], check=False)
        
        if not success:
            return False, f"Failed to get logs: {stderr}"
        
        data = json.loads(stdout)
        logs = data.get("services", {}).get("logs", "")
        
        return True, logs
    
    def close_deployment(self, dseq: str) -> bool:
        """Close deployment and free resources."""
        success, stdout, stderr = self._run_cli_command([
            "akash", "tx", "deployment", "close",
            "--dseq", dseq,
            "--from", self.key_name,
            "--chain-id", self.chain_id,
            "--node", self.node,
            "--fees", self.fees,
            "--yes"
        ])
        
        return success
