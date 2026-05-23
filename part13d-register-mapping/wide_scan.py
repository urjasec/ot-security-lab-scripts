#!/usr/bin/env python3
"""
wide_scan.py - Scan ALL Modbus address ranges to find where data lives.
Scans 0-1000 for all function codes.
"""
import socket
import struct

PLC_IP = "192.168.95.2"
PORT = 502


def recv_modbus_response(sock, expected_txn):
    """Read one complete Modbus TCP response, validated by transaction ID."""
    header = b''
    while len(header) < 6:
        chunk = sock.recv(6 - len(header))
        if not chunk:
            raise ConnectionError("Socket closed")
        header += chunk
    txn_id, proto, length = struct.unpack('>HHH', header)
    body = b''
    while len(body) < length:
        chunk = sock.recv(length - len(body))
        if not chunk:
            raise ConnectionError("Socket closed")
        body += chunk
    if txn_id != expected_txn:
        return recv_modbus_response(sock, expected_txn)
    return header + body


def scan_registers(sock, fc, label, max_addr=1000, block=50):
    """Scan a range of register addresses, print any non-zero."""
    print(f"\n=== Scanning {label} (FC{fc}) addresses 0-{max_addr} ===")
    found = 0
    for start in range(0, max_addr, block):
        txn = start // block
        pkt = struct.pack('>HHHBBHH', txn, 0, 6, 1, fc, start, block)
        try:
            sock.send(pkt)
            resp = recv_modbus_response(sock, txn)
        except (socket.timeout, ConnectionError):
            print(f"  Timeout at addr {start} — end of mapped space")
            break

        # Check for Modbus error response (function code has bit 7 set)
        if len(resp) >= 9 and (resp[7] & 0x80):
            # Error response — likely illegal address, stop scanning this FC
            break

        if fc in (3, 4) and len(resp) > 9:
            data = resp[9:]
            for i in range(0, len(data) - 1, 2):
                val = struct.unpack('>H', data[i:i+2])[0]
                if val != 0:
                    addr = start + (i // 2)
                    print(f"  {label} addr {addr:>5} = {val}")
                    found += 1
        elif fc in (1, 2) and len(resp) > 9:
            data = resp[9:]
            for byte_idx, byte_val in enumerate(data):
                if byte_val != 0:
                    for bit in range(8):
                        if (byte_val >> bit) & 1:
                            addr = start + byte_idx * 8 + bit
                            print(f"  {label} addr {addr:>5} = 1")
                            found += 1

    print(f"  Total non-zero: {found}")


def main():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(3)

    print(f"[*] Connecting to {PLC_IP}:{PORT}...")
    s.connect((PLC_IP, PORT))
    print(f"[+] Connected. Scanning all address ranges...\n")

    scan_registers(s, 1, "COILS", max_addr=2000, block=100)
    scan_registers(s, 2, "DISC_INPUTS", max_addr=2000, block=100)
    scan_registers(s, 3, "HOLDING_REGS", max_addr=2000, block=50)
    scan_registers(s, 4, "INPUT_REGS", max_addr=2000, block=50)

    s.close()
    print("\n[+] Scan complete.")


if __name__ == "__main__":
    main()
