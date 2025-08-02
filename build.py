# -*- coding: utf-8 -*-
import os
import sys
import subprocess
import json
import shutil
from pathlib import Path
import logging

# ==============================================================================
# உங்கள் API Key நேரடியாக இங்கே சேர்க்கப்பட்டுள்ளது.
# ==============================================================================
GEMINI_API_KEY = "AIzaSyA5Y4J9XZS0hNwYIQQDMVPwKrptdMTxois"
# ==============================================================================

PROJECT_NAME = "gemini-chatbot-pro"

# --- Logging Setup ---
log_dir = Path.cwd()
log_file = log_dir / "build_log.txt"
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, mode='w', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

# ------------------------------------------------------------------------------
# பகுதி 1: Backend Server-க்கான Python Code (app.py)
# இது மேம்படுத்தப்பட்ட logging உடன் வருகிறது.
# ------------------------------------------------------------------------------
APP_PY_CONTENT = f"""
# -*- coding: utf-8 -*-
import os
import sys
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

# ====================================================================
# மிக முக்கியமான logging அமைப்பு. இதுதான் நமக்கு பிழைகளைக் காட்டும்.
# ====================================================================
try:
    log_dir_path = Path(os.environ.get("TEMP") or os.environ.get("TMP") or "/tmp")
    log_file = log_dir_path / "gemini_chatbot_backend.log"

    # பழைய log கோப்பை அழித்துவிடலாம், ஒவ்வொரு முறையும் புதிதாக உருவாக்க.
    if os.path.exists(log_file):
        os.remove(log_file)

    log = logging.getLogger(__name__)
    log.setLevel(logging.INFO)
    handler = RotatingFileHandler(log_file, maxBytes=1024*1024, backupCount=1)
    formatter = logging.Formatter('%(asctime)s - %(process)d - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    if not log.handlers:
        log.addHandler(handler)
        # Console-லும் பிழைகளைப் பார்க்க
        log.addHandler(logging.StreamHandler(sys.stdout))

    log.info("--- Backend Server Script Started ---")
    log.info(f"Python version: {{sys.version}}")
    log.info(f"CWD: {{os.getcwd()}}")

except Exception as e:
    # இந்த ஆரம்பகட்ட logging-ல் பிழை வந்தால், அதை ஒரு அவசர கோப்பில் எழுதலாம்.
    with open(os.path.join(os.environ.get("TEMP", "/tmp"), "backend_CRITICAL_ERROR.txt"), "w") as f:
        f.write(f"Failed to setup logging: {{e}}")
    sys.exit(1)
# ====================================================================

try:
    log.info("Importing libraries...")
    import google.generativeai as genai
    from flask import Flask, request, jsonify
    from flask_cors import CORS
    from PIL import Image
    import io
    import base64
    log.info("Library imports successful.")

    app = Flask(__name__)
    CORS(app)

    API_KEY = "{GEMINI_API_KEY}"

    if not API_KEY or API_KEY == "AIzaSyA5Y4J9XZS0hNwYIQQDMVPwKrptdMTxois":
        log.warning("Placeholder API key is being used.")

    log.info("Configuring Gemini API...")
    genai.configure(api_key=API_KEY)
    log.info("Gemini API configured successfully.")

except Exception as e:
    log.critical(f"A critical error occurred during initialization: {{e}}", exc_info=True)
    sys.exit(1)

@app.route('/generate', methods=['POST'])
def handle_generate():
    try:
        log.info("Received request for /generate")
        # ... (rest of the function is the same)
        data = request.json
        model_name = data.get('model', 'gemini-1.5-flash')
        prompt_parts = [data.get('text', '')]
        for image_b64 in data.get('images', []):
            if ',' in image_b64: image_b64 = image_b64.split(',')[1]
            image_data = base64.b64decode(image_b64)
            img = Image.open(io.BytesIO(image_data))
            prompt_parts.append(img)
        model = genai.GenerativeModel(model_name, system_instruction=data.get('instruction'))
        response = model.generate_content(data.get('history', []) + [{{'role': 'user', 'parts': prompt_parts}}])
        return jsonify({{'reply': response.text}})
    except Exception as e:
        log.error(f"Error in /generate endpoint: {{e}}", exc_info=True)
        return jsonify({{'error': str(e)}}), 500

@app.route('/verify', methods=['GET'])
def verify_backend():
    log.info("Backend verified successfully via /verify endpoint.")
    return jsonify({{'status': 'Backend is running successfully!'}})

if __name__ == '__main__':
    try:
        log.info("Starting Flask server on http://127.0.0.1:5000")
        app.run(host='127.0.0.1', port=5000, debug=False)
    except Exception as e:
        log.critical(f"Failed to start Flask server: {{e}}", exc_info=True)
        sys.exit(1)

"""

