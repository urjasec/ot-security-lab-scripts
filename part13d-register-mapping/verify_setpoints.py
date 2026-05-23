#!/usr/bin/env python3
"""
verify_setpoints.py — Test if HR 1024-1028 (%MW0-4) are writable.
Writes a small safe delta, reads back, restores original value.
WARNING: Lab use only. Modifies live PLC setpoints.
"""
from pymodbus.client import ModbusTcpClient
import time

PLC_IP = "192.168.95.2"

TARGETS = [
    (1024, 29000),   # nominal 30000, nudge down
    (1025, 29000),   # nominal 30801, nudge down
    (1026, 54000),   # nominal 55295 (~2700 kPa), nudge to ~2637 kPa
    (1027, 30000),   # nominal 31675 (~2900 kPa), nudge down
    (1028, 26000),   # nominal 28835 (~44%), nudge to ~39.7%
]

client = ModbusTcpClient(PLC_IP, port=502)
client.connect()
print(f"[+] Connected to {PLC_IP}\n")

for addr, test_val in TARGETS:
    original = client.read_holding_registers(address=addr, count=1, slave=1).registers[0]
    print(f"--- HR {addr} ---")
    print(f"  Before:  {original}")

    client.write_register(address=addr, value=test_val, slave=1)
    time.sleep(1)

    check = client.read_holding_registers(address=addr, count=1, slave=1).registers[0]
    stuck = "STUCK" if check == test_val else "OVERWRITTEN"
    print(f"  After:   {check}  [{stuck}]")

    client.write_register(address=addr, value=original, slave=1)
    time.sleep(1)

    restored = client.read_holding_registers(address=addr, count=1, slave=1).registers[0]
    ok = "OK" if restored == original else "FAILED"
    print(f"  Restore: {restored}  [{ok}]\n")

client.close()
print("[+] Done. Check ScadaLTS for any process impact during the test.")
