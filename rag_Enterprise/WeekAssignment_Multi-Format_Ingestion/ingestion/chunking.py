
import os
from datetime import datetime, timezone


def split_text(text, chunk_size=500, overlap=50):
    """
    Split text into smaller chunks with overlap.
    """

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def chunk_documents(
    documents,
    file_path,
    allowed_roles=None,
    chunk_size=500,
    overlap=50
):
    """
    Split loaded documents and attach metadata
    to every chunk.
    """

    if allowed_roles is None:
        allowed_roles = ["employee", "manager", "hr", "admin"]

    file_created_date = datetime.fromtimestamp(
        os.path.getctime(file_path),
        tz=timezone.utc
    ).isoformat()

    last_synced_at = datetime.now(
        timezone.utc
    ).isoformat()

    all_chunks = []

    for document in documents:

        text = document["text"]

        text_chunks = split_text(
            text,
            chunk_size,
            overlap
        )

        for index, chunk in enumerate(text_chunks):

            chunk_data = {
                "text": chunk,

                "metadata": {
                    "source": document["source"],

                    "page_or_section": document["page_or_section"],

                    "created_date": file_created_date,

                    "last_synced_at": last_synced_at,

                    "allowed_roles": allowed_roles,

                    "chunk_index": index
                }
            }

            all_chunks.append(chunk_data)

    return all_chunks