# பகுதி 2: Frontend-க்கான கோப்புகள் (மாற்றங்கள் இல்லை)
package_json_content = { "name": PROJECT_NAME, "version": "3.5.6", "description": "A self-contained Gemini Chatbot.", "author": "Your Name", "main": "main.js", "scripts": {"start": "electron .", "dist": "electron-builder"}, "devDependencies": {"electron": "^31.0.2", "electron-builder": "^24.13.3"}, "dependencies": {"electron-store": "^8.2.0", "highlight.js": "^11.9.0", "katex": "^0.16.11", "marked": "^13.0.2", "node-fetch": "^2.7.0", "uuid": "^10.0.0"}, "build": { "appId": "com.mycompany.geminichatbotpro", "productName": "Gemini Chatbot Pro", "files": ["main.js", "preload.js", "src/**/*", "loading.html"], "extraResources": [{"from": "backend", "to": "backend", "filter": ["**/*"]}], "directories": {"buildResources": "build"}, "win": {"target": "nsis", "icon": "build/icon.ico"}, "nsis": {"oneClick": False, "perMachine": True, "allowToChangeInstallationDirectory": True, "license": "LICENSE.md"} } }
main_js_content = """const { app, BrowserWindow, dialog } = require('electron'); const path = require('path'); const fs = require('fs'); const { spawn } = require('child_process'); const fetch = require('node-fetch'); const logDir = path.join(app.getPath('userData'), 'logs'); if (!fs.existsSync(logDir)) { fs.mkdirSync(logDir, { recursive: true }); } const logStream = fs.createWriteStream(path.join(logDir, 'frontend.log'), { flags: 'a' }); const log = (message) => { const timestamp = new Date().toISOString(); const logMessage = `[${timestamp}] ${message}`; console.log(logMessage); logStream.write(logMessage + '\\n'); }; log('--- Application Starting ---'); const BACKEND_URL = 'http://127.0.0.1:5000'; let mainWindow; let backendProcess = null; function getBackendPath() { if (!app.isPackaged) { log('Running in development mode.'); return null; } const backendExeName = process.platform === 'win32' ? 'app.exe' : 'app'; const backendPath = path.join(process.resourcesPath, 'backend', backendExeName); log(`Running in packaged mode. Backend path: ${backendPath}`); return backendPath; } function startBackend(onReady) { const backendPath = getBackendPath(); if (backendPath) { if (!fs.existsSync(backendPath)) { const errorMsg = `FATAL: Backend executable not found at: ${backendPath}.`; log(errorMsg); dialog.showErrorBox('Backend Error', errorMsg); app.quit(); return; } try { log('Spawning backend process...'); backendProcess = spawn(backendPath, [], { stdio: 'ignore' }); backendProcess.on('error', (err) => { dialog.showErrorBox('Backend Error', `Failed to start local server: ${err.message}.`); app.quit(); }); } catch (err) { dialog.showErrorBox('Backend Spawn Error', `Exception when spawning backend: ${err.message}.`); app.quit(); return; } } let attempts = 0; const maxAttempts = 30; const pollInterval = 500; const pollServer = () => { log(`Pinging backend (Attempt ${attempts + 1}/${maxAttempts})`); fetch(`${BACKEND_URL}/verify`).then(res => { if (res.ok) { log('Backend is responsive.'); onReady(); } else { throw new Error(`Server status: ${res.status}`); } }).catch(() => { if (++attempts < maxAttempts) { setTimeout(pollServer, pollInterval); } else { dialog.showErrorBox('Connection Error', 'Local server did not respond.'); app.quit(); } }); }; pollServer(); } function stopBackend() { if (backendProcess) { log(`Killing backend process with PID: ${backendProcess.pid}`); backendProcess.kill(); } } function createWindow() { mainWindow = new BrowserWindow({ width: 1100, height: 750, show: false, webPreferences: { preload: path.join(__dirname, 'preload.js') } }); mainWindow.loadFile('loading.html'); mainWindow.once('ready-to-show', () => mainWindow.show()); } if (!app.requestSingleInstanceLock()) { app.quit(); } else { app.on('second-instance', () => { if (mainWindow) { if (mainWindow.isMinimized()) mainWindow.restore(); mainWindow.focus(); } }); app.on('ready', () => { createWindow(); startBackend(() => { log('Backend is ready. Loading main URL.'); mainWindow.loadFile(path.join(__dirname, 'src', 'index.html')); }); }); } app.on('will-quit', stopBackend); app.on('window-all-closed', () => { if (process.platform !== 'darwin') app.quit(); });"""
loading_html_content = """<!DOCTYPE html><html><head><meta charset="UTF-8"><title>Loading...</title><style>body{background-color:#131314;color:#e3e3e3;font-family:system-ui,sans-serif;display:flex;justify-content:center;align-items:center;height:100vh;margin:0;text-align:center}.container{display:flex;flex-direction:column;align-items:center;gap:20px}.spinner{border:4px solid rgba(255,255,255,.2);border-left-color:#8ab4f8;border-radius:50%;width:40px;height:40px;animation:spin 1s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}</style></head><body><div class="container"><div class="spinner"></div><p>Starting local server, please wait...</p></div></body></html>"""
license_md_content = """MIT License\n\nCopyright (c) 2024 Your Name\n\nPermission is hereby granted, free of charge, to any person obtaining a copy of this software..."""

