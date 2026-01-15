"""
Mock Home Assistant API Server for Frixos Clock

This fakes just enough of the HA REST API for Frixos to pull entity states.
Run this, point your Frixos at this server's IP:8123, and it'll display
whatever you put in the status file.
"""

from flask import Flask, jsonify, request
from datetime import datetime
import json
import os

app = Flask(__name__)

# Status file - edit this or update via the /update endpoint
STATUS_FILE = "status.json"

def get_status():
    """Read current status from file, or return default."""
    if os.path.exists(STATUS_FILE):
        with open(STATUS_FILE, 'r') as f:
            return json.load(f)
    return {
        "state": "Ready",
        "friendly_name": "Status",
        "last_updated": datetime.now().isoformat()
    }

def save_status(state, friendly_name=None):
    """Save status to file."""
    current = get_status()
    data = {
        "state": state,
        "friendly_name": friendly_name or current.get("friendly_name", "Status"),
        "last_updated": datetime.now().isoformat()
    }
    with open(STATUS_FILE, 'w') as f:
        json.dump(data, f, indent=2)
    return data

# ============= Home Assistant API Endpoints =============

@app.route('/api/', methods=['GET'])
def api_root():
    """HA API root - confirms API is running."""
    return jsonify({"message": "API running"})

@app.route('/api/states', methods=['GET'])
def get_all_states():
    """Return all entity states."""
    status = get_status()
    return jsonify([
        {
            "entity_id": "sensor.status",
            "state": status["state"],
            "attributes": {
                "friendly_name": status["friendly_name"],
                "device_class": "text"
            },
            "last_changed": status["last_updated"],
            "last_updated": status["last_updated"]
        }
    ])

@app.route('/api/states/<entity_id>', methods=['GET'])
def get_state(entity_id):
    """Return state for a specific entity."""
    status = get_status()
    return jsonify({
        "entity_id": entity_id,
        "state": status["state"],
        "attributes": {
            "friendly_name": status["friendly_name"],
            "device_class": "text"
        },
        "last_changed": status["last_updated"],
        "last_updated": status["last_updated"]
    })

@app.route('/api/config', methods=['GET'])
def get_config():
    """Return fake HA config."""
    return jsonify({
        "components": ["sensor"],
        "config_dir": "/config",
        "location_name": "Frixos Mock",
        "time_zone": "UTC",
        "version": "2024.1.0"
    })

# ============= Custom Endpoints for You =============

@app.route('/update', methods=['POST'])
def update_status():
    """
    Update the status. POST JSON: {"state": "your message", "friendly_name": "optional"}
    """
    data = request.get_json() or {}
    state = data.get("state", "No message")
    friendly_name = data.get("friendly_name")
    result = save_status(state, friendly_name)
    return jsonify({"success": True, "status": result})

@app.route('/update', methods=['GET'])
def update_status_get():
    """Quick update via GET: /update?state=your+message"""
    state = request.args.get("state", "No message")
    friendly_name = request.args.get("friendly_name")
    result = save_status(state, friendly_name)
    return jsonify({"success": True, "status": result})

@app.route('/status', methods=['GET'])
def show_status():
    """Show current status."""
    return jsonify(get_status())

@app.route('/', methods=['GET'])
def index():
    """Simple landing page."""
    status = get_status()
    return f"""
    <html>
    <head><title>Frixos Mock HA</title></head>
    <body style="font-family: sans-serif; max-width: 600px; margin: 50px auto;">
        <h1>Frixos Mock Home Assistant</h1>
        <h2>Current Status: {status['state']}</h2>
        <p>Last updated: {status['last_updated']}</p>
        <hr>
        <h3>Update Status</h3>
        <form action="/update" method="get">
            <input type="text" name="state" placeholder="New status message" style="width: 300px; padding: 8px;">
            <button type="submit" style="padding: 8px 16px;">Update</button>
        </form>
        <hr>
        <h3>API Endpoints</h3>
        <ul>
            <li><code>GET /api/states</code> - All entities (what Frixos polls)</li>
            <li><code>GET /api/states/sensor.status</code> - Specific entity</li>
            <li><code>GET /status</code> - Current status JSON</li>
            <li><code>GET /update?state=message</code> - Quick update</li>
            <li><code>POST /update</code> - Update via JSON</li>
        </ul>
    </body>
    </html>
    """

if __name__ == '__main__':
    print("\n" + "="*50)
    print("Frixos Mock Home Assistant Server")
    print("="*50)
    print(f"\nServer starting on http://0.0.0.0:8123")
    print(f"\nPoint your Frixos Home Assistant URL to:")
    print(f"  http://<this-machine-ip>:8123")
    print(f"\nUpdate status via browser:")
    print(f"  http://localhost:8123/update?state=Hello+World")
    print(f"\nOr via curl:")
    print(f'  curl -X POST http://localhost:8123/update -H "Content-Type: application/json" -d \'{{"state": "Hello"}}\'')
    print("="*50 + "\n")

    app.run(host='0.0.0.0', port=8123, debug=True)
