# Contributing to PinCheck

We welcome pull requests for new microcontroller boards and peripheral modules!

## Add a Sensor in 2 Minutes
Create a <sensor_id>.json file inside pincheck/data/peripherals/:
```json
{
  "id": "dht22",
  "name": "DHT22 Temperature and Humidity Sensor",
  "min_voltage": 3.3,
  "max_voltage": 5.5,
  "signals": {
    "DATA": { "direction": "bidirectional" }
  }
}
```
Open a Pull Request and our CI suite will automatically verify your file!
