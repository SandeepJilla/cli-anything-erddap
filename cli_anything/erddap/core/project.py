"""Project configuration and state management."""
import json
import os
from pathlib import Path
from typing import Any, Dict, Optional


class Project:
    """Project configuration and state management."""

    def __init__(self, name: str, base_path: str) -> None:
        """Initialize project instance.

        Args:
            name: Project name
            base_path: Base directory path for project

        """
        self.name: str = name
        self.base_path: Path = Path(base_path)
        self.config_file: Path = self.base_path / ".erddap_project.json"
        self.config: Dict[str, Any] = {}
        self._load_config()

    @classmethod
    def create(cls, name: str, base_path: str) -> "Project":
        """Create a new project.

        Args:
            name: Project name
            base_path: Base directory path

        Returns:
            New Project instance

        """
        project = cls(name, base_path)
        project.base_path.mkdir(parents=True, exist_ok=True)
        project.save()
        return project

    @classmethod
    def load(cls, project_path: str) -> "Project":
        """Load an existing project.

        Args:
            project_path: Path to project directory

        Returns:
            Loaded Project instance

        Raises:
            ValueError: If project not found or invalid

        """
        base_path = Path(project_path)
        config_file = base_path / ".erddap_project.json"

        if not config_file.exists():
            raise ValueError(f"Project not found at {project_path}")

        with open(config_file) as f:
            config = json.load(f)

        name = config.get("name", base_path.name)
        project = cls(name, str(base_path))
        return project

    def _load_config(self) -> None:
        """Load configuration from file if exists."""
        if self.config_file.exists():
            with open(self.config_file) as f:
                self.config = json.load(f)
        else:
            self.config = {
                "name": self.name,
                "version": "0.1.0",
                "server_url": "https://coastwatch.pfeg.noaa.gov/erddap",
            }

    def save(self) -> None:
        """Save project state to disk."""
        self.config["name"] = self.name
        with open(self.config_file, "w") as f:
            json.dump(self.config, f, indent=2)

    def get_config(self, key: str) -> Any:
        """Get configuration value.

        Args:
            key: Configuration key (dot notation supported)

        Returns:
            Configuration value or None if not found

        """
        keys = key.split(".")
        value = self.config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return None
        return value

    def set_config(self, key: str, value: Any) -> None:
        """Set configuration value.

        Args:
            key: Configuration key (dot notation supported)
            value: Configuration value

        """
        keys = key.split(".")
        current = self.config

        for k in keys[:-1]:
            if k not in current:
                current[k] = {}
            current = current[k]

        current[keys[-1]] = value
        self.save()
