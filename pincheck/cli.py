import argparse
import sys
from .validator import validate_design, list_hardware

def parse_assignment(assign_str: str) -> dict:
    try:
        periph, pairs = assign_str.split(":", 1)
        pin_map = {}
        for pair in pairs.split(","):
            sig, pin = pair.split("=", 1)
            pin_map[sig.strip().upper()] = pin.strip()
        return {"peripheral": periph.strip(), "pins": pin_map}
    except ValueError:
        raise argparse.ArgumentTypeError(f"Invalid format '{assign_str}'. Expected peripheral:SIG=PIN")

def main():
    parser = argparse.ArgumentParser(description="Validate microcontroller pin assignments.")
    parser.add_argument("--list", action="store_true", help="List supported hardware")
    parser.add_argument("-b", "--board", type=str, help="Board ID")
    parser.add_argument("-a", "--assign", action="append", type=parse_assignment, help="Assign peripheral pins")
    parser.add_argument("--wifi", action="store_true", help="Enable Wi-Fi conflict checks")
    args = parser.parse_args()

    if args.list:
        hw = list_hardware()
        print("Boards:", hw["boards"])
        print("Peripherals:", hw["peripherals"])
        sys.exit(0)

    if not args.board or not args.assign:
        parser.print_help()
        sys.exit(1)

    try:
        res = validate_design(args.board, args.assign, wifi_enabled=args.wifi)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)

    print(f"=== PinCheck Report for {res['board']} ===")
    if res["warnings"]:
        print("Warnings:", res["warnings"])
    if res["errors"]:
        print("Errors:", res["errors"])
        sys.exit(1)
    else:
        print("Result: PASSED - No conflicts found.")
        sys.exit(0)

if __name__ == "__main__":
    main()
