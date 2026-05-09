import pandas as pd
import os

def transform(input_path, output_path):
    print("Transforming data...")
    
    df = pd.read_csv(input_path)
    
    # Rename for clarity
    df.columns = ["line_id", "line_name", "status", "disruption_reason", "timestamp"]
    
    # Convert timestamp to datetime
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    
    # Add useful columns
    df["date"] = df["timestamp"].dt.date
    df["hour"] = df["timestamp"].dt.hour
    df["day_of_week"] = df["timestamp"].dt.day_name()
    df["is_disrupted"] = df["status"].apply(lambda x: 0 if x == "Good Service" else 1)
    
    # Clean up reason column
    df["disruption_reason"] = df["disruption_reason"].replace("None", "No disruption")
    
    print(df.to_string(index=False))
    
    df.to_csv(output_path, index=False)
    print(f"\nCleaned data saved to {output_path}")
    
    return df

if __name__ == "__main__":
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_path  = os.path.join(base, "data", "raw", "tube_status.csv")
    output_path = os.path.join(base, "data", "processed", "tube_status_clean.csv")
    
    transform(input_path, output_path)