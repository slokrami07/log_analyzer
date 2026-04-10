import sys
import os
import queue
from fastmcp import FastMCP

# Initialize FastMCP in HTTP Mode
mcp = FastMCP("CyberForensics")

# --- Import Your Logic ---
try:
    from agents.manager import ManagerAgent
    from config import OUTPUT_FOLDER, UPLOAD_FOLDER
except ImportError as e:
    print(f"Error importing agents: {e}")
    sys.exit(1)


@mcp.tool()
def scan_log_file(file_path: str) -> str:
    """Scans a log file using the full Agentic Pipeline."""
    if not os.path.exists(file_path):
        return f"Error: File not found at {file_path}"

    try:
        # Create a dummy queue so ManagerAgent is happy
        dummy_queue = queue.Queue()
        agent = ManagerAgent(dummy_queue)

        print(f"Starting analysis on: {file_path}")
        agent.execute(file_path)

        # Check for results
        if os.path.exists(OUTPUT_FOLDER):
            reports = [f for f in os.listdir(OUTPUT_FOLDER) if f.endswith('.pdf')]
            images = [f for f in os.listdir(OUTPUT_FOLDER) if f.endswith('.png')]

            if reports:
                return f"✅ THREATS DETECTED.\nReports Generated: {', '.join(reports)}\nVisuals: {', '.join(images)}"

        return "Scan complete. No significant threats found."

    except Exception as e:
        return f"Analysis Failed: {str(e)}"


@mcp.tool()
def list_reports() -> list[str]:
    """Lists generated reports."""
    if os.path.exists(OUTPUT_FOLDER):
        return [f for f in os.listdir(OUTPUT_FOLDER) if f.endswith('.pdf')]
    return []


if __name__ == "__main__":
    # RUN IN COMMAND MODE (Safest for Demos)
    print("Starting in Stdio Mode...", file=sys.stderr)
    mcp.run()