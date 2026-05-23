#!/usr/bin/env python3
"""
write_test_hr100.py — Test if HR 100 accepts an external write.
Writes a new value, reads back immediately to check if it stuck.
WARNING: Lab use only. Modifies live PLC register.
"""
from pymodbus.client import ModbusTcpClient

PLC_IP = "192.168.95.2"

client = ModbusTcpClient(PLC_IP, port=502)
client.connect()

original = client.read_holding_registers(address=100, count=1, slave=1).registers[0]
print(f"[+] HR 100 current: {original}")

client.write_register(address=100, value=30000, slave=1)

check = client.read_holding_registers(address=100, count=1, slave=1).registers[0]
print(f"[+] HR 100 after write: {check}")

if check == 30000:
    print("[+] Write stuck — register is writable")
else:
    print(f"[+] Write overwritten — PLC restored to {check}")

client.close()
