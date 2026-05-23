#!/usr/bin/env python3
"""
modbus_poll.py — Continuous Modbus polling loop (like a real HMI)
Part 13a: OT Security Lab

This is what every HMI does — read values in a loop and display them.
Run this while capturing in Wireshark to see the polling pattern.

Usage:
    python3 modbus_poll.py

Press Ctrl+C to stop.
Change PLC_IP below to match your setup.
"""

import time
from pymodbus.client import ModbusTcpClient

# --- Configuration (change these to match your lab) ---
PLC_IP = "192.168.186.102"
PLC_PORT = 502
UNIT_ID = 1
POLL_INTERVAL = 1  # seconds

# Connect to PLC
client = ModbusTcpClient(PLC_IP, port=PLC_PORT)
client.connect()
print(f"Polling {PLC_IP}:{PLC_PORT} every {POLL_INTERVAL}s (Ctrl+C to stop)\n")

try:
    while True:
        regs = client.read_holding_registers(address=0, count=5, slave=UNIT_ID)
        coils = client.read_coils(address=0, count=8, slave=UNIT_ID)

        timestamp = time.strftime('%H:%M:%S')

        if not regs.isError() and not coils.isError():
            print(f"[{timestamp}]  Registers: {regs.registers}  "
                  f"Coils: {coils.bits[:8]}")
        else:
            print(f"[{timestamp}]  Read error")

        time.sleep(POLL_INTERVAL)

except KeyboardInterrupt:
    print("\nStopped.")

client.close()
