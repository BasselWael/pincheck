# PinCheck (pincheck-mcu)

Static hardware pinout conflict and electrical constraint validator for microcontrollers.

## Quick Start

```bash
git clone https://github.com/BasselWael/pincheck.git
cd pincheck
pip install -e .
```

### Validate a Setup
```bash
python3 -m pincheck.cli --board esp32_devkit_v1 -a hc_sr04:TRIG=34,ECHO=35
```

## Contributing New Boards and Sensors
Adding a new microcontroller board or peripheral sensor takes less than 2 minutes by adding a JSON definition in pincheck/data/boards/ or pincheck/data/peripherals/. See CONTRIBUTING.md.
