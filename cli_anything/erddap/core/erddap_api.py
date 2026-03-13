"""ERDDAP API client using native query endpoints."""
import requests
from typing import Any, Dict, List, Optional
from urllib.parse import urljoin


class ERDDAPClient:
    """Client for ERDDAP using native query endpoints."""

    def __init__(self, url: str, timeout: int = 30) -> None:
        """Initialize ERDDAP API client.

        Args:
            url: ERDDAP server URL (e.g., https://erddap.gcoos.org/erddap)
            timeout: Request timeout in seconds

        """
        self.url: str = url.rstrip("/")
        self.timeout: int = timeout
        self.session: requests.Session = requests.Session()

    def _request(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        method: str = "GET",
    ) -> requests.Response:
        """Make HTTP request to ERDDAP.

        Args:
            endpoint: API endpoint path
            params: Query parameters
            method: HTTP method (GET, POST, etc.)

        Returns:
            Response object

        Raises:
            requests.RequestException: On network or server error

        """
        full_url = urljoin(self.url + "/", endpoint)
        response = self.session.request(
            method,
            full_url,
            params=params,
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response

    def list_datasets(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """List available datasets.

        Args:
            limit: Maximum number of datasets to return

        Returns:
            List of dataset information dictionaries

        Raises:
            requests.RequestException: On API error

        """
        response = self._request("tabledap/allDatasets.json")
        data = response.json()

        # Parse the allDatasets response
        datasets = []
        if "table" in data and "rows" in data["table"]:
            rows = data["table"]["rows"]
            columns = data["table"].get("columnNames", [])

            # Create dataset dicts from rows
            for row in rows:
                dataset_dict = {}
                for i, col in enumerate(columns):
                    if i < len(row):
                        dataset_dict[col] = row[i]
                datasets.append(dataset_dict)

        # Apply limit if specified
        if limit:
            datasets = datasets[:limit]

        return datasets

    def get_dataset_info(self, dataset_id: str) -> Dict[str, Any]:
        """Get detailed dataset information using DAS format.

        Args:
            dataset_id: Dataset identifier

        Returns:
            Dataset information dictionary

        Raises:
            requests.RequestException: On API error

        """
        # Try tabledap first (more common) - use DAS format for metadata
        try:
            endpoint = f"tabledap/{dataset_id}.das"
            response = self._request(endpoint)
            das_text = response.text

            # Debug: check if response is empty
            if not das_text or len(das_text) < 100:
                raise Exception(f"DAS response too short or empty: {len(das_text)} chars")

            # Parse DAS format - extract variable names from "name {" lines
            columns = []
            lines = das_text.split('\n')

            for line in lines:
                stripped = line.strip()

                # Look for variable definitions: "name {" pattern
                if stripped and '{' in stripped and stripped.count('{') == 1:
                    var_name = stripped.split('{')[0].strip()

                    # Skip only known section headers - be specific to avoid filtering out real variables
                    if var_name and var_name not in ['Attributes', 's', 'global', 'NC_GLOBAL'] and not var_name.startswith('//'):
                        # Only add if it looks like a valid variable name (letters, numbers, underscore, dash)
                        if all(c.isalnum() or c in '_-' for c in var_name):
                            columns.append({
                                "name": var_name,
                                "type": "unknown",
                                "description": ""
                            })

            info = {
                "id": dataset_id,
                "type": "tabledap",
                "columns": columns,
                "columnCount": len(columns)
            }
            return info
        except Exception as e:
            # Try griddap if tabledap fails
            try:
                endpoint = f"griddap/{dataset_id}.das"
                response = self._request(endpoint)
                return {
                    "id": dataset_id,
                    "type": "griddap",
                    "data": response.text
                }
            except Exception:
                raise Exception(f"Dataset '{dataset_id}' not found in tabledap or griddap") from e

    def search_datasets(
        self,
        query: str,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """Search for datasets by keyword.

        Args:
            query: Search query string
            limit: Maximum results to return

        Returns:
            List of matching datasets

        Raises:
            requests.RequestException: On API error

        """
        params = {
            "searchFor": query,
            "itemsPerPage": limit,
        }
        response = self._request("search/index.json", params=params)
        data = response.json()

        datasets = []
        if "table" in data and "rows" in data["table"]:
            rows = data["table"]["rows"]
            columns = data["table"].get("columnNames", [])

            for row in rows:
                dataset_dict = {}
                for i, col in enumerate(columns):
                    if i < len(row):
                        dataset_dict[col] = row[i]
                datasets.append(dataset_dict)

        return datasets[:limit] if limit else datasets

    def download_data(
        self,
        dataset_id: str,
        variables: List[str],
        constraints: Optional[Dict[str, Any]] = None,
        format: str = "json",
    ) -> bytes:
        """Download data from dataset with constraints.

        Args:
            dataset_id: Dataset identifier
            variables: List of variable names
            constraints: Constraint dictionary with keys like 'time', 'lat', 'lon'
            format: Output format (json, csv, nc, etc.)

        Returns:
            Raw response data as bytes

        Raises:
            requests.RequestException: On API error

        """
        # Build query string - format: ?variables&constraints
        # Variables are comma-separated in one parameter
        query_parts = [",".join(variables)]

        # Add constraints with & separator
        if constraints:
            for key, value in constraints.items():
                if isinstance(value, (list, tuple)) and len(value) == 2:
                    # Range constraint: ERDDAP format is "var>=min&var<=max"
                    query_parts.append(f"{key}>={value[0]}")
                    query_parts.append(f"{key}<={value[1]}")
                else:
                    # Exact constraint
                    query_parts.append(f"{key}={value}")

        # Join with & (no leading & for variables)
        query_string = "&".join(query_parts)

        # Try tabledap first
        endpoint = f"tabledap/{dataset_id}.{format}?{query_string}"

        try:
            response = self._request(endpoint)
            return response.content
        except Exception:
            # Try griddap
            endpoint = f"griddap/{dataset_id}.{format}?{query_string}"
            response = self._request(endpoint)
            return response.content

    def get_server_info(self) -> Dict[str, Any]:
        """Get server information.

        Returns:
            Server information dictionary

        Raises:
            requests.RequestException: On API error

        """
        response = self._request("info/index.json")
        return response.json()

    def is_accessible(self) -> bool:
        """Check if server is accessible.

        Returns:
            True if connection successful, False otherwise

        """
        try:
            self._request("info/index.json")
            return True
        except Exception:
            return False
