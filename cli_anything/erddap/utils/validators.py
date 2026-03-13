"""Input validation utilities."""
import re
from datetime import datetime
from typing import Tuple, Optional


def validate_dataset_id(dataset_id: str) -> bool:
    """Validate dataset ID format.

    Args:
        dataset_id: Dataset identifier to validate

    Returns:
        True if valid, False otherwise

    """
    if not dataset_id or len(dataset_id) > 256:
        return False
    return bool(re.match(r"^[a-zA-Z0-9_-]+$", dataset_id))


def validate_iso_datetime(datetime_str: str) -> bool:
    """Validate ISO 8601 datetime format.

    Args:
        datetime_str: Datetime string to validate

    Returns:
        True if valid ISO 8601 format, False otherwise

    """
    try:
        datetime.fromisoformat(datetime_str.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def parse_time_range(time_str: str) -> Tuple[Optional[str], Optional[str]]:
    """Parse time range constraint.

    Args:
        time_str: Time range string (e.g., "2024-01-01 to 2024-12-31")

    Returns:
        Tuple of (start_time, end_time) or (None, None) if invalid

    """
    parts = time_str.split(" to ")
    if len(parts) != 2:
        return None, None

    start = parts[0].strip()
    end = parts[1].strip()

    # Normalize to ISO 8601
    if "T" not in start:
        start = f"{start}T00:00:00Z"
    if "T" not in end:
        end = f"{end}T23:59:59Z"

    if not validate_iso_datetime(start) or not validate_iso_datetime(end):
        return None, None

    return start, end


def validate_latitude(lat: float) -> bool:
    """Validate latitude value.

    Args:
        lat: Latitude in degrees

    Returns:
        True if valid latitude (-90 to 90), False otherwise

    """
    return -90.0 <= lat <= 90.0


def validate_longitude(lon: float) -> bool:
    """Validate longitude value.

    Args:
        lon: Longitude in degrees

    Returns:
        True if valid longitude (-180 to 180), False otherwise

    """
    return -180.0 <= lon <= 180.0


def parse_geographic_range(
    range_str: str,
) -> Tuple[Optional[float], Optional[float]]:
    """Parse geographic range constraint.

    Args:
        range_str: Range string (e.g., "45 to 50")

    Returns:
        Tuple of (min_val, max_val) or (None, None) if invalid

    """
    try:
        parts = range_str.split(" to ")
        if len(parts) != 2:
            return None, None

        min_val = float(parts[0].strip())
        max_val = float(parts[1].strip())

        if min_val > max_val:
            return None, None

        return min_val, max_val
    except ValueError:
        return None, None


def validate_output_format(format_str: str) -> bool:
    """Validate output format.

    Args:
        format_str: Format identifier

    Returns:
        True if valid format, False otherwise

    """
    valid_formats = {
        "nc", "netcdf", "csv", "tsv", "json", "xml",
        "html", "geojson", "kml", "mat", "grib",
        "das", "dds", "dods", "asc",
    }
    return format_str.lower() in valid_formats
