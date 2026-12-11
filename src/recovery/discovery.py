"""Read-only active print discovery and checkpoint file verification."""
import hashlib

def active_filename(client):
    status = client.status()
    stats = status.get("print_stats", {})
    if stats.get("state") not in ("printing", "paused"):
        return None
    return stats.get("filename") or None

def fingerprint(client, filename):
    digest = hashlib.sha256()
    with client.download(filename) as stream:
        for chunk in iter(lambda: stream.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()

def verify_original(client, checkpoint):
    return fingerprint(client, checkpoint.file_path) == checkpoint.file_sha256
