import re
import json
import math
from datetime import datetime

# Regex for Apache/Nginx (Standard Formats)
APACHE_PATTERN = re.compile(r'^(\S+) \S+ \S+ \[(.*?)\] "(.*?)" (\d{3}) (\S+)(?: "(.*?)" "(.*?)")?')


def parse_apache_line(line):
    match = APACHE_PATTERN.match(line)
    if match:
        groups = match.groups()
        try:
            # Handle standard Apache date formats
            dt_str = groups[1].split()[0]
            dt_obj = datetime.strptime(dt_str, "%d/%b/%Y:%H:%M:%S")
        except:
            dt_obj = datetime.now()

        return {
            "ip": groups[0],
            "datetime": dt_obj,
            "request": groups[2],
            "status_code": groups[3],
            "user_agent": groups[6] if groups[6] else "Unknown"
        }
    return None


def parse_json_line(line):
    try:
        data = json.loads(line)

        # CASE 1: Your Specific List Format [null, null, date, ip, port, ua...]
        if isinstance(data, list):
            if len(data) < 6: return None
            # Map indices to columns
            return {
                "datetime": data[2],  # Index 2 is Time
                "ip": data[3],  # Index 3 is IP
                "user_agent": data[5],  # Index 5 is UA
                "request": "Unknown Request",  # List format often misses the explicit request string
                "status_code": 200  # Defaulting to 200 OK
            }

        # CASE 2: Standard JSON Dict
        elif isinstance(data, dict):
            if 'timestamp' in data and 'datetime' not in data:
                data['datetime'] = data['timestamp']
            return data

    except (json.JSONDecodeError, IndexError, TypeError):
        return None
    return None


def calculate_entropy(text):
    if not text: return 0
    text = str(text)
    if len(text) == 0: return 0
    prob = [float(text.count(c)) / len(text) for c in set(text)]
    return -sum([p * math.log(p) / math.log(2.0) for p in prob])