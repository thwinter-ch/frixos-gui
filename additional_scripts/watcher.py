"""
File Watcher for Frixos Clock

Watches a text file and automatically updates the Frixos scroll message
whenever the file changes.

Usage:
    python watcher.py                    # Watch default file (status.txt)
    python watcher.py my_status.txt      # Watch specific file
"""

import time
import os
import sys
from datetime import datetime
from frixos_client import FrixosClient, FRIXOS_IP

DEFAULT_FILE = "status.txt"
POLL_INTERVAL = 1  # seconds

def watch_file(filepath: str, frixos_ip: str = FRIXOS_IP):
    """Watch a file and update Frixos when it changes."""

    client = FrixosClient(frixos_ip)

    # Create file if it doesn't exist
    if not os.path.exists(filepath):
        with open(filepath, 'w') as f:
            f.write("Ready")
        print(f"Created {filepath}")

    print("=" * 50)
    print("FRIXOS FILE WATCHER")
    print("=" * 50)
    print(f"Watching: {os.path.abspath(filepath)}")
    print(f"Frixos:   {frixos_ip}")
    print()
    print("Edit the file to update the clock display.")
    print("Press Ctrl+C to stop.")
    print("=" * 50)

    last_mtime = 0
    last_content = ""

    try:
        while True:
            try:
                mtime = os.path.getmtime(filepath)

                if mtime != last_mtime:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read().strip()

                    if content != last_content:
                        # File changed - update Frixos
                        timestamp = datetime.now().strftime("%H:%M:%S")

                        # Build message with weather tokens appended
                        if content:
                            full_message = f"{content} | [temp] | sun [rise]-[set]"
                        else:
                            full_message = "[greeting] | [temp] | sun [rise]-[set]"

                        client.set_message(full_message)
                        print(f"[{timestamp}] Updated: {content}")

                        last_content = content

                    last_mtime = mtime

            except FileNotFoundError:
                pass  # File deleted, wait for it to reappear
            except Exception as e:
                print(f"Error: {e}")

            time.sleep(POLL_INTERVAL)

    except KeyboardInterrupt:
        print("\nStopped watching.")


if __name__ == "__main__":
    filepath = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_FILE
    watch_file(filepath)
