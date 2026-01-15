"""
Frixos Dashboard - Visual control panel for your clock.

Run this and open http://localhost:5000 in your browser.
"""

from flask import Flask, render_template_string, jsonify, request, Response
import time
import json
from frixos_client import FrixosClient

app = Flask(__name__)
client = FrixosClient()

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Frixos Dashboard</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            color: #eee;
            min-height: 100vh;
        }

        .header {
            background: rgba(255,255,255,0.05);
            padding: 12px 20px;
            border-bottom: 1px solid rgba(255,255,255,0.1);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .header h1 {
            font-size: 18px;
            font-weight: 300;
            letter-spacing: 2px;
        }

        .status-dot {
            width: 10px;
            height: 10px;
            background: #4ade80;
            border-radius: 50%;
            display: inline-block;
            margin-right: 10px;
            animation: pulse 2s infinite;
        }

        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }

        .container {
            display: grid;
            grid-template-columns: 1fr 320px;
            gap: 15px;
            padding: 15px;
            max-width: 1400px;
            margin: 0 auto;
            height: calc(100vh - 70px);
            min-height: 0;
        }

        .panel {
            background: rgba(255,255,255,0.05);
            border-radius: 12px;
            border: 1px solid rgba(255,255,255,0.1);
            display: flex;
            flex-direction: column;
            min-height: 0;
            overflow: hidden;
        }

        .panel-header {
            background: rgba(255,255,255,0.05);
            padding: 10px 15px;
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 1px;
            color: #888;
            border-bottom: 1px solid rgba(255,255,255,0.1);
        }

        .panel-content {
            padding: 12px;
            flex: 1;
            overflow-y: auto;
            min-height: 0;
        }

        /* Logs Panel */
        .logs-panel {
            display: flex;
            flex-direction: column;
        }

        .logs-container {
            flex: 1;
            overflow-y: auto;
            padding: 15px;
            font-family: 'Monaco', 'Menlo', monospace;
            font-size: 12px;
            line-height: 1.6;
            background: rgba(0,0,0,0.3);
        }

        .log-line {
            padding: 2px 0;
            color: #aaa;
        }

        .log-line.new {
            color: #4ade80;
            animation: fadeIn 0.3s;
        }

        @keyframes fadeIn {
            from { background: rgba(74, 222, 128, 0.2); }
            to { background: transparent; }
        }

        /* Controls Panel */
        .control-group {
            margin-bottom: 12px;
        }

        .control-group:last-child {
            margin-bottom: 0;
        }

        label {
            display: block;
            font-size: 10px;
            text-transform: uppercase;
            letter-spacing: 1px;
            color: #888;
            margin-bottom: 5px;
        }

        input[type="text"], input[type="number"] {
            width: 100%;
            padding: 8px 12px;
            background: rgba(0,0,0,0.3);
            border: 1px solid rgba(255,255,255,0.1);
            border-radius: 6px;
            color: #fff;
            font-size: 13px;
            transition: border-color 0.2s;
        }

        input:focus {
            outline: none;
            border-color: #4ade80;
        }

        .btn {
            padding: 6px 12px;
            border: none;
            border-radius: 6px;
            font-size: 11px;
            cursor: pointer;
            transition: all 0.2s;
            width: 100%;
            margin-top: 6px;
        }

        .btn-primary {
            background: linear-gradient(135deg, #4ade80 0%, #22c55e 100%);
            color: #000;
            font-weight: 600;
        }

        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 20px rgba(74, 222, 128, 0.3);
        }

        .btn-secondary {
            background: linear-gradient(135deg, #4ade80 0%, #22c55e 100%);
            color: #000;
            font-weight: 600;
        }

        .btn-secondary:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 20px rgba(74, 222, 128, 0.3);
        }

        .btn-danger {
            background: linear-gradient(135deg, #f87171 0%, #ef4444 100%);
            color: #fff;
        }

        /* Brightness sliders */
        .brightness-row {
            display: flex;
            gap: 15px;
            margin-bottom: 10px;
        }

        .brightness-item {
            flex: 1;
        }

        .brightness-value {
            text-align: center;
            font-size: 16px;
            font-weight: 300;
            margin-bottom: 2px;
        }

        input[type="range"] {
            width: 100%;
            height: 8px;
            border-radius: 4px;
            background: rgba(0,0,0,0.3);
            -webkit-appearance: none;
        }

        input[type="range"]::-webkit-slider-thumb {
            -webkit-appearance: none;
            width: 20px;
            height: 20px;
            border-radius: 50%;
            background: #4ade80;
            cursor: pointer;
        }

        /* Threshold visualization */
        .threshold-visual {
            position: relative;
            height: 40px;
            border-radius: 6px;
            margin: 10px 0;
            overflow: hidden;
            background: linear-gradient(to right, #1e1b4b 0%, #312e81 30%, #4f46e5 50%, #fbbf24 70%, #fef3c7 100%);
        }

        .threshold-zones {
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            display: flex;
        }

        .zone-night {
            background: rgba(30, 27, 75, 0.85);
            transition: width 0.3s;
        }

        .zone-hysteresis {
            background: rgba(79, 70, 229, 0.4);
            border-left: 2px dashed rgba(255,255,255,0.3);
            border-right: 2px dashed rgba(255,255,255,0.3);
            transition: width 0.3s;
        }

        .zone-day {
            background: rgba(254, 243, 199, 0.15);
            flex: 1;
            transition: width 0.3s;
        }

        .threshold-marker {
            position: absolute;
            top: 0;
            bottom: 0;
            width: 3px;
            background: #fff;
            transform: translateX(-50%);
            box-shadow: 0 0 10px rgba(255,255,255,0.5);
            transition: left 0.3s;
        }

        .lux-indicator {
            position: absolute;
            top: 50%;
            transform: translate(-50%, -50%);
            width: 12px;
            height: 12px;
            background: #ef4444;
            border: 2px solid #fff;
            border-radius: 50%;
            box-shadow: 0 0 10px rgba(239, 68, 68, 0.8);
            transition: left 0.5s;
            z-index: 10;
        }

        .threshold-labels {
            display: flex;
            justify-content: space-between;
            font-size: 10px;
            color: #666;
            margin-top: 5px;
        }

        .threshold-labels span {
            text-transform: uppercase;
        }

        .threshold-info {
            display: flex;
            justify-content: space-between;
            font-size: 11px;
            color: #888;
            margin-bottom: 8px;
            padding: 0 5px;
        }

        .threshold-info .value {
            color: #fff;
            font-weight: 500;
        }

        /* Status info */
        .info-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 8px;
        }

        .info-item {
            background: rgba(0,0,0,0.2);
            padding: 8px 10px;
            border-radius: 6px;
        }

        .info-label {
            font-size: 9px;
            color: #666;
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        .info-value {
            font-size: 14px;
            margin-top: 2px;
            font-weight: 300;
        }

        .current-message {
            background: rgba(0,0,0,0.3);
            padding: 8px 10px;
            border-radius: 6px;
            font-family: monospace;
            font-size: 11px;
            word-break: break-all;
        }

        .toast {
            position: fixed;
            bottom: 20px;
            right: 20px;
            background: #4ade80;
            color: #000;
            padding: 15px 25px;
            border-radius: 8px;
            font-weight: 500;
            transform: translateY(100px);
            opacity: 0;
            transition: all 0.3s;
        }

        .toast.show {
            transform: translateY(0);
            opacity: 1;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>FRIXOS</h1>
        <div><span class="status-dot"></span><span id="connection-status">Connected</span></div>
    </div>

    <div class="container">
        <div class="panel logs-panel">
            <div class="panel-header">Live Logs</div>
            <div class="logs-container" id="logs"></div>
        </div>

        <div class="panel">
            <div class="panel-header">Controls</div>
            <div class="panel-content">

                <div class="control-group">
                    <label>Device Info</label>
                    <div class="info-grid">
                        <div class="info-item">
                            <div class="info-label">Version</div>
                            <div class="info-value" id="info-version">--</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">Uptime</div>
                            <div class="info-value" id="info-uptime">--</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">Light</div>
                            <div class="info-value" id="info-lux">--</div>
                        </div>
                        <div class="info-item">
                            <div class="info-label">IP</div>
                            <div class="info-value" id="info-ip">--</div>
                        </div>
                    </div>
                </div>

                <div class="control-group">
                    <label>Current Message</label>
                    <div class="current-message" id="current-message">Loading...</div>
                </div>

                <div class="control-group">
                    <label>Set Message</label>
                    <input type="text" id="message-input" placeholder="Enter message...">
                    <button class="btn btn-primary" onclick="setMessage()">Update Message</button>
                </div>

                <div class="control-group">
                    <label>Brightness</label>
                    <div class="brightness-row">
                        <div class="brightness-item">
                            <div class="brightness-value"><span id="day-val">100</span>%</div>
                            <input type="range" id="day-brightness" min="0" max="100" value="100" oninput="updateBrightnessDisplay()">
                            <div style="text-align:center;font-size:11px;color:#666;margin-top:5px;">DAY</div>
                        </div>
                        <div class="brightness-item">
                            <div class="brightness-value"><span id="night-val">30</span>%</div>
                            <input type="range" id="night-brightness" min="0" max="100" value="30" oninput="updateBrightnessDisplay()">
                            <div style="text-align:center;font-size:11px;color:#666;margin-top:5px;">NIGHT</div>
                        </div>
                    </div>
                    <button class="btn btn-secondary" onclick="setBrightness()">Apply Brightness</button>
                </div>

                <div class="control-group">
                    <label>Day/Night Threshold</label>
                    <div class="threshold-info">
                        <span>Night: &lt;<span class="value" id="night-threshold-val">5</span> lux</span>
                        <span>Current: <span class="value" id="current-lux-val">--</span> lux</span>
                        <span>Day: &gt;<span class="value" id="day-threshold-val">5</span> lux</span>
                    </div>
                    <div class="threshold-visual">
                        <div class="threshold-zones">
                            <div class="zone-night" id="zone-night"></div>
                            <div class="zone-hysteresis" id="zone-hysteresis"></div>
                            <div class="zone-day"></div>
                        </div>
                        <div class="threshold-marker" id="threshold-marker"></div>
                        <div class="lux-indicator" id="lux-indicator"></div>
                    </div>
                    <div class="threshold-labels">
                        <span>Night</span>
                        <span>Threshold</span>
                        <span>Day</span>
                    </div>
                    <div class="brightness-row" style="margin-top:15px;">
                        <div class="brightness-item">
                            <div class="brightness-value"><span id="threshold-val">5</span></div>
                            <input type="range" id="threshold-slider" min="1" max="50" value="5" oninput="updateThresholdDisplay()">
                            <div style="text-align:center;font-size:11px;color:#666;margin-top:5px;">THRESHOLD (lux)</div>
                        </div>
                        <div class="brightness-item">
                            <div class="brightness-value"><span id="sensitivity-val">0</span></div>
                            <input type="range" id="sensitivity-slider" min="0" max="25" value="0" oninput="updateThresholdDisplay()">
                            <div style="text-align:center;font-size:11px;color:#666;margin-top:5px;">SENSITIVITY (lux)</div>
                        </div>
                    </div>
                    <button class="btn btn-secondary" onclick="setThresholds()">Apply Thresholds</button>
                </div>

                <div class="control-group">
                    <label>Power</label>
                    <div class="brightness-value"><span id="power-val">750</span></div>
                    <input type="range" id="power-slider" min="1" max="1023" value="750" oninput="updatePowerDisplay()">
                    <div style="display:flex;justify-content:space-between;font-size:11px;color:#666;margin-top:5px;">
                        <span>1</span>
                        <span>MAX POWER (1-1023)</span>
                        <span>1023</span>
                    </div>
                    <button class="btn btn-secondary" onclick="setPower()">Apply Power</button>
                </div>

                <div class="control-group">
                    <button class="btn btn-danger" onclick="restartDevice()">Restart Device</button>
                </div>

            </div>
        </div>
    </div>

    <div class="toast" id="toast"></div>

    <script>
        let seenLogs = new Set();

        function showToast(msg) {
            const toast = document.getElementById('toast');
            toast.textContent = msg;
            toast.classList.add('show');
            setTimeout(() => toast.classList.remove('show'), 3000);
        }

        function updateBrightnessDisplay() {
            document.getElementById('day-val').textContent = document.getElementById('day-brightness').value;
            document.getElementById('night-val').textContent = document.getElementById('night-brightness').value;
        }

        function updatePowerDisplay() {
            document.getElementById('power-val').textContent = document.getElementById('power-slider').value;
        }

        function updateThresholdDisplay() {
            const threshold = parseInt(document.getElementById('threshold-slider').value);
            const sensitivity = parseInt(document.getElementById('sensitivity-slider').value);

            // Cap sensitivity at threshold value
            const cappedSensitivity = Math.min(sensitivity, threshold);
            if (sensitivity > threshold) {
                document.getElementById('sensitivity-slider').value = cappedSensitivity;
            }

            const nightMax = threshold - cappedSensitivity;
            const dayMin = threshold + cappedSensitivity;

            document.getElementById('threshold-val').textContent = threshold;
            document.getElementById('sensitivity-val').textContent = cappedSensitivity;
            document.getElementById('night-threshold-val').textContent = nightMax;
            document.getElementById('day-threshold-val').textContent = dayMin;

            updateThresholdVisual(threshold, cappedSensitivity);
        }

        function updateThresholdVisual(threshold, sensitivity) {
            const maxLux = 50; // Scale for visualization
            const nightMax = threshold - sensitivity;
            const dayMin = threshold + sensitivity;

            // Calculate percentages
            const nightWidth = (nightMax / maxLux) * 100;
            const hysteresisWidth = ((dayMin - nightMax) / maxLux) * 100;
            const thresholdPos = (threshold / maxLux) * 100;

            document.getElementById('zone-night').style.width = Math.max(0, nightWidth) + '%';
            document.getElementById('zone-hysteresis').style.width = Math.max(0, hysteresisWidth) + '%';
            document.getElementById('threshold-marker').style.left = thresholdPos + '%';
        }

        function updateLuxIndicator(lux) {
            const maxLux = 50;
            const pos = Math.min((lux / maxLux) * 100, 100);
            document.getElementById('lux-indicator').style.left = pos + '%';
            document.getElementById('current-lux-val').textContent = Math.round(lux);
        }

        async function setThresholds() {
            const threshold = parseInt(document.getElementById('threshold-slider').value);
            const sensitivity = parseInt(document.getElementById('sensitivity-slider').value);

            const resp = await fetch('/api/thresholds', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({threshold: threshold, sensitivity: sensitivity})
            });

            if (resp.ok) {
                showToast('Thresholds updated!');
            }
        }

        async function fetchStatus() {
            try {
                const resp = await fetch('/api/status');
                const data = await resp.json();

                document.getElementById('info-version').textContent = data.version;
                document.getElementById('info-ip').textContent = data.ip_address;
                document.getElementById('info-lux').textContent = Math.round(data.lux) + ' lux';
                updateLuxIndicator(data.lux);

                const hours = Math.floor(data.uptime / 3600);
                const mins = Math.floor((data.uptime % 3600) / 60);
                document.getElementById('info-uptime').textContent = hours + 'h ' + mins + 'm';

                // Update logs
                const logsDiv = document.getElementById('logs');
                data.system_logs.forEach(log => {
                    if (!seenLogs.has(log)) {
                        seenLogs.add(log);
                        const div = document.createElement('div');
                        div.className = 'log-line new';
                        div.textContent = log;
                        logsDiv.appendChild(div);
                        setTimeout(() => div.classList.remove('new'), 2000);
                    }
                });
                logsDiv.scrollTop = logsDiv.scrollHeight;

            } catch (e) {
                document.getElementById('connection-status').textContent = 'Disconnected';
            }
        }

        async function fetchSettings() {
            const resp = await fetch('/api/settings');
            const data = await resp.json();

            document.getElementById('current-message').textContent = data.p16 || 'Not set';
            document.getElementById('day-brightness').value = data.p23[0];
            document.getElementById('night-brightness').value = data.p23[1];
            document.getElementById('power-slider').value = data.p43 || 750;
            document.getElementById('threshold-slider').value = data.p21 || 5;
            document.getElementById('sensitivity-slider').value = data.p20 || 0;
            updateBrightnessDisplay();
            updatePowerDisplay();
            updateThresholdDisplay();
        }

        async function setMessage() {
            const msg = document.getElementById('message-input').value;
            if (!msg) return;

            const resp = await fetch('/api/message', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({message: msg})
            });

            if (resp.ok) {
                showToast('Message updated!');
                document.getElementById('message-input').value = '';
                fetchSettings();
            }
        }

        async function setBrightness() {
            const day = document.getElementById('day-brightness').value;
            const night = document.getElementById('night-brightness').value;

            const resp = await fetch('/api/brightness', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({day: parseInt(day), night: parseInt(night)})
            });

            if (resp.ok) {
                showToast('Brightness updated!');
            }
        }

        async function setPower() {
            const power = document.getElementById('power-slider').value;

            const resp = await fetch('/api/power', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({power: parseInt(power)})
            });

            if (resp.ok) {
                showToast('Power updated!');
            }
        }

        async function restartDevice() {
            if (!confirm('Restart the Frixos clock?')) return;

            await fetch('/api/restart', {method: 'POST'});
            showToast('Restarting...');
        }

        // Enter key to send message
        document.getElementById('message-input').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') setMessage();
        });

        // Initial load
        fetchStatus();
        fetchSettings();

        // Poll for updates
        setInterval(fetchStatus, 2000);
        setInterval(fetchSettings, 10000);
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/api/status')
def api_status():
    return jsonify(client.get_status())

