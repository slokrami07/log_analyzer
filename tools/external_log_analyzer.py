import subprocess
import os
import sys


def run_ubx_log_analyzer(log_file_path):
    """
    Runs the UBX LogAnalyzer tool safely.
    Fixes: Absolute Paths and Python Environment issues.
    """
    # 1. Define paths
    tool_dir = os.path.abspath("tools/LogAnalyzer")
    tool_script = "loganalyzer.py"  # The script name inside that folder

    # 2. CRITICAL FIX: Convert log path to Absolute Path
    # The tool is running inside 'tools/LogAnalyzer', so it can't find 'uploads/file.log'
    # unless we give it the FULL path (e.g., C:\Users\Project\uploads\file.log)
    abs_log_path = os.path.abspath(log_file_path)

    # Validation
    full_script_path = os.path.join(tool_dir, tool_script)
    if not os.path.exists(full_script_path):
        return f"❌ Configuration Error: Could not find {full_script_path}"

    if not os.path.exists(abs_log_path):
        return f"❌ Input Error: The log file does not exist at {abs_log_path}"

    try:
        # 3. Construct the command
        # Uses sys.executable to ensure we use the correct Python environment
        cmd = [sys.executable, tool_script, "analyze", abs_log_path]

        # 4. Run the tool
        # cwd=tool_dir ensures the tool finds its own internal config files
        result = subprocess.run(
            cmd,
            cwd=tool_dir,
            capture_output=True,
            text=True
        )

        # 5. Check for Success
        if result.returncode != 0:
            # Combine stdout and stderr because some tools print errors to stdout
            error_msg = result.stderr if result.stderr else result.stdout
            return f"❌ Tool Error:\n{error_msg}"

        return f"✅ UBX Analyzer Output:\n{result.stdout[:2000]}"

    except Exception as e:
        return f"❌ Wrapper Exception: {str(e)}"