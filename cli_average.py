#!/usr/bin/python3
import requests
import os
import dotenv
import argparse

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

    count = 0
    sum = 0

    print("Status:", response.status_code)
    print("Response:")
    try:
        for meritev in  response.json()[0]["fields"]["CO2"]:
            sum+=meritev["value"]
            count+=1
    except Exception as e:
        print(response.text)

    print(f"Stevilo meritev: {count}")
    print(f"Vsota meritev: {sum}")
    avg = sum/count
    print(f"Povprecje meritev: {avg}")


if __name__=="__main__":
    main()
