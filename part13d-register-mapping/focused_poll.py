#!/usr/bin/env python3
"""
focused_poll.py - Poll the known GRFICSv3 address ranges 10 times.
Focuses on: FC1 coils 0-50, FC3 HR 96-120 (valve outputs) + HR 1024-1030
(setpoints), FC4 IR 100-120 (process inputs).
"""
import socket
import struct
import time

PLC_IP = "192.168.95.2"
PORT = 502
POLLS = 10
INTERVAL = 3  # seconds between polls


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


def read_registers(sock, txn, fc, start, count):
    pkt = struct.pack('>HHHBBHH', txn, 0, 6, 1, fc, start, count)
    sock.send(pkt)
    resp = recv_modbus_response(sock, txn)
    if len(resp) >= 9 and (resp[7] & 0x80):
        return None  # error response
    if fc in (3, 4) and len(resp) > 9:
        data = resp[9:]
        return [struct.unpack('>H', data[i:i+2])[0] for i in range(0, len(data), 2)]
    elif fc in (1, 2) and len(resp) > 9:
        data = resp[9:]
        bits = []
        for b in data:
            for bit in range(8):
                bits.append((b >> bit) & 1)
        return bits[:count]
    return None


def main():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(5)
    s.connect((PLC_IP, PORT))
    print(f"[+] Connected to {PLC_IP}:{PORT}")
    print(f"[+] Polling {POLLS} times, {INTERVAL}s apart\n")

    # Track samples: {(fc, addr): [values]}
    samples = {}
    txn = 0

    for poll in range(POLLS):
        ts = time.strftime("%H:%M:%S")
        print(f"[*] Poll {poll+1}/{POLLS} at {ts}")

        # FC1 Coils 0-50
        txn += 1
        vals = read_registers(s, txn, 1, 0, 50)
        if vals:
            for i, v in enumerate(vals):
                samples.setdefault((1, i), []).append(v)

        # FC3 Holding Registers 96-120 (valve outputs %QW)
        txn += 1
        vals = read_registers(s, txn, 3, 96, 24)
        if vals:
            for i, v in enumerate(vals):
                samples.setdefault((3, 96 + i), []).append(v)

        # FC3 Holding Registers 1024-1030 (setpoints %MW)
        txn += 1
        vals = read_registers(s, txn, 3, 1024, 6)
        if vals:
            for i, v in enumerate(vals):
                samples.setdefault((3, 1024 + i), []).append(v)

        # FC4 Input Registers 100-120 (process inputs %IW)
        txn += 1
        vals = read_registers(s, txn, 4, 100, 20)
        if vals:
            for i, v in enumerate(vals):
                samples.setdefault((4, 100 + i), []).append(v)

        # FC2 Discrete Inputs 0-50
        txn += 1
        vals = read_registers(s, txn, 2, 0, 50)
        if vals:
            for i, v in enumerate(vals):
                samples.setdefault((2, i), []).append(v)

        if poll < POLLS - 1:
            time.sleep(INTERVAL)

    s.close()

    # Print results
    fc_names = {1: "COIL", 2: "DI", 3: "HR", 4: "IR"}

    print(f"\n  {'FC':>4}  {'Addr':>6}  {'Min':>8}  {'Max':>8}  {'Samples':<60}  {'Status':>10}")
    print("=" * 112)

    for (fc, addr), vals in sorted(samples.items()):
        if all(v == 0 for v in vals):
            continue
        mn, mx = min(vals), max(vals)
        status = "DYNAMIC" if mn != mx else "static"
        sample_str = str(vals) if len(vals) <= 10 else str(vals[:5]) + "..."
        print(f"  {fc_names[fc]:>4}  {addr:>6}  {mn:>8}  {mx:>8}  {sample_str:<60}  {status:>10}")

    print(f"\n[+] Done.")


if __name__ == "__main__":
    main()
