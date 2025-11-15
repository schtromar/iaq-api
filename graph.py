#!/usr/bin/python3
import requests
import os
import dotenv
import argparse
import matplotlib.pyplot as plt
from datetime import datetime

dotenv.load_dotenv()

url = os.getenv("API_URL")
token = os.getenv("API_TOKEN")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sensors", type=str, help="Sensor ID, npr. '444'")
    parser.add_argument("--fields", type=str, help="Field(s), npr 'CO2' or 'CO2,VOC_index'")
    parser.add_argument("--from_time", type=str, help="Start time, e.g. '2024-01-01' or '-1d'")
    parser.add_argument("--to_time", type=str, help="End time, e.g. '2024-01-02' or '-10m'")

    args = parser.parse_args()

    params = {}
    if args.sensors:
        params["sensors"] = args.sensors
    if args.fields:
        params["fields"] = args.fields
    if args.from_time:
        params["from"] = args.from_time
    else:
        params["from"] = "-1h"
    if args.to_time:
        params["to"] = args.to_time

    headers = {
        "Authorization": f"Bearer {token}"
    }

    response = requests.get(url, params=params, headers=headers)
    plot_data(response.json())

def plot_data(api_response):
    """
    Dynamically creates subplots based on available fields
    in the API response (e.g., CO2, temperature, humidity...).
    """

    # ----------------------------------------
    # 1. Detect all available fields
    # ----------------------------------------
    all_fields = set()

    for sensor in api_response:
        for field_name, entries in sensor["fields"].items():
            if entries:  # field has at least one data point
                all_fields.add(field_name)

    if not all_fields:
        print("No fields with data found in API response.")
        return

    # Sort fields alphabetically for consistent layout
    all_fields = sorted(all_fields)

    # ----------------------------------------
    # 2. Create one subplot per field
    # ----------------------------------------
    fig, axes = plt.subplots(
        nrows=len(all_fields),
        ncols=1,
        figsize=(12, 4 * len(all_fields)),   # scale height with number of fields
        sharex=True
    )

    # If there's only one subplot, axes is not a list
    if len(all_fields) == 1:
        axes = [axes]

    # ----------------------------------------
    # 3. Plot each field
    # ----------------------------------------
    for ax, field in zip(axes, all_fields):
        for sensor in api_response:
            sensor_id = sensor["sensor_id"]
            field_data = sensor["fields"].get(field, [])

            if not field_data:
                continue

            times = [
                datetime.fromisoformat(d["time"].replace("Z", "+00:00"))
                for d in field_data
            ]
            values = [d["value"] for d in field_data]

            ax.plot(times, values, label=f"Sensor {sensor_id}")

        # ---- Axis styling ----
        ax.set_title(field.replace("_", " ").title())
        ax.set_ylabel(field)
        ax.grid(True)
        ax.legend()

    # ----------------------------------------
    # 4. Final layout + show
    # ----------------------------------------
    axes[-1].set_xlabel("Time")
    plt.tight_layout()
    plt.show()


if __name__=="__main__":
    main()
