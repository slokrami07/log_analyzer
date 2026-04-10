from typing import TypedDict, Any

class ForensicGraphState(TypedDict):
    file_path: str
    file_hash: str
    log_type: str
    logs_df: Any         # The raw dataframe
    df_balanced: Any     # The balanced dataframe for ML
    ip_summary: Any      # Stats for reporting
    hourly_summary: Any  # Stats for reporting
    current_step: int
    message: str