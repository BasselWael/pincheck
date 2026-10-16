import json
from pincheck.validator import validate_design, DATA_DIR

def test_all_boards_schema():
    for bf in (DATA_DIR / "boards").glob("*.json"):
        data = json.loads(bf.read_text(encoding="utf-8"))
        assert data.get("id") == bf.stem
        assert "pins" in data

def test_all_peripherals_schema():
    for pf in (DATA_DIR / "peripherals").glob("*.json"):
        data = json.loads(pf.read_text(encoding="utf-8"))
        assert data.get("id") == pf.stem
        assert "signals" in data

def test_esp32_conflict():
    res = validate_design("esp32_devkit_v1", [{"peripheral": "hc_sr04", "pins": {"TRIG": "34", "ECHO": "35"}}])
    assert not res["valid"]
