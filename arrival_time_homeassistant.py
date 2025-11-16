#!/usr/bin/python3
import requests
import os
import dotenv
import argparse
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

dotenv.load_dotenv()

url = os.getenv("API_URL")
token = os.getenv("API_TOKEN")
ha_url = os.getenv("HA_URL")
ha_webhook = os.getenv("HA_WEBHOOK")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sensors", type=str, help="Sensor ID, npr. '444'")
    parser.add_argument("--from_time", type=str, help="Start time, e.g. '2024-01-01' or '-1d'")
    parser.add_argument("--to_time", type=str, help="End time, e.g. '2024-01-02' or '-10m'")

    args = parser.parse_args()

    params = {}
    if args.sensors:
        params["sensors"] = args.sensors
    params["fields"] = "CO2"
    if args.from_time:
        params["from"] = args.from_time
    else:
        params["from"] = "-7d"
    if args.to_time:
        params["to"] = args.to_time

    headers = {
        "Authorization": f"Bearer {token}"
    }

    response = requests.get(url, params=params, headers=headers)

    arrival = estimate_arrival_time(response.json())
    print("Average arrival time:", arrival)
    if(arrival < datetime.now().time()):
        print("Nekdo je verjetno že prisoten :)")
        ha_webhook_url = f"{ha_url}/{ha_webhook}"
        requests.post(ha_webhook_url)
    else:
        print("Prostor je verjetno še prazen :(")


def estimate_arrival_time(api_response):
    """
    api_response: list of sensor entries (your API JSON structure)
                  Only CO2 is used.

    Returns average arrival time as datetime.time
    """

    # Collect all CO2 samples from all sensors
    records = []
    for sensor in api_response:
        for entry in sensor["fields"].get("CO2", []):
            t = datetime.fromisoformat(entry["time"].replace("Z", "+00:00"))
            records.append((t, entry["value"]))

    if not records:
        print("No CO₂ data found.")
        return None

    # Convert to DataFrame
    df = pd.DataFrame(records, columns=["time", "CO2"])
    df = df.sort_values("time")

    # Add date column
    df["date"] = df["time"].dt.date

    arrival_times = []

    # Process each day separately
    for date, day_df in df.groupby("date"):

        # Smooth CO2 (rolling window 5 samples)
        day_df = day_df.copy()
        day_df["CO2_smooth"] = day_df["CO2"].rolling(window=5, min_periods=1).mean()

        # Only look after 05:00 (nighttime CO2 stable)
        day_df = day_df[day_df["time"].dt.hour >= 5]

        # Compute 20-minute rolling change
        day_df = day_df.set_index("time")
        delta = day_df["CO2_smooth"].diff(periods=4)

        # Detect first rise ≥ 30 ppm
        threshold = 30
        rising_points = delta[delta >= threshold]

        if len(rising_points) == 0:
            continue  # no arrival signal that day

        arrival_time = rising_points.index[0]
        arrival_times.append(arrival_time)

    if not arrival_times:
        print("No arrival events detected in the data.")
        return None

    # Compute average arrival time
    minutes = [
        t.hour * 60 + t.minute
        for t in arrival_times
    ]
    avg_minutes = int(np.mean(minutes))
    avg_time = (datetime.min + timedelta(minutes=avg_minutes)).time()

    return avg_time

if __name__=="__main__":
    main()
