import json
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"

def load_board(board_id: str) -> dict:
    path = DATA_DIR / "boards" / f"{board_id}.json"
    if not path.exists():
        raise ValueError(f"Board '{board_id}' not found. Run 'pincheck --list' to see supported hardware.")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def load_peripheral(periph_id: str) -> dict:
    path = DATA_DIR / "peripherals" / f"{periph_id}.json"
    if not path.exists():
        raise ValueError(f"Peripheral '{periph_id}' not found. Run 'pincheck --list' to see supported modules.")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def list_hardware() -> dict:
    boards = [p.stem for p in (DATA_DIR / "boards").glob("*.json")]
    peripherals = [p.stem for p in (DATA_DIR / "peripherals").glob("*.json")]
    return {"boards": sorted(boards), "peripherals": sorted(peripherals)}

def validate_design(board_id: str, assignments: list, wifi_enabled: bool = False) -> dict:
    board = load_board(board_id)
    pins_db = {str(k): v for k, v in board["pins"].items()}
    errors = []
    warnings = []
    used_pins = {}

    for item in assignments:
        periph_id = item["peripheral"]
        pin_map = item["pins"]
        periph = load_peripheral(periph_id)

        board_v = board.get("logic_voltage", 3.3)
        min_v = periph.get("min_voltage", 3.0)
        max_v = periph.get("max_voltage", 5.5)
        if board_v < min_v or board_v > max_v:
            warnings.append(f"[VOLTAGE] {periph['name']} expects {min_v}V-{max_v}V, but {board['name']} uses {board_v}V logic.")

        for sig_name, gpio in pin_map.items():
            gpio_str = str(gpio)
            if sig_name not in periph["signals"]:
                errors.append(f"[SIGNAL] Unknown signal '{sig_name}' for peripheral '{periph_id}'.")
                continue

            sig_spec = periph["signals"][sig_name]
            if gpio_str not in pins_db:
                errors.append(f"[INVALID PIN] GPIO {gpio_str} does not exist on {board['name']}.")
                continue

            pin_info = pins_db[gpio_str]
            is_shared_bus = sig_spec.get("bus") in ["I2C", "SPI"]
            if gpio_str in used_pins:
                prev = used_pins[gpio_str]
                if not (is_shared_bus and prev["bus"] == sig_spec.get("bus") and prev["signal"] == sig_name):
                    errors.append(f"[COLLISION] GPIO {gpio_str} is shared between '{prev['peripheral']}' and '{periph_id}'.")
            used_pins[gpio_str] = {"peripheral": periph_id, "signal": sig_name, "bus": sig_spec.get("bus")}

            if pin_info.get("reserved", False):
                errors.append(f"[RESERVED] GPIO {gpio_str} is reserved: {pin_info.get('note', '')}")

            if sig_spec.get("direction") in ["output", "bidirectional"] and "output" not in pin_info.get("capabilities", []):
                errors.append(f"[DIRECTION] GPIO {gpio_str} is INPUT-ONLY and cannot drive '{periph_id}:{sig_name}'.")

            req_cap = sig_spec.get("requires")
            if req_cap and req_cap not in pin_info.get("capabilities", []):
                errors.append(f"[CAPABILITY] '{periph_id}:{sig_name}' requires '{req_cap}' on GPIO {gpio_str}.")

            if wifi_enabled and pin_info.get("adc_channel") == "ADC2" and req_cap == "ADC":
                errors.append(f"[WIFI CONFLICT] GPIO {gpio_str} uses ADC2, which is disabled when Wi-Fi is active.")

            if pin_info.get("strapping", False):
                warnings.append(f"[STRAPPING] GPIO {gpio_str} is a boot strapping pin.")

    return {"board": board["name"], "valid": len(errors) == 0, "errors": errors, "warnings": warnings}
