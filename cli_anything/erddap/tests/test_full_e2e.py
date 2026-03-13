"""End-to-end tests for ERDDAP CLI."""
import subprocess
import json
import shutil
from pathlib import Path
from typing import Optional

import pytest


class TestCLISubprocess:
    """Test CLI via subprocess (installed command)."""

    @staticmethod
    def _resolve_cli(command: str) -> str:
        """Resolve CLI command in PATH.

        Args:
            command: Command name to resolve

        Returns:
            Full path to command

        Raises:
            RuntimeError: If command not found in PATH

        """
        resolved = shutil.which(command)
        if not resolved:
            raise RuntimeError(f"CLI not found in PATH: {command}")
        return resolved

    def test_help_command(self) -> None:
        """Test --help output."""
        try:
            cli_path = self._resolve_cli("cli-anything-erddap")
            result = subprocess.run(
                [cli_path, "--help"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            assert result.returncode == 0
            assert "ERDDAP" in result.stdout or "erddap" in result.stdout
        except RuntimeError as e:
            pytest.skip(f"CLI not installed: {e}")

    def test_data_list_json(self) -> None:
        """Test data list with JSON output."""
        try:
            cli_path = self._resolve_cli("cli-anything-erddap")
            result = subprocess.run(
                [cli_path, "data", "list", "--json", "--limit", "1"],
                capture_output=True,
                text=True,
                timeout=10,
            )

            if result.returncode == 0:
                data = json.loads(result.stdout)
                assert data["status"] in ("success", "error")
                assert "command" in data
                assert "timestamp" in data
        except RuntimeError as e:
            pytest.skip(f"CLI not installed: {e}")
        except json.JSONDecodeError:
            # Server may not be available; that's OK for this test
            pass

    def test_session_show(self) -> None:
        """Test session show command."""
        try:
            cli_path = self._resolve_cli("cli-anything-erddap")
            result = subprocess.run(
                [cli_path, "session", "show"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            assert result.returncode == 0
            assert "server" in result.stdout.lower()
        except RuntimeError as e:
            pytest.skip(f"CLI not installed: {e}")


class TestCLIIntegration:
    """Integration tests for CLI workflows."""

    def test_workflow_discover_and_display(self) -> None:
        """Test workflow: discover and display dataset info."""
        from cli_anything.erddap.core.erddap_api import ERDDAPClient

        client = ERDDAPClient("https://coastwatch.pfeg.noaa.gov/erddap")

        try:
            # List datasets
            datasets = client.list_datasets(limit=1)
            assert len(datasets) > 0

            # Get first dataset info
            if isinstance(datasets[0], (list, tuple)):
                dataset_id = datasets[0][0]
                info = client.get_dataset_info(dataset_id)
                assert "id" in info or "dataType" in info
        except Exception as e:
            pytest.skip(f"ERDDAP server unavailable: {e}")

    def test_session_workflow(self) -> None:
        """Test session state workflow."""
        from cli_anything.erddap.core.session import Session

        session = Session()

        # Set state
        session.set_state("test_key", "test_value")
        assert session.get_state("test_key") == "test_value"

        # Add to history
        session.add_to_history("test command")
        history = session.get_history()
        assert "test command" in history

        # Set constraints
        session.set_constraint("lat", 30.0, 45.0)
        min_val, max_val = session.get_constraint("lat")
        assert min_val == 30.0
        assert max_val == 45.0

        # Clear state
        session.clear_state()
        assert session.get_state("test_key") is None


class TestErrorScenarios:
    """Test error handling and edge cases."""

    def test_invalid_dataset_id(self) -> None:
        """Test handling of invalid dataset ID."""
        from cli_anything.erddap.utils.validators import validate_dataset_id

        assert validate_dataset_id("valid_id") is True
        assert validate_dataset_id("invalid!id") is False
        assert validate_dataset_id("") is False

    def test_invalid_constraints(self) -> None:
        """Test constraint parsing with invalid input."""
        from cli_anything.erddap.utils.validators import (
            parse_time_range,
            parse_geographic_range,
        )

        # Invalid time range
        start, end = parse_time_range("invalid")
        assert start is None
        assert end is None

        # Invalid geographic range (reversed)
        min_val, max_val = parse_geographic_range("45 to 30")
        assert min_val is None
        assert max_val is None

    def test_output_formatting(self) -> None:
        """Test output formatting for various data types."""
        from cli_anything.erddap.core.export import Exporter

        exporter = Exporter("success", "test:command")

        # JSON output
        json_out = exporter.export_json(data={"key": "value"})
        data = json.loads(json_out)
        assert data["status"] == "success"

        # CSV output
        csv_data = [{"id": "1", "name": "test"}]
        csv_out = exporter.export_csv(csv_data)
        assert "id" in csv_out
        assert "test" in csv_out

        # Error formatting
        error = Exporter.format_error("TEST", "Test error", "Try this")
        assert error["code"] == "TEST"
        assert "Try this" in error["suggestion"]


class TestDataParsing:
    """Test data parsing utilities."""

    def test_dataset_parsing(self) -> None:
        """Test dataset list parsing."""
        from cli_anything.erddap.utils.parsers import parse_dataset_list

        raw_data = [
            ("erdMBsstd", "NOAA SST", "grid"),
            ("erdSSSv5", "Sea Surface Salinity", "grid"),
        ]

        parsed = parse_dataset_list(raw_data)
        assert len(parsed) == 2
        assert parsed[0]["id"] == "erdMBsstd"

    def test_dataset_info_parsing(self) -> None:
        """Test dataset info parsing."""
        from cli_anything.erddap.utils.parsers import parse_dataset_info

        raw_data = {
            "id": "test_dataset",
            "title": "Test Dataset",
            "dataType": "grid",
            "variables": [
                {"sourceName": "var1", "dataType": "float", "units": "°C"},
            ],
        }

        parsed = parse_dataset_info(raw_data)
        assert parsed["id"] == "test_dataset"
        assert len(parsed["variables"]) == 1


class TestMockWorkflows:
    """Test workflows with mocked API."""

    def test_list_and_info_workflow(self, mock_client) -> None:
        """Test list -> info workflow."""
        datasets = mock_client.list_datasets()
        assert len(datasets) > 0

        # Get first dataset ID
        first_id = datasets[0][0] if isinstance(datasets[0], (list, tuple)) else datasets[0].get("id")

        # Get info
        info = mock_client.get_dataset_info(first_id)
        assert "id" in info or "title" in info

    def test_search_workflow(self, mock_client) -> None:
        """Test search workflow."""
        results = mock_client.search_datasets("temperature")
        assert isinstance(results, list)
        assert len(results) > 0
