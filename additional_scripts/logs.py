"""
Frixos Log Viewer

Pull logs once or stream them continuously.
"""

import time
import sys
import requests

from frixos_client import FRIXOS_IP

def get_logs():
    """Fetch current logs from Frixos."""
    resp = requests.get(f"http://{FRIXOS_IP}/api/status", timeout=5)
    return resp.json().get("system_logs", [])

def show_logs():
    """Print all current logs."""
    logs = get_logs()
    for line in logs:
        print(line)

def stream_logs(interval=2):
    """Stream logs, showing only new entries."""
    print(f"Streaming logs from Frixos ({FRIXOS_IP})")
    print("Press Ctrl+C to stop")
    print("=" * 50)

    seen = set()

    try:
        while True:
            logs = get_logs()
            for line in logs:
                if line not in seen:
                    print(line)
                    seen.add(line)

            # Keep seen set from growing forever - only keep recent
            if len(seen) > 200:
                seen = set(logs)

            time.sleep(interval)
    except KeyboardInterrupt:
        print("\nStopped.")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stream":
        stream_logs()
    else:
        show_logs()
