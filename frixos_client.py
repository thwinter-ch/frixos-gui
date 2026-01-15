"""
Frixos Client - Direct control of your Frixos clock via its REST API.

No Home Assistant needed! This talks directly to the Frixos device.
"""

import os
import requests
import json
from datetime import datetime
from pathlib import Path
from typing import Optional

# --- Configuration ---

DEFAULT_FRIXOS_IP = "192.168.1.132"

def _load_env_file():
    """Load variables from .env file if it exists."""
    env_path = Path(__file__).parent / ".env"
    if not env_path.exists():
        return {}

    env_vars = {}
    with open(env_path, 'r') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            if '=' in line:
                key, value = line.split('=', 1)
                env_vars[key.strip()] = value.strip().strip('"').strip("'")
    return env_vars

def _get_frixos_ip() -> str:
    """
    Get Frixos IP address from (in order of priority):
    1. FRIXOS_IP environment variable
    2. .env file in project directory
    3. Default fallback (192.168.1.132)
    """
    if ip := os.environ.get("FRIXOS_IP"):
        return ip
    env_vars = _load_env_file()
    if ip := env_vars.get("FRIXOS_IP"):
        return ip
    return DEFAULT_FRIXOS_IP

FRIXOS_IP = _get_frixos_ip()

class FrixosClient:
    """Client for interacting with Frixos daylight projection clock."""

    def __init__(self, ip: str = FRIXOS_IP):
        self.ip = ip
        self.base_url = f"http://{ip}"
        self._settings_cache = None

    def get_settings(self, use_cache: bool = False) -> dict:
        """Get all device settings."""
        if use_cache and self._settings_cache:
            return self._settings_cache
        resp = requests.get(f"{self.base_url}/api/settings", timeout=5)
        resp.raise_for_status()
        self._settings_cache = resp.json()
        return self._settings_cache

    def save_settings(self, settings: dict) -> bool:
        """Save settings to device."""
        resp = requests.post(
            f"{self.base_url}/api/settings",
            json=settings,
            headers={"Content-Type": "application/json"},
            timeout=5
        )
        if resp.status_code == 200:
            self._settings_cache = None  # Invalidate cache
            return True
        return False

    def get_status(self) -> dict:
        """Get device status including logs."""
        resp = requests.get(f"{self.base_url}/api/status", timeout=5)
        resp.raise_for_status()
        return resp.json()

    # ============= Scroll Message Control =============

    def get_message(self) -> str:
        """Get current scroll message."""
        return self.get_settings()["p16"]

    def set_message(self, message: str) -> bool:
        """
        Set the scrolling message.

        Available tokens (will be replaced by device):
            [device]   - Device hostname
            [greeting] - Time-based greeting (Good Morning/etc)
            [day]      - Current day name
            [date]     - Current date
            [mon]      - Current month
            [temp]     - Current temperature
            [hum]      - Current humidity
            [high]     - Today's high temp
            [low]      - Today's low temp
            [rise]     - Sunrise time
            [set]      - Sunset time
            [ha]       - Home Assistant data (if configured)
            [stock]    - Stock price (if Finnhub configured)

        Example: "Hello World | [temp] now | sun [rise]-[set]"
        """
        settings = self.get_settings()
        settings["p16"] = message
        return self.save_settings(settings)

    # ============= Display Settings =============

    def get_brightness(self) -> tuple[int, int]:
        """Get LED brightness (day, night) as percentages."""
        settings = self.get_settings()
        return tuple(settings.get("p23", [100, 30]))

    def set_brightness(self, day: int, night: int) -> bool:
        """Set LED brightness for day and night modes (0-100%)."""
        settings = self.get_settings()
        settings["p23"] = [max(0, min(100, day)), max(0, min(100, night))]
        return self.save_settings(settings)

    def get_power(self) -> int:
        """Get max power (1-1023)."""
        settings = self.get_settings()
        return settings.get("p43", 750)

    def set_power(self, power: int) -> bool:
        """Set max power (1-1023)."""
        settings = self.get_settings()
        settings["p43"] = max(1, min(1023, power))
        return self.save_settings(settings)

    def get_font(self) -> tuple[str, str]:
        """Get fonts (day, night)."""
        settings = self.get_settings()
        return settings.get("p04", "bold"), settings.get("p05", "light")

    def set_font(self, day: str, night: Optional[str] = None) -> bool:
        """
        Set display font.

        Available fonts: bold, light, lcd, nixie, robrito, ficasso,
                        lichten, kablame, kablamo, kaboom, user1, user2
        """
        settings = self.get_settings()
        settings["p04"] = day
        if night:
            settings["p05"] = night
        return self.save_settings(settings)

    def set_message_color(self, hex_color: str, night_hex: Optional[str] = None) -> bool:
        """Set scroll message color (e.g., '#FF0000' for red)."""
        settings = self.get_settings()
        settings["p12"] = hex_color
        if night_hex:
            settings["p15"] = night_hex
        return self.save_settings(settings)

    # ============= Day/Night Threshold Settings =============

    def get_thresholds(self) -> tuple[int, int]:
        """
        Get day/night threshold settings.

        Returns:
            (threshold, sensitivity) in lux

        The device switches modes based on:
            - Night mode: light < threshold - sensitivity
            - Day mode: light > threshold + sensitivity
            - Hysteresis zone in between prevents flickering
        """
        settings = self.get_settings()
        return settings.get("p21", 5), settings.get("p20", 0)

    def set_thresholds(self, threshold: int, sensitivity: int) -> bool:
        """
        Set day/night threshold settings.

        Args:
            threshold: Center point in lux (day threshold)
            sensitivity: Hysteresis band in lux (must be < threshold)
        """
        settings = self.get_settings()
        settings["p21"] = max(0, threshold)
        settings["p20"] = max(0, min(sensitivity, threshold))
        return self.save_settings(settings)

    # ============= Home Assistant Integration =============

    def configure_home_assistant(self, url: str, token: str, refresh_mins: int = 1) -> bool:
        """Configure Home Assistant integration."""
        settings = self.get_settings()
        settings["p25"] = url
        settings["p26"] = token
        settings["p27"] = refresh_mins
        return self.save_settings(settings)

    def disable_home_assistant(self) -> bool:
        """Disable Home Assistant integration."""
        settings = self.get_settings()
        settings["p25"] = ""
        settings["p26"] = ""
        return self.save_settings(settings)

    # ============= Device Control =============

    def restart(self) -> bool:
        """Restart the device."""
        try:
            resp = requests.post(
                f"{self.base_url}/api/reset",
                headers={"Content-Type": "application/json"},
                timeout=5
            )
            return True
        except requests.exceptions.RequestException:
            # Device restarts and closes connection - this is expected
            return True

    # ============= Status Helpers =============

    def print_status(self):
        """Print device status to console."""
        status = self.get_status()
        settings = self.get_settings()

        print("=" * 50)
        print("FRIXOS STATUS")
        print("=" * 50)
        print(f"IP Address:    {status.get('ip_address')}")
        print(f"Version:       {status.get('version')}")
        uptime = status.get('uptime', 0)
        print(f"Uptime:        {uptime // 3600}h {(uptime % 3600) // 60}m")
        print(f"Light Level:   {status.get('lux', 0):.1f} lux")
        print()
        print(f"Scroll Message: {settings.get('p16', 'N/A')}")
        print(f"Day Font:       {settings.get('p04', 'N/A')}")
        print(f"Night Font:     {settings.get('p05', 'N/A')}")
        print(f"Brightness:     {settings.get('p23', [0,0])[0]}% day, {settings.get('p23', [0,0])[1]}% night")
        print()
        ha_url = settings.get('p25', '')
        print(f"Home Assistant: {'Configured - ' + ha_url if ha_url else 'Not configured'}")
        print()
        print("Integration Status:")
        for line in status.get("ha_tokens", []):
            print(f"  {line.strip()}")


