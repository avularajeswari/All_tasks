
import json
import os
from datetime import datetime, timezone, timedelta

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SYNC_FILE = os.path.join(
    BASE_DIR,
    "data",
    "sync_metadata.json"
)

# Sync every 60 minutes
SYNC_INTERVAL_MINUTES = 60


def load_sync_metadata():

    if not os.path.exists(SYNC_FILE):
        return {}

    with open(SYNC_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_sync_metadata(metadata):

    with open(SYNC_FILE, "w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4)


# Check whether synchronization is required
def is_sync_due(file_id, metadata):

    file_data = metadata.get(file_id)

    if not file_data or not file_data.get("last_synced_at"):
        return True

    last_synced = datetime.fromisoformat(
        file_data["last_synced_at"]
    )

    current_time = datetime.now(timezone.utc)

    time_difference = current_time - last_synced

    return time_difference >= timedelta(
        minutes=SYNC_INTERVAL_MINUTES
    )


def sync_google_drive_sandbox():

    metadata = load_sync_metadata()

    drive_files = [
        {
            "file_id": "drive_001",
            "name": "employee_policy.txt"
        },
        {
            "file_id": "drive_002",
            "name": "hr_salary_policy.txt"
        }
    ]

    for drive_file in drive_files:

        file_id = drive_file["file_id"]

        if is_sync_due(file_id, metadata):

            metadata[file_id] = {
                "name": drive_file["name"],
                "last_synced_at": datetime.now(
                    timezone.utc
                ).isoformat(),
                "status": "synced"
            }

            print("Synced:", drive_file["name"])

        else:
            print("Skipped (data is fresh):", drive_file["name"])

    save_sync_metadata(metadata)

    print("\nSynchronization check completed!")


if __name__ == "__main__":

    sync_google_drive_sandbox()

    print("\nUpdated Sync Metadata:")

    print(json.dumps(load_sync_metadata(), indent=4))
