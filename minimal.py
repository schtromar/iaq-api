#!/usr/bin/python3
import requests
import os
import dotenv

dotenv.load_dotenv()

url = os.getenv("API_URL")
token = os.getenv("API_TOKEN")

params = {
    "sensors": "444",
    "fields": "CO2",
    "from": "-1h"
}

headers = {
    "Authorization": f"Bearer {token}"
}

response = requests.get(url, params=params, headers=headers)

print("Status:", response.status_code)
print("Response JSON:")
print(response.json())
