
import hashlib
import json
import os


HASH_FILE = "data/file_hashes.json"


def calculate_file_hash(file_path):
    """Calculate SHA-256 hash of a file."""

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for block in iter(lambda: file.read(4096), b""):
            sha256.update(block)

    return sha256.hexdigest()


def load_stored_hashes():
    """Load previously saved hashes."""

    if not os.path.exists(HASH_FILE):
        return {}

    with open(HASH_FILE, "r") as file:
        return json.load(file)


def save_hashes(stored_hashes):
    """Save hashes permanently in JSON."""

    os.makedirs(os.path.dirname(HASH_FILE), exist_ok=True)

    with open(HASH_FILE, "w") as file:
        json.dump(stored_hashes, file, indent=4)


def has_file_changed(file_path, stored_hashes):
    """Check whether a file is new or modified."""

    current_hash = calculate_file_hash(file_path)
    previous_hash = stored_hashes.get(file_path)

    if previous_hash == current_hash:
        return False, current_hash

    return True, current_hash
