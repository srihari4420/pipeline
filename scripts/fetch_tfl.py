import requests
import pandas as pd
from dotenv import load_dotenv
import os
import json
from datetime import datetime

load_dotenv()

API_KEY = os.getenv("TFL_API_KEY")

def fetch_line_status():
    url = f"https://api.tfl.gov.uk/Line/Mode/tube/Status?app_key={API_KEY}"
    
    print("Fetching TFL tube status...")
    response = requests.get(url)
    
    print(f"Status code: {response.status_code}")
    
    if response.status_code != 200:
        print(f"Error: {response.text[:300]}")
        return None
    
    data = response.json()
    
    records = []
    for line in data:
        records.append({
            "line_id":   line["id"],
            "line_name": line["name"],
            "status":    line["lineStatuses"][0]["statusSeverityDescription"],
            "reason":    line["lineStatuses"][0].get("reason", "None"),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
    
    df = pd.DataFrame(records)
    return df

if __name__ == "__main__":
    df = fetch_line_status()
    if df is not None:
        print("\n--- TFL Tube Status ---")
        print(df.to_string(index=False))
        
        # Save raw data
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        df.to_csv(os.path.join(base, "data", "raw", "tube_status.csv"), index=False)
        print("\nData saved to data/raw/tube_status.csv")

    
