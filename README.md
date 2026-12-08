# SkyMap

SkyMap is a Raspberry Pi-based night-sky monitoring prototype that combines light sensing, environmental measurements, geographic mapping and a mobile progressive web app (PWA).

## Features
- Button-triggered sky brightness measurements and LCD feedback
- DHT11 temperature and humidity measurements
- Flask upload and data endpoints
- Leaflet maps, OpenStreetMap tiles, heatmaps and a time slider
- Browser geolocation and multi-user upload support in the developed prototype
- Experimental Biological Light Impact Index (BLII)

## Hardware
Raspberry Pi, I2C ADC (0x4b), light sensor, DHT11 (BCM GPIO4), push button (BCM GPIO17, active low), and 16x2 PCF8574 I2C LCD (0x27). Enable I2C on the Pi. Verify wiring and calibration before use.

## Installation
Copy the working `sqm.py`, `server.py`, and `static/` directory from the original Pi into this repository. On the Pi:

```sh
python3 -m venv --system-site-packages sqmenv
source sqmenv/bin/activate
pip install -r requirements.txt
python server.py
```

In another terminal, activate the same environment and run `python sqm.py`. Do not start a second sensor process if a systemd service already runs it. Some Raspberry Pi OS versions require additional system GPIO/I2C libraries. Use the original working service configuration for automatic startup.

The local server is normally at `http://127.0.0.1:5000`. For phone geolocation and service workers, use a trusted HTTPS origin, such as Tailscale Serve. Open the HTTPS site in Safari and add it to the home screen.

## Scientific limitations
The prototype's ADC-to-SQM conversion requires calibration against a reference instrument. BLII is an experimental brightness-derived proxy, not a validated measure of biological harm. See [methodology](docs/BLII.md). GPS coordinates must come from real measurements, not defaults. Verify that GPS and sensor readings belong to the same observer and time before analysis.

## Privacy and deployment
Do not publish live location logs, private device addresses, credentials or certificates. Multi-user identifiers are not authentication. Review access controls before exposing the server publicly. Preserve OpenStreetMap attribution in the interface.
