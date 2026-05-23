#!/usr/bin/env python3
"""
modbus_write.py — Write to PLC coils and registers via Modbus TCP
Part 13a: OT Security Lab

This does what an operator does — click a button (coil) or change a setpoint (register).

Usage:
    python3 modbus_write.py coil 0 1         # FC5: Turn coil 0 ON
    python3 modbus_write.py coil 0 0         # FC5: Turn coil 0 OFF
    python3 modbus_write.py register 0 500   # FC6: Set register 0 to 500

Change PLC_IP below to match your setup.
"""

import sys
from pymodbus.client import ModbusTcpClient

# --- Configuration (change these to match your lab) ---
PLC_IP = "192.168.186.102"
PLC_PORT = 502
UNIT_ID = 1

# Check arguments
if len(sys.argv) != 4:
    print("Usage:")
    print("  python3 modbus_write.py coil <address> <0|1>")
    print("  python3 modbus_write.py register <address> <value>")
    print()
    print("Examples:")
    print("  python3 modbus_write.py coil 0 1        # Start motor")
    print("  python3 modbus_write.py coil 0 0        # Stop motor")
    print("  python3 modbus_write.py register 0 500  # Set setpoint to 500")
    sys.exit(1)

write_type = sys.argv[1]       # "coil" or "register"
address = int(sys.argv[2])     # Modbus address
value = int(sys.argv[3])       # Value to write

# Connect to PLC
client = ModbusTcpClient(PLC_IP, port=PLC_PORT)
client.connect()
print(f"Connected to {PLC_IP}:{PLC_PORT}")

if write_type == "coil":
    # FC5: Write Single Coil
    result = client.write_coil(address=address, value=bool(value), slave=UNIT_ID)
    state = "ON" if value else "OFF"
    if not result.isError():
        print(f"Coil {address} = {state} (FC5)")
    else:
        print(f"Error: {result}")

elif write_type == "register":
    # FC6: Write Single Register
    result = client.write_register(address=address, value=value, slave=UNIT_ID)
    if not result.isError():
        print(f"Register {address} = {value} (FC6)")
    else:
        print(f"Error: {result}")

else:
    print(f"Unknown type '{write_type}'. Use 'coil' or 'register'.")

client.close()
