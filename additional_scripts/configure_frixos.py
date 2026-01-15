"""
Configure Frixos to connect to your mock Home Assistant server.

Run this AFTER starting mock_ha_server.py to tell Frixos where to get data.
"""

import requests
import json
import socket
import sys
from pathlib import Path

# Add parent directory to path for frixos_client import
sys.path.insert(0, str(Path(__file__).parent.parent))
from frixos_client import FRIXOS_IP

def get_local_ip():
    """Get this machine's local IP address."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    finally:
        s.close()
    return ip

def get_current_settings():
    """Fetch current Frixos settings."""
    resp = requests.get(f"http://{FRIXOS_IP}/api/settings")
    return resp.json()

def save_settings(settings):
    """Save settings to Frixos."""
    resp = requests.post(
        f"http://{FRIXOS_IP}/api/settings",
        json=settings,
        headers={"Content-Type": "application/json"}
    )
    return resp

def configure_ha_integration(ha_url, token="mock_token", refresh_minutes=1):
    """
    Configure Frixos to pull from Home Assistant.

    Args:
        ha_url: URL of your HA server (e.g., "http://192.168.1.100:8123")
        token: HA long-lived access token (mock server ignores this)
        refresh_minutes: How often to poll HA
    """
    settings = get_current_settings()

    print(f"Current HA URL: {settings.get('p25', 'not set')}")
    print(f"Current scroll message: {settings.get('p16', 'not set')}")

    # Update HA settings
    settings["p25"] = ha_url      # Home Assistant URL
    settings["p26"] = token       # HA token
    settings["p27"] = refresh_minutes  # Refresh interval

    # Update scroll message to include [ha] token
    current_msg = settings.get("p16", "")
    if "[ha]" not in current_msg:
        # Prepend [ha] to show status first
        settings["p16"] = f"[ha] | {current_msg}"

    print(f"\nNew HA URL: {settings['p25']}")
    print(f"New scroll message: {settings['p16']}")

    resp = save_settings(settings)
    if resp.status_code == 200:
        print("\n✓ Settings saved successfully!")
        print("  Frixos will start polling your mock HA server.")
    else:
        print(f"\n✗ Failed to save settings: {resp.status_code}")
        print(resp.text)

def set_scroll_message(message):
    """Set the scrolling message directly."""
    settings = get_current_settings()
    settings["p16"] = message
    resp = save_settings(settings)
    if resp.status_code == 200:
        print(f"✓ Scroll message set to: {message}")
    else:
        print(f"✗ Failed: {resp.status_code}")

def show_status():
    """Show current Frixos status."""
    resp = requests.get(f"http://{FRIXOS_IP}/api/status")
    status = resp.json()

    print("="*50)
    print("FRIXOS STATUS")
    print("="*50)
    print(f"IP: {status.get('ip_address')}")
    print(f"Version: {status.get('version')}")
    print(f"Uptime: {status.get('uptime', 0) // 3600}h {(status.get('uptime', 0) % 3600) // 60}m")
    print(f"Light level: {status.get('lux', 0):.1f} lux")
    print()
    print("Home Assistant integration:")
    for line in status.get("ha_tokens", []):
        print(f"  {line.strip()}")
    print()
    print("Recent logs:")
    for log in status.get("system_logs", [])[-10:]:
        print(f"  {log}")

if __name__ == "__main__":
    import sys

    local_ip = get_local_ip()
    mock_ha_url = f"http://{local_ip}:8123"

    print("="*50)
    print("FRIXOS CONFIGURATION")
    print("="*50)
    print(f"Frixos device: http://{FRIXOS_IP}")
    print(f"Your local IP: {local_ip}")
    print(f"Mock HA URL: {mock_ha_url}")
    print()

    if len(sys.argv) > 1:
        cmd = sys.argv[1]
        if cmd == "status":
            show_status()
        elif cmd == "message" and len(sys.argv) > 2:
            set_scroll_message(" ".join(sys.argv[2:]))
        elif cmd == "configure":
            configure_ha_integration(mock_ha_url)
        else:
            print("Usage:")
            print("  python configure_frixos.py           - Show this help")
            print("  python configure_frixos.py status    - Show Frixos status")
            print("  python configure_frixos.py configure - Set up HA integration")
            print("  python configure_frixos.py message <text> - Set scroll message")
    else:
        print("Run with 'configure' to set up HA integration:")
        print(f"  python configure_frixos.py configure")
        print()
        print("This will point Frixos at: " + mock_ha_url)
        print("Make sure mock_ha_server.py is running first!")
