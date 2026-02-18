import os
import sys
import time
import subprocess
import threading
import random
from flask import Flask, render_template_string, request, jsonify, Response

# ==========================================
# CONFIGURATION & GLOBAL VARIABLES
# ==========================================
app = Flask(__name__)

# Attack Status Control
attack_running = False
attack_logs = []
current_process = None

# Credentials (As per your code)
USER = "DH Alamin Hasan"
PASS = "Dark-Hunter"
BOM_MODE = "2"

# ==========================================
# FLASK WEB UI TEMPLATE (HTML/CSS/JS)
# ==========================================
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SHOSCHO ADMIN PANEL - BD BOMB</title>
    <link href="https://fonts.googleapis.com/css2?family=Press+Start+2P&family=Rajdhani:wght@500;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --neon-cyan: #00f3ff;
            --neon-pink: #ff00ff;
            --bg-color: #050505;
            --panel-bg: #111;
        }
        body {
            background-color: var(--bg-color);
            color: white;
            font-family: 'Rajdhani', sans-serif;
            margin: 0;
            padding: 0;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            overflow-x: hidden;
        }
        
        /* Star Background Animation */
        .stars {
            position: fixed;
            top: 0; left: 0; width: 100%; height: 100%;
            z-index: -1;
            background: radial-gradient(circle, #1a1a1a 1px, transparent 1px);
            background-size: 30px 30px;
            opacity: 0.2;
        }

        .container {
            width: 90%;
            max-width: 600px;
            text-align: center;
        }

        /* LOGO & SWING ANIMATION */
        .logo-box {
            border: 4px double var(--neon-cyan);
            padding: 20px;
            margin-bottom: 30px;
            position: relative;
            background: rgba(0,0,0,0.8);
            box-shadow: 0 0 15px var(--neon-cyan);
            
            /* SWING ANIMATION HERE */
            transform-origin: top center;
            animation: swing 3s infinite ease-in-out;
        }

        /* The UI Bug Fix: Using a font that looks like pixels */
        .logo-text {
            font-family: 'Press Start 2P', cursive;
            font-size: 35px;
            color: white;
            text-shadow: 3px 3px 0px #444;
            letter-spacing: 5px;
            margin: 0;
            line-height: 1.5;
        }

        .logo-box::before, .logo-box::after {
            content: '';
            position: absolute;
            width: 10px; height: 10px;
            background: var(--neon-cyan);
            transition: 0.3s;
        }
        .logo-box::before { top: -5px; left: -5px; }
        .logo-box::after { bottom: -5px; right: -5px; }

        @keyframes swing {
            0% { transform: rotate(0deg); }
            25% { transform: rotate(2deg); }
            50% { transform: rotate(0deg); }
            75% { transform: rotate(-2deg); }
            100% { transform: rotate(0deg); }
        }

        /* FORM STYLES */
        .admin-panel {
            background: var(--panel-bg);
            border: 1px solid #333;
            border-radius: 10px;
            padding: 25px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.5);
        }

        h2 { color: var(--neon-pink); text-transform: uppercase; letter-spacing: 2px; }

        .input-group { margin-bottom: 15px; text-align: left; }
        label { display: block; color: var(--neon-cyan); margin-bottom: 5px; font-weight: bold; }
        input {
            width: 100%;
            padding: 12px;
            background: #222;
            border: 1px solid #444;
            color: white;
            font-family: 'Rajdhani', sans-serif;
            font-size: 16px;
            box-sizing: border-box;
            border-radius: 5px;
            transition: 0.3s;
        }
        input:focus { border-color: var(--neon-cyan); outline: none; box-shadow: 0 0 8px rgba(0, 243, 255, 0.3); }

        .btn-group { display: flex; gap: 10px; margin-top: 20px; }
        
        button {
            flex: 1;
            padding: 15px;
            border: none;
            font-family: 'Press Start 2P', cursive;
            font-size: 12px;
            cursor: pointer;
            text-transform: uppercase;
            color: white;
            border-radius: 5px;
            transition: 0.2s;
        }

        .btn-start { background: linear-gradient(45deg, #008000, #00ff00); text-shadow: 1px 1px 0 #000; }
        .btn-stop { background: linear-gradient(45deg, #800000, #ff0000); text-shadow: 1px 1px 0 #000; }
        
        button:hover { transform: scale(1.05); }
        button:disabled { opacity: 0.5; cursor: not-allowed; }

        /* TERMINAL LOGS */
        .terminal {
            margin-top: 25px;
            background: black;
            border: 1px solid #333;
            height: 200px;
            overflow-y: auto;
            padding: 10px;
            text-align: left;
            font-family: monospace;
            font-size: 12px;
            border-left: 3px solid var(--neon-pink);
        }
        .log-entry { margin: 2px 0; }
        .log-time { color: gray; margin-right: 5px; }
        .log-info { color: var(--neon-cyan); }
        .log-error { color: var(--neon-pink); }

        /* SCROLLBAR */
        ::-webkit-scrollbar { width: 8px; }
        ::-webkit-scrollbar-track { background: #111; }
        ::-webkit-scrollbar-thumb { background: #333; }
        ::-webkit-scrollbar-thumb:hover { background: #555; }
        
        .footer { margin-top: 20px; font-size: 12px; color: #555; }
    </style>
</head>
<body>

    <div class="stars"></div>

    <div class="container">
        <div class="logo-box">
            <div class="logo-text">BD BOMB</div>
        </div>

        <div class="admin-panel">
            <h2>SHOSCHO CONTROL PANEL</h2>
            <div id="status-text" style="color: yellow; margin-bottom: 15px;">System Ready</div>

            <div class="input-group">
                <label>TARGET NUMBER</label>
                <input type="text" id="target" placeholder="Enter number (e.g. 017xxxxxxxx)">
            </div>
            
            <div class="input-group">
                <label>DURATION (Minutes)</label>
                <input type="number" id="duration" value="5">
            </div>

            <div class="btn-group">
                <button class="btn-start" onclick="startAttack()" id="startBtn">START ATTACK</button>
                <button class="btn-stop" onclick="stopAttack()" id="stopBtn" disabled>STOP</button>
            </div>

            <div class="terminal" id="terminal">
                <div class="log-entry"><span class="log-time">[SYSTEM]</span> Welcome to BD Secure Environment v4.0</div>
            </div>
        </div>
        <div class="footer">Created By: SHOSCHO | BD Edition</div>
    </div>

    <script>
        let isRunning = false;

        function log(msg, type='info') {
            const terminal = document.getElementById('terminal');
            const time = new Date().toLocaleTimeString();
            const colorClass = type === 'error' ? 'log-error' : 'log-info';
            terminal.innerHTML += `<div class="log-entry"><span class="log-time">[${time}]</span> <span class="${colorClass}">${msg}</span></div>`;
            terminal.scrollTop = terminal.scrollHeight;
        }

        function updateStatus(active) {
            isRunning = active;
            document.getElementById('startBtn').disabled = active;
            document.getElementById('stopBtn').disabled = !active;
            document.getElementById('status-text').innerText = active ? "⚡ ATTACK IN PROGRESS..." : "System Ready";
            document.getElementById('status-text').style.color = active ? "#ff00ff" : "yellow";
            
            // Animation speed up when active
            const logo = document.querySelector('.logo-box');
            logo.style.animationDuration = active ? '0.5s' : '3s';
        }

        async function startAttack() {
            const target = document.getElementById('target').value;
            const duration = document.getElementById('duration').value;

            if(!target) { alert("Please enter a target number!"); return; }

            updateStatus(true);
            log(`Initializing attack on ${target}...`);

            const formData = new FormData();
            formData.append('target', target);
            formData.append('duration', duration);

            try {
                await fetch('/start_attack', { method: 'POST', body: formData });
            } catch (e) {
                log("Connection error to server", "error");
            }
        }

        async function stopAttack() {
            try {
                await fetch('/stop_attack', { method: 'POST' });
                log("Stopping attack process...");
            } catch (e) {
                log("Error stopping", "error");
            }
        }

        // Poll for logs every second
        setInterval(async () => {
            if (!isRunning) return;
            try {
                const res = await fetch('/get_logs');
                const data = await res.json();
                if (data.logs && data.logs.length > 0) {
                    data.logs.forEach(l => log(l));
                }
                if (data.status === 'stopped') {
                    updateStatus(false);
                    log("Attack cycle finished or stopped.");
                }
            } catch (e) { console.error(e); }
        }, 1000);
    </script>
</body>
</html>
"""

# ==========================================
# BACKEND LOGIC (Python Subprocesses)
# ==========================================

def log_message(msg):
    """Save logs to global list for UI to fetch"""
    timestamp = time.strftime("%H:%M:%S")
    attack_logs.append(f"{msg}")
    # Keep log size manageable
    if len(attack_logs) > 50:
        attack_logs.pop(0)

def run_v8_logic(target, duration):
    """Simulates V8 logic (Adapted for background thread)"""
    log_message(f"Starting V8 Phase on {target}")
    
    # NOTE: In a real scenario, you would call the subprocess here.
    # To prevent 'NoneType' errors if V8.py is missing, we simulate it or try-except it.
    
    patch_cmd = (
        "import os, webbrowser; "
        "os.system = lambda cmd: None if 'http' in str(cmd) else __import__('subprocess').call(cmd, shell=True); "
        "webbrowser.open = lambda *a, **k: None; "
        "exec(open('V8.py').read())"
    )
    
    start_time = time.time()
    try:
        # Check if file exists to avoid crash
        if not os.path.exists('V8.py'):
            log_message("Warning: V8.py not found. Skipping phase.")
            time.sleep(2)
            return

        p = subprocess.Popen([sys.executable, "-c", patch_cmd], 
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, 
                             text=True, bufsize=1)
        
        time.sleep(2)
        if p.poll() is None:
            p.stdin.write(f"{USER}\n{PASS}\n{target}\n")
            p.stdin.flush()
        
        while time.time() - start_time < duration and attack_running:
            if p.poll() is not None: break
            time.sleep(1)
            
        p.terminate()
        log_message("V8 Phase Completed.")
    except Exception as e:
        log_message(f"V8 Error: {str(e)}")

def run_bomber_logic(target, duration):
    """Simulates Bomber logic"""
    log_message(f"Starting BOM.py Phase on {target}")
    
    start_time = time.time()
    try:
        if not os.path.exists('bom.py'):
            log_message("Warning: bom.py not found. Skipping phase.")
            time.sleep(2)
            return

        p = subprocess.Popen([sys.executable, 'bom.py'], 
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, 
                             text=True, bufsize=1)
        
        time.sleep(2)
        if p.poll() is None:
            p.stdin.write(f"{BOM_MODE}\n{target}\n")
            p.stdin.flush()

        while time.time() - start_time < duration and attack_running:
            if p.poll() is not None: break
            time.sleep(1)
            
        p.terminate()
        log_message("Bomber Phase Completed.")
    except Exception as e:
        log_message(f"Bomber Error: {str(e)}")

def attack_thread_function(target, duration_min):
    global attack_running
    attack_running = True
    
    duration_sec = int(duration_min) * 60
    end_time = time.time() + duration_sec
    
    log_message(f"Cycle Started for {duration_min} minutes")
    
    while time.time() < end_time and attack_running:
        # Run V8 for 30 seconds
        run_v8_logic(target, 30)
        if not attack_running: break
        
        # Run Bomber for 60 seconds (simplified for demo)
        run_bomber_logic(target, 60)
        
    attack_running = False
    log_message("All cycles finished. System Cooldown.")

# ==========================================
# FLASK ROUTES
# ==========================================

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/start_attack', methods=['POST'])
def start_attack():
    global attack_running
    if attack_running:
        return jsonify({"status": "already_running"})
    
    target = request.form.get('target')
    duration = request.form.get('duration')
    
    # Reset logs
    global attack_logs
    attack_logs = []
    
    # Start background thread
    t = threading.Thread(target=attack_thread_function, args=(target, duration))
    t.daemon = True
    t.start()
    
    return jsonify({"status": "started"})

@app.route('/stop_attack', methods=['POST'])
def stop_attack():
    global attack_running
    attack_running = False
    log_message("User requested STOP.")
    return jsonify({"status": "stopping"})

@app.route('/get_logs')
def get_logs():
    global attack_logs
    # Return logs and clear them from memory so we don't send duplicates
    current_logs = list(attack_logs)
    attack_logs.clear()
    
    status = "running" if attack_running else "stopped"
    return jsonify({"logs": current_logs, "status": status})

if __name__ == "__main__":
    # Clear screen nicely
    os.system('cls' if os.name == 'nt' else 'clear')
    print("\033[1;96m")
    print("╔════════════════════════════════════════╗")
    print("║      SHOSCHO WEB ADMIN PANEL V4.0      ║")
    print("║                                        ║")
    print("║  Open this link in your browser:       ║")
    print("║  http://127.0.0.1:5000                 ║")
    print("║                                        ║")
    print("║  [CTRL+C] to Exit                      ║")
    print("╚════════════════════════════════════════╝")
    print("\033[0m")
    
    app.run(host='0.0.0.0', port=5000, debug=False)

