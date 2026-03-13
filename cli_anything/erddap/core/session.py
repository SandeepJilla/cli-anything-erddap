"""Session state management across commands."""
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from cli_anything.erddap.core.project import Project


class Session:
    """Session state management."""

    def __init__(self, project: Optional[Project] = None) -> None:
        """Initialize session with project context.

        Args:
            project: Project instance (optional)

        """
        self.project: Optional[Project] = project
        self.session_dir: Path = Path.home() / ".erddap_cli"
        self.session_file: Path = self.session_dir / "session.json"
        self.history_file: Path = self.session_dir / "history"

        # Ensure directories exist
        self.session_dir.mkdir(parents=True, exist_ok=True)

        # Initialize state
        self.state: Dict[str, Any] = {}
        self.history: List[str] = []

        self._load()

    def _load(self) -> None:
        """Load session from disk."""
        if self.session_file.exists():
            with open(self.session_file) as f:
                self.state = json.load(f)
        else:
            self._init_state()

        if self.history_file.exists():
            with open(self.history_file) as f:
                self.history = [line.strip() for line in f if line.strip()]

    def _init_state(self) -> None:
        """Initialize default state."""
        self.state = {
            "server_url": "https://coastwatch.pfeg.noaa.gov/erddap",
            "server_timeout": 30,
            "last_dataset": None,
            "last_results": None,
            "output_format": "nc",
            "auto_format": True,
            "constraints": {},
            "dataset_cache": {},
            "cache_timestamp": None,
        }

    def save(self) -> None:
        """Save session state to disk."""
        with open(self.session_file, "w") as f:
            json.dump(self.state, f, indent=2)

    def set_state(self, key: str, value: Any) -> None:
        """Set session state.

        Args:
            key: State key (dot notation supported)
            value: State value

        """
        keys = key.split(".")
        current = self.state

        for k in keys[:-1]:
            if k not in current:
                current[k] = {}
            current = current[k]

        current[keys[-1]] = value
        self.save()

    def get_state(self, key: str, default: Any = None) -> Any:
        """Get session state.

        Args:
            key: State key (dot notation supported)
            default: Default value if not found

        Returns:
            State value or default

        """
        keys = key.split(".")
        value = self.state

        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default

        return value if value is not None else default

    def clear_state(self) -> None:
        """Clear all session state."""
        self._init_state()
        self.save()

    def get_history(self) -> List[str]:
        """Get command history.

        Returns:
            List of historical commands

        """
        return self.history.copy()

    def add_to_history(self, command: str) -> None:
        """Add command to history.

        Args:
            command: Command string

        """
        self.history.append(command)
        # Keep last 100 commands
        if len(self.history) > 100:
            self.history = self.history[-100:]

        with open(self.history_file, "w") as f:
            for cmd in self.history:
                f.write(f"{cmd}\n")

    def set_constraint(
        self,
        constraint_type: str,
        min_val: Optional[float],
        max_val: Optional[float],
    ) -> None:
        """Set constraint value.

        Args:
            constraint_type: Type of constraint (time, lat, lon, depth)
            min_val: Minimum value
            max_val: Maximum value

        """
        constraints = self.state.get("constraints", {})
        constraints[f"{constraint_type}_min"] = min_val
        constraints[f"{constraint_type}_max"] = max_val
        self.set_state("constraints", constraints)

    def get_constraint(
        self, constraint_type: str
    ) -> tuple[Optional[float], Optional[float]]:
        """Get constraint values.

        Args:
            constraint_type: Type of constraint (time, lat, lon, depth)

        Returns:
            Tuple of (min_val, max_val)

        """
        constraints = self.state.get("constraints", {})
        min_val = constraints.get(f"{constraint_type}_min")
        max_val = constraints.get(f"{constraint_type}_max")
        return min_val, max_val

    def clear_constraints(self) -> None:
        """Clear all constraints."""
        self.set_state("constraints", {})
