import hashlib
import re
from datetime import datetime
from typing import Optional

# Supported example:
# 2026-12-29 10:20:10 ERROR [auth-service] Database connection failed
LOG_PATTERN = re.compile(
    r"^(?P<timestamp>\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\s+"
    r"(?P<level>DEBUG|INFO|WARNING|ERROR|CRITICAL)\s+"
    r"(?:\[(?P<service>[^\]]+)\])?\s*(?P<message>.*)$",
    re.IGNORECASE,
)

def parse_line(line: str) -> Optional[dict]:
    match = LOG_PATTERN.match(line.strip())
    if not match:
        return None
    data = match.groupdict()
    try:
        timestamp = datetime.strptime(data["timestamp"], "%Y-%m-%d %H:%M:%S")
    except (TypeError, ValueError):
        timestamp = None
    level = data["level"].upper()
    service = data.get("service") or "unknown"
    message = data["message"].strip()
    fingerprint_source = f"{level}|{service}|{message}".lower()
    fingerprint = hashlib.sha256(fingerprint_source.encode("utf-8")).hexdigest()
    return {
        "timestamp": timestamp,
        "level": level,
        "service": service,
        "message": message,
        "fingerprint": fingerprint,
    }