# Simple CLI interface
if __name__ == "__main__":
    import sys

    client = FrixosClient()

    if len(sys.argv) < 2:
        print("Frixos Client")
        print("=" * 40)
        print("Usage:")
        print("  python frixos_client.py status          - Show device status")
        print("  python frixos_client.py message <text>  - Set scroll message")
        print("  python frixos_client.py brightness <day> <night>  - Set brightness %")
        print("  python frixos_client.py restart         - Restart device")
        print()
        print("Example messages:")
        print('  python frixos_client.py message "Hello World!"')
        print('  python frixos_client.py message "Status OK | [temp] | sun [rise]-[set]"')
        sys.exit(0)

    cmd = sys.argv[1]

    try:
        if cmd == "status":
            client.print_status()

        elif cmd == "message":
            if len(sys.argv) < 3:
                print(f"Current message: {client.get_message()}")
            else:
                msg = " ".join(sys.argv[2:])
                if client.set_message(msg):
                    print(f"✓ Message set to: {msg}")
                else:
                    print("✗ Failed to set message")

        elif cmd == "brightness":
            if len(sys.argv) < 4:
                day, night = client.get_brightness()
                print(f"Current brightness: {day}% (day), {night}% (night)")
            else:
                day = int(sys.argv[2])
                night = int(sys.argv[3])
                if client.set_brightness(day, night):
                    print(f"✓ Brightness set to: {day}% day, {night}% night")
                else:
                    print("✗ Failed to set brightness")

        elif cmd == "restart":
            print("Restarting Frixos...")
            client.restart()
            print("✓ Restart command sent")

        else:
            print(f"Unknown command: {cmd}")

    except requests.exceptions.ConnectionError:
        print(f"✗ Cannot connect to Frixos at {client.ip}")
        print("  Make sure the device is on and connected to your network.")
    except Exception as e:
        print(f"✗ Error: {e}")
