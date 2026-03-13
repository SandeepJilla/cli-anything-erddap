"""Unit tests for core modules."""
import json
import pytest
from pathlib import Path

from cli_anything.erddap.core.project import Project
from cli_anything.erddap.core.session import Session
from cli_anything.erddap.core.export import Exporter
from cli_anything.erddap.utils.validators import (
    validate_dataset_id,
    validate_latitude,
    validate_longitude,
    parse_time_range,
    parse_geographic_range,
    validate_output_format,
)


class TestProject:
    """Test Project class."""

    def test_create_project(self, tmp_path: Path) -> None:
        """Test creating a new project."""
        project = Project.create("test", str(tmp_path))
        assert project.name == "test"
        assert project.base_path == tmp_path
        assert (tmp_path / ".erddap_project.json").exists()

    def test_load_project(self, tmp_path: Path) -> None:
        """Test loading an existing project."""
        # Create project first
        Project.create("test", str(tmp_path))

        # Load it
        project = Project.load(str(tmp_path))
        assert project.name == "test"

    def test_project_config(self, tmp_path: Path) -> None:
        """Test project configuration management."""
        project = Project.create("test", str(tmp_path))

        # Set config
        project.set_config("server.url", "http://test.com")
        assert project.get_config("server.url") == "http://test.com"

        # Load and verify persistence
        project2 = Project.load(str(tmp_path))
        assert project2.get_config("server.url") == "http://test.com"


class TestSession:
    """Test Session class."""

    def test_session_initialization(self) -> None:
        """Test session initialization."""
        session = Session()
        assert session.state is not None
        assert session.state["server_url"] is not None

    def test_session_state_management(self) -> None:
        """Test session state operations."""
        session = Session()

        # Set state
        session.set_state("test_key", "test_value")
        assert session.get_state("test_key") == "test_value"

        # Set nested state
        session.set_state("nested.key", "nested_value")
        assert session.get_state("nested.key") == "nested_value"

    def test_session_history(self) -> None:
        """Test command history management."""
        session = Session()

        # Add to history
        session.add_to_history("data list")
        session.add_to_history("data info erdMBsstd")

        # Get history
        history = session.get_history()
        assert len(history) >= 2
        assert "data list" in history

    def test_session_constraints(self) -> None:
        """Test constraint management."""
        session = Session()

        # Set constraint
        session.set_constraint("lat", 30.0, 45.0)
        min_val, max_val = session.get_constraint("lat")
        assert min_val == 30.0
        assert max_val == 45.0


class TestExporter:
    """Test Exporter class."""

    def test_json_export(self) -> None:
        """Test JSON export."""
        exporter = Exporter("success", "test:command")
        data = {"key": "value"}
        result = exporter.export_json(data=data)

        parsed = json.loads(result)
        assert parsed["status"] == "success"
        assert parsed["command"] == "test:command"
        assert parsed["data"]["key"] == "value"

    def test_error_export(self) -> None:
        """Test error export."""
        exporter = Exporter("error", "test:command")
        error = Exporter.format_error("TEST_ERROR", "Test error message")
        result = exporter.export_json(error=error)

        parsed = json.loads(result)
        assert parsed["status"] == "error"
        assert parsed["error"]["code"] == "TEST_ERROR"

    def test_csv_export(self) -> None:
        """Test CSV export."""
        exporter = Exporter()
        data = [
            {"id": "1", "name": "test1"},
            {"id": "2", "name": "test2"},
        ]
        result = exporter.export_csv(data)

        lines = result.strip().split("\n")
        assert len(lines) >= 2
        assert "id" in lines[0]


class TestValidators:
    """Test validation functions."""

    def test_validate_dataset_id(self) -> None:
        """Test dataset ID validation."""
        assert validate_dataset_id("erdMBsstd") is True
        assert validate_dataset_id("test_dataset") is True
        assert validate_dataset_id("test-dataset") is True
        assert validate_dataset_id("") is False
        assert validate_dataset_id("invalid!id") is False

    def test_validate_latitude(self) -> None:
        """Test latitude validation."""
        assert validate_latitude(0.0) is True
        assert validate_latitude(45.0) is True
        assert validate_latitude(-45.0) is True
        assert validate_latitude(90.0) is True
        assert validate_latitude(-90.0) is True
        assert validate_latitude(91.0) is False
        assert validate_latitude(-91.0) is False

    def test_validate_longitude(self) -> None:
        """Test longitude validation."""
        assert validate_longitude(0.0) is True
        assert validate_longitude(180.0) is True
        assert validate_longitude(-180.0) is True
        assert validate_longitude(-120.0) is True
        assert validate_longitude(181.0) is False
        assert validate_longitude(-181.0) is False

    def test_parse_time_range(self) -> None:
        """Test time range parsing."""
        start, end = parse_time_range("2024-01-01 to 2024-12-31")
        assert start is not None
        assert end is not None
        assert "2024-01-01" in start
        assert "2024-12-31" in end

    def test_parse_geographic_range(self) -> None:
        """Test geographic range parsing."""
        min_val, max_val = parse_geographic_range("30 to 45")
        assert min_val == 30.0
        assert max_val == 45.0

        # Test invalid range
        min_val, max_val = parse_geographic_range("45 to 30")
        assert min_val is None
        assert max_val is None

    def test_validate_output_format(self) -> None:
        """Test output format validation."""
        assert validate_output_format("nc") is True
        assert validate_output_format("csv") is True
        assert validate_output_format("json") is True
        assert validate_output_format("invalid") is False
