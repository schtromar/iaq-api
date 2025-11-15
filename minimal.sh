#!/bin/bash

source .env
curl -X GET "${API_URL}?sensors=444&fields=CO2&from=-1d"   -H "Authorization: Bearer ${API_TOKEN}"
