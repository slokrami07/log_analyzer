import os
import json

# --- 1. DEFINE EXACT PATHS (Verified from your previous logs) ---
# The config file location
config_path = os.path.expandvars(r'%APPDATA%\Claude\claude_desktop_config.json')

# The Python executable in your virtual environment
python_path = r"C:\Users\mrudu\PycharmProjects\cyber_forensic_agentic\.venv\Scripts\python.exe"

# The silent server script
server_path = r"C:\Users\mrudu\PycharmProjects\cyber_forensic_agentic\server_silent.py"

# --- 2. CREATE THE CONFIG DATA ---
# We use the "command" mode because your Claude requires it
config_data = {
  "mcpServers": {
    "CyberForensics": {
      "command": python_path,
      "args": [server_path]
    }
  }
}

# --- 3. WRITE THE FILE ---
try:
    with open(config_path, 'w') as f:
        json.dump(config_data, f, indent=2)
    print("✅ SUCCESS: Config file overwritten.")
    print(f"Location: {config_path}")
    print("Mode: COMMAND (Correct)")
except Exception as e:
    print(f"❌ ERROR: {e}")