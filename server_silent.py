import sys
import os


# --- CRITICAL: Redirect all prints to stderr ---
# This prevents text from interfering with the MCP JSON communication
class StderrPrinter:
    def write(self, message):
        sys.stderr.write(message)

    def flush(self):
        sys.stderr.flush()


sys.stdout = StderrPrinter()

# --- NOW IMPORT LIBRARIES ---
try:
    from fastmcp import FastMCP

    # Restore stdout JUST for FastMCP so it can talk to Claude
    real_stdout = sys.__stdout__
    sys.stdout = real_stdout

    mcp = FastMCP("CyberForensics")

    # Import agents safely
    from agents.ingestion import IngestionAgent
    from agents.detective import DetectiveAgent

    # Initialize quietly
    ingest = IngestionAgent()
    detective = DetectiveAgent()

except Exception as e:
    sys.stderr.write(f"CRITICAL INIT ERROR: {e}\n")
    sys.exit(1)


@mcp.tool()
def scan_log_file(file_path: str) -> str:
    """Scans a log file for threats."""
    # Ensure stdout is captured during execution too
    sys.stdout = StderrPrinter()

    try:
        if not os.path.exists(file_path):
            return f"Error: File not found at {file_path}"

        # Run Agents
        log_type = ingest.identify_log_type(file_path)
        df = ingest.parse_logs(file_path, log_type)
        df = detective.feature_engineering(df)
        df = detective.stateless_classification(df)

        attacks = df[df['label'] != 'benign']

        # RESTORE STDOUT TO RETURN RESULT
        sys.stdout = real_stdout

        if len(attacks) == 0:
            return "Scan complete. No threats detected."

        return f"THREATS DETECTED:\n{attacks['label'].value_counts().to_string()}"

    except Exception as e:
        sys.stdout = real_stdout
        return f"Analysis Failed: {str(e)}"


if __name__ == "__main__":
    mcp.run()