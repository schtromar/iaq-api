# API

Possible query fields:

**base path:** `https://data.fri-iaq.innorenew.eu/api.php`

Example query: https://data.fri-iaq.innorenew.eu/api.php?sensors=444,445&from=-1m

# Required headers
_tokens will be provided to your professors_
```
Authorization: Bearer {token}

example:
Authorization: Bearer 12acf...55
```

## Query parameters
### from
`from={...}`
Possible formats:
- `Y-m-d` for dates
- `-10m` for time from now in the past (-1m = one minute, -1h = one hour, -1d = one day, -10d = 10 days...)

### to
`to={...}`
Possible formats:
- `Y-m-d` for dates
- `-10m` for time from now in the past (-1m = one minute, -1h = one hour, -1d = one day, -10d = 10 days...)

### sensors
`sensors={...}`
Possible formats:
- single sensor: 123 (eg: `?sensors=123`)
- mutliple sensors: 123,456 (eg: `?sensors=123,456`)
- **omitting the parameter results in all sensors**

### fields
`fields={...}`
Possible formats:
- single field: CO2 (eg: `?fields=CO2`)
- mutliple sensors: CO2,VOC_equiv_CO2 (eg: `?fields=CO2,VOC_equiv_CO2`)
- **omitting the parameter results in all fields**

_possible field values_
```
CO2
VOC_equiv_CO2
VOC_index
absolute_humidity
ambient_light
dew_point
relative_humidity
temperature
```