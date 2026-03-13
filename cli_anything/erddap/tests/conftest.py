"""Pytest configuration and fixtures."""
import pytest
import tempfile
from pathlib import Path
from unittest.mock import Mock

from cli_anything.erddap.core.project import Project
from cli_anything.erddap.core.session import Session
from cli_anything.erddap.core.erddap_api import ERDDAPClient


@pytest.fixture
def tmp_project(tmp_path: Path) -> Project:
    """Create a temporary test project.

    Args:
        tmp_path: Pytest temporary directory

    Yields:
        Temporary Project instance

    """
    return Project.create("test_project", str(tmp_path))


@pytest.fixture
def tmp_session(tmp_path: Path) -> Session:
    """Create a temporary test session.

    Args:
        tmp_path: Pytest temporary directory

    Yields:
        Temporary Session instance

    """
    return Session()


@pytest.fixture
def mock_client() -> Mock:
    """Create a mock ERDDAP client.

    Returns:
        Mock ERDDAPClient instance

    """
    client = Mock(spec=ERDDAPClient)
    client.list_datasets.return_value = [
        ("erdMBsstd", "NOAA SST", "grid"),
        ("erdSSSv5", "Sea Surface Salinity", "grid"),
    ]
    client.get_dataset_info.return_value = {
        "id": "erdMBsstd",
        "title": "NOAA SST",
        "dataType": "grid",
        "variables": [
            {"sourceName": "sst", "units": "degree_C"},
        ],
    }
    client.search_datasets.return_value = [
        {"id": "erdMBsstd", "title": "NOAA SST", "type": "grid"},
    ]
    return client
