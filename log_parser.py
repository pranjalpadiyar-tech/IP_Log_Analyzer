import re
import pandas as pd
from user_agents import parse

# Standard Apache/Nginx combined log format regex
# Example: 127.0.0.1 - frank [10/Oct/2000:13:55:36 -0700] "GET /apache_pb.gif HTTP/1.0" 200 2326 "http://www.example.com/start.html" "Mozilla/4.08 [en] (Win98; I ;Nav)"
LOG_PATTERN = re.compile(
    r'(?P<ip>\S+) \S+ \S+ \[(?P<timestamp>.*?)\] "(?P<method>\S+) (?P<endpoint>\S+) (?P<protocol>\S+)" (?P<status>\d{3}) (?P<size>\S+) "(?P<referrer>.*?)" "(?P<user_agent>.*?)"'
)

def parse_log_file(file_content):
    """
    Parses string content of a log file and returns a Pandas DataFrame.
    """
    parsed_data = []
    
    # Split content by lines
    lines = file_content.decode('utf-8').splitlines() if isinstance(file_content, bytes) else file_content.splitlines()
    
    for line in lines:
        if not line.strip():
            continue
            
        match = LOG_PATTERN.match(line)
        if match:
            data = match.groupdict()
            
            # Convert status and size to numeric
            data['status'] = int(data['status'])
            data['size'] = int(data['size']) if data['size'] != '-' else 0
            
            # Parse user agent for better insights (Browser, OS, Device)
            ua = parse(data['user_agent'])
            data['browser'] = ua.browser.family
            data['os'] = ua.os.family
            data['device'] = ua.device.family
            
            parsed_data.append(data)
            
    # Convert to DataFrame
    df = pd.DataFrame(parsed_data)
    
    # Process timestamps if dataframe is not empty
    if not df.empty:
        # Simple extraction for now, proper datetime parsing can be added if needed
        df['datetime'] = pd.to_datetime(df['timestamp'].str.extract(r'(.*?)\s')[0], format='%d/%b/%Y:%H:%M:%S', errors='coerce')
        
    return df
