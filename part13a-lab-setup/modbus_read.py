#!/usr/bin/env python3
"""
modbus_read.py — Read PLC registers and coils via Modbus TCP
Part 13a: OT Security Lab

This does what an HMI does every second — polls the PLC for current values.

Usage:
    python3 modbus_read.py

Change PLC_IP below to match your setup.
"""

from pymodbus.client import ModbusTcpClient

# --- Configuration (change these to match your lab) ---
PLC_IP = "192.168.186.102"
PLC_PORT = 502
UNIT_ID = 1

# Connect to PLC
client = ModbusTcpClient(PLC_IP, port=PLC_PORT)
client.connect()
print(f"Connected to {PLC_IP}:{PLC_PORT}")

# FC3: Read Holding Registers (address 0, count 10)
result = client.read_holding_registers(address=0, count=10, slave=UNIT_ID)
if not result.isError():
    print(f"\nHolding Registers 0-9: {result.registers}")
    for i, val in enumerate(result.registers):
        if val != 0:
            print(f"  Register {i} = {val}")
else:
    print(f"Error reading registers: {result}")

# FC1: Read Coils (address 0, count 8)
result = client.read_coils(address=0, count=8, slave=UNIT_ID)
if not result.isError():
    print(f"\nCoils 0-7: {result.bits[:8]}")
    for i in range(8):
        state = "ON" if result.bits[i] else "OFF"
        print(f"  Coil {i} = {state}")
else:
    print(f"Error reading coils: {result}")

client.close()
print("\nDone.")
