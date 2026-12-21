import json
import os
import logging

logger = logging.getLogger(__name__)

def save_json(file_path: str, data: dict) -> bool:
    """Saves data to a JSON file, ensuring the directory exists."""
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    try:
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=4)
        logger.debug(f"JSON saved successfully to {file_path}")
        return True
    except Exception as e:
        logger.error(f"Error saving JSON to {file_path}: {e}")
        return False

def load_json(file_path: str, default: any = None) -> any:
    """Loads data from a JSON file, returning a default value if not found."""
    if not os.path.exists(file_path):
        logger.debug(f"JSON file not found: {file_path}")
        return default if default is not None else {}
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
        logger.debug(f"JSON loaded successfully from {file_path}")
        return data
    except Exception as e:
        logger.error(f"Error loading JSON from {file_path}: {e}")
        return default if default is not None else {}