@app.route('/api/settings')
def api_settings():
    return jsonify(client.get_settings())

@app.route('/api/message', methods=['POST'])
def api_message():
    data = request.get_json()
    msg = data.get('message', '')
    # Append weather tokens
    full_msg = f"{msg} | [temp] | sun [rise]-[set]"
    client.set_message(full_msg)
    return jsonify({'success': True})

@app.route('/api/brightness', methods=['POST'])
def api_brightness():
    data = request.get_json()
    client.set_brightness(data['day'], data['night'])
    return jsonify({'success': True})

@app.route('/api/power', methods=['POST'])
def api_power():
    data = request.get_json()
    client.set_power(data['power'])
    return jsonify({'success': True})

@app.route('/api/thresholds', methods=['POST'])
def api_thresholds():
    data = request.get_json()
    client.set_thresholds(data['threshold'], data['sensitivity'])
    return jsonify({'success': True})

@app.route('/api/restart', methods=['POST'])
def api_restart():
    client.restart()
    return jsonify({'success': True})

if __name__ == '__main__':
    print()
    print("=" * 50)
    print("FRIXOS DASHBOARD")
    print("=" * 50)
    print()
    print("Open in your browser:")
    print("  http://localhost:5000")
    print()
    print("Press Ctrl+C to stop")
    print("=" * 50)
    print()
    app.run(host='0.0.0.0', port=5000, debug=False)
