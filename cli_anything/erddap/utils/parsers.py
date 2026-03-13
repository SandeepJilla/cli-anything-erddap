"""Output parsing and transformation utilities."""
from typing import Any, Dict, List, Optional


def parse_dataset_list(data: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    """Parse dataset list from API response.

    Args:
        data: Raw API response data

    Returns:
        Parsed dataset list

    """
    datasets: List[Dict[str, str]] = []
    for item in data:
        if isinstance(item, (list, tuple)):
            # Handle table format (array of arrays)
            if len(item) >= 2:
                datasets.append({
                    "id": str(item[0]),
                    "title": str(item[1]) if len(item) > 1 else "",
                    "type": str(item[2]) if len(item) > 2 else "",
                })
        elif isinstance(item, dict):
            datasets.append(item)

    return datasets


def parse_dataset_info(data: Dict[str, Any]) -> Dict[str, Any]:
    """Parse dataset information from API response.

    Args:
        data: Raw API response data

    Returns:
        Parsed dataset information

    """
    parsed: Dict[str, Any] = {
        "id": data.get("id", ""),
        "title": data.get("title", ""),
        "type": data.get("dataType", ""),
        "variables": [],
        "dimensions": [],
    }

    # Parse variables
    if "variables" in data:
        for var_data in data.get("variables", []):
            var: Dict[str, Any] = {
                "name": var_data.get("sourceName", ""),
                "type": var_data.get("dataType", ""),
                "units": var_data.get("units", ""),
            }
            parsed["variables"].append(var)

    return parsed


def parse_search_results(
    data: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """Parse search results from API response.

    Args:
        data: Raw API response data

    Returns:
        List of search results

    """
    results: List[Dict[str, Any]] = []

    if "table" in data:
        table = data["table"]
        if "rows" in table:
            rows = table["rows"]
            for row in rows:
                if isinstance(row, (list, tuple)) and len(row) >= 2:
                    result: Dict[str, Any] = {
                        "id": str(row[0]),
                        "title": str(row[1]) if len(row) > 1 else "",
                        "type": str(row[2]) if len(row) > 2 else "",
                        "accessible": bool(row[3]) if len(row) > 3 else True,
                    }
                    results.append(result)

    return results


def parse_csv_response(data: bytes) -> List[Dict[str, str]]:
    """Parse CSV response data.

    Args:
        data: Raw CSV bytes

    Returns:
        List of parsed rows as dictionaries

    """
    import csv
    import io

    text = data.decode("utf-8")
    reader = csv.DictReader(io.StringIO(text))
    return list(reader) if reader else []


def parse_json_response(data: bytes) -> Dict[str, Any]:
    """Parse JSON response data.

    Args:
        data: Raw JSON bytes

    Returns:
        Parsed JSON dictionary

    """
    import json
    return json.loads(data.decode("utf-8"))


def format_dataset_for_display(dataset: Dict[str, Any]) -> Dict[str, str]:
    """Format dataset for human-readable display.

    Args:
        dataset: Dataset information dictionary

    Returns:
        Formatted dictionary

    """
    return {
        "ID": dataset.get("id", ""),
        "Title": dataset.get("title", ""),
        "Type": dataset.get("type", ""),
        "Variables": str(len(dataset.get("variables", []))),
    }


def format_variable_for_display(
    variable: Dict[str, Any],
) -> Dict[str, str]:
    """Format variable for human-readable display.

    Args:
        variable: Variable information dictionary

    Returns:
        Formatted dictionary

    """
    return {
        "Name": variable.get("name", ""),
        "Type": variable.get("type", ""),
        "Units": variable.get("units", ""),
        "Title": variable.get("title", ""),
    }
