"""
Status Log for Frixos Clock

Maintain a status that automatically updates the Frixos scroll message.
Use this to display system status, notifications, or any text on your clock.
"""

import json
import os
from datetime import datetime
from frixos_client import FrixosClient

STATUS_FILE = "current_status.json"

def load_status() -> dict:
    """Load current status from file."""
    if os.path.exists(STATUS_FILE):
        with open(STATUS_FILE, 'r') as f:
            return json.load(f)
    return {"message": "Ready", "updated": datetime.now().isoformat()}

def save_status(message: str, extra_info: dict = None) -> dict:
    """Save status to file and update Frixos."""
    status = {
        "message": message,
        "updated": datetime.now().isoformat(),
        **(extra_info or {})
    }

    # Save to file
    with open(STATUS_FILE, 'w') as f:
        json.dump(status, f, indent=2)

    # Push to Frixos
    client = FrixosClient()
    # Include weather tokens so clock still shows useful info
    full_message = f"{message} | [temp] | sun [rise]-[set]"
    client.set_message(full_message)

    return status

def get_status() -> dict:
    """Get current status."""
    return load_status()

def clear_status() -> dict:
    """Clear status and restore default message."""
    client = FrixosClient()
    client.set_message("[greeting] | [temp] | sun [rise]-[set]")
    status = {"message": "", "updated": datetime.now().isoformat()}
    with open(STATUS_FILE, 'w') as f:
        json.dump(status, f, indent=2)
    return status


# CLI interface
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Status Log")
        print("=" * 40)
        print("Usage:")
        print("  python status_log.py get               - Show current status")
        print("  python status_log.py set <message>     - Set status message")
        print("  python status_log.py clear             - Clear status")
        print()
        print("Examples:")
        print('  python status_log.py set "Build passed"')
        print('  python status_log.py set "Deploy in progress..."')
        print('  python status_log.py set "All systems nominal"')
        sys.exit(0)

    cmd = sys.argv[1]

    if cmd == "get":
        status = get_status()
        print(f"Status: {status['message']}")
        print(f"Updated: {status['updated']}")

    elif cmd == "set":
        if len(sys.argv) < 3:
            print("Error: Provide a message")
            sys.exit(1)
        message = " ".join(sys.argv[2:])
        status = save_status(message)
        print(f"✓ Status set: {status['message']}")
        print(f"  Updated: {status['updated']}")

    elif cmd == "clear":
        clear_status()
        print("✓ Status cleared")

    else:
        print(f"Unknown command: {cmd}")
