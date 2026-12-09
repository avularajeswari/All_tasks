
import os

from ingestion.hashing import (
    load_stored_hashes,
    save_hashes,
    has_file_changed
)

folder = "data/documents"

stored_hashes = load_stored_hashes()

for filename in os.listdir(folder):

    path = os.path.join(folder, filename)

    changed, current_hash = has_file_changed(
        path,
        stored_hashes
    )

    print("\nFile:", filename)

    if changed:
        print("Status: NEW OR MODIFIED")
        stored_hashes[path] = current_hash
    else:
        print("Status: UNCHANGED")

save_hashes(stored_hashes)

print("\nHashes saved successfully!")