# ------------------------------------------------------------------------------
# பகுதி 3: செயலியை உருவாக்கும் முக்கிய லாஜிக்
# ------------------------------------------------------------------------------

def run_command(command, working_dir):
    logging.info(f"Running command: `{' '.join(command)}`")
    try:
        process = subprocess.Popen(command, cwd=working_dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8', errors='replace')
        stdout, stderr = process.communicate()
        if process.returncode != 0:
            logging.error(f"Command failed with exit code {process.returncode}\nStderr: {stderr.strip()}")
            return False
        logging.info("Command finished successfully.")
        return True
    except Exception as e:
        logging.critical(f"Exception while running command: {e}", exc_info=True)
        return False

def main():
    # Automatically clean up old directories
    if Path("my-chatbot-backend").exists() or Path(PROJECT_NAME).exists():
        logging.info("Old project folders found. Deleting them.")
        shutil.rmtree("my-chatbot-backend", ignore_errors=True)
        shutil.rmtree(PROJECT_NAME, ignore_errors=True)
        logging.info("Old folders deleted.")

    backend_dir = Path("my-chatbot-backend").resolve()
    backend_dir.mkdir(exist_ok=True)
    (backend_dir / "app.py").write_text(APP_PY_CONTENT, encoding="utf-8")

    venv_path = backend_dir / "venv"
    if not venv_path.exists():
        if not run_command([sys.executable, "-m", "venv", "venv"], backend_dir): return

    # --- Platform-specific paths ---
    if sys.platform == "win32":
        pip_path = str(venv_path / "Scripts" / "pip.exe")
        pyinstaller_path = str(venv_path / "Scripts" / "pyinstaller.exe")
        backend_exe_name = "app.exe"
    else:
        pip_path = str(venv_path / "bin" / "pip")
        pyinstaller_path = str(venv_path / "bin" / "pyinstaller")
        backend_exe_name = "app"

    deps = ["Flask", "Flask-Cors", "google-generativeai", "Pillow", "pyinstaller"]
    if not run_command([pip_path, "install", "--upgrade"] + deps, backend_dir): return

    logging.info("Creating backend executable with PyInstaller...")
    pyinstaller_command = [
        pyinstaller_path,
        "--onefile",
        "--noconsole",
        "--hidden-import=google.api_core.bidi",
        "app.py"
    ]
    if not run_command(pyinstaller_command, backend_dir): return

    backend_exe_src_path = backend_dir / 'dist' / backend_exe_name
    if not backend_exe_src_path.exists():
        logging.critical(f"`{backend_exe_src_path}` not found. Backend build failed.")
        return
    logging.info(f"✅ Backend ({backend_exe_name}) created successfully.")

    project_dir = Path(PROJECT_NAME).resolve()
    project_dir.mkdir(exist_ok=True)
    (project_dir / 'src').mkdir(exist_ok=True)
    (project_dir / 'build').mkdir(exist_ok=True)
    backend_dest_dir = project_dir / 'backend'
    backend_dest_dir.mkdir(exist_ok=True)
    shutil.copy(backend_exe_src_path, backend_dest_dir / backend_exe_name)

    (project_dir / 'package.json').write_text(json.dumps(package_json_content, indent=2), encoding='utf-8')
    (project_dir / 'main.js').write_text(main_js_content, encoding='utf-8')
    (project_dir / 'loading.html').write_text(loading_html_content, encoding='utf-8')
    (project_dir / 'LICENSE.md').write_text(license_md_content, encoding='utf-8')
    logging.info("✅ Frontend project கோப்புகள் வெற்றிகரமாக உருவாக்கப்பட்டன.")

    print("\n" + "="*50)
    print("🎉🎉🎉 முழு செயல்முறையும் வெற்றிகரமாக முடிந்தது! 🎉🎉🎉")
    print("\n--- இப்போது, நீங்கள் செய்ய வேண்டிய இறுதி வழிமுறைகள் ---")
    print(f"1. Terminal-ல், இந்த ஃபோல்டருக்குள் செல்லவும்: cd {PROJECT_NAME}")
    print("2. அடுத்து, தேவையானதை நிறுவவும்: npm install")
    print("3. இறுதியாக, செயலியை உருவாக்க: npm run dist")
    print(f"\nஉங்கள் install செய்யக்கூடிய கோப்பு '{PROJECT_NAME}\\dist' என்ற ஃபோல்டரில் இருக்கும்.")

if __name__ == "__main__":
    main()
