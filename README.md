# OT Security Lab Scripts

Companion scripts for the **OT/ICS Security** blog series on [Medium (@urjasec)](https://medium.com/@urjasec) — hands-on lab work with OpenPLC Runtime v4, GRFICSv3, and pymodbus.

## Lab Architecture

```
┌──────────────────────┐       ┌──────────────────────┐
│  Ubuntu Server VM    │       │  Kali Linux VM       │
│  OpenPLC Runtime v4  │◄─Modbus TCP:502─►│  These scripts  │
│  GRFICSv3 Process    │       │                      │
└──────────────────────┘       └──────────────────────┘
```

Edit `PLC_IP` at the top of each script to match your lab's PLC IP address.

## Setup

```bash
pip install -r requirements.txt
```

---

## part13a-lab-setup/

### Part 13a: Building Your OT Security Lab

Basic Modbus TCP scripts — read/write/poll registers and coils. Same operations a commercial HMI performs under the hood.

| Script | What It Does |
| --- | --- |
| `modbus_read.py` | Read coils and holding registers (one-shot) |
| `modbus_write.py` | Write to a coil or register (CLI arguments) |
| `modbus_poll.py` | Continuous polling loop |
| `motor_start_stop.st` | PLC program (Structured Text) for OpenPLC |

---

## part13c-recon-wireshark/

### Part 13c: OT Reconnaissance with Wireshark and GrassMarlin

Companion packet capture for the passive-reconnaissance walkthrough — open it in Wireshark and GrassMarlin to map the GRFICSv3 network without sending a single packet.

| File | What It Is |
| --- | --- |
| `baseline_all.pcap` | Baseline capture of the GRFICSv3 lab networks — ICS segment (192.168.95.0/24) and DMZ (192.168.90.0/24): Modbus/TCP polling, ARP, and HMI web traffic. Sample data for the walkthrough; capture your own for a live exercise. |

---

## part13d-register-mapping/

### Part 13d: Mapping the Attack Surface — Modbus Register Discovery

Blind register enumeration scripts. No prior knowledge of PLC variable names — discover and classify registers through scanning and behavioural observation.

| Script | What It Does |
| --- | --- |
| `wide_scan.py` | Sweep all HR and IR ranges, classify static vs dynamic |
| `focused_poll.py` | Live poll on a targeted set of interesting registers |
| `write_test_hr100.py` | Test writability of HR 100 (dead end — overwritten each scan) |
| `verify_setpoints.py` | Confirm which HR 1024–1028 registers accept and hold writes |
| `setpoint_hold_test.py` | Hold HR 1026 at an attack value for 30s, monitor process response |

---

## part13e-attack-scenarios/

### Part 13e: Can Pure Modbus Break a Reactor?

Process-attack scripts run directly against the PLC over Modbus/TCP. **Lab use only** — they drive a simulated reactor toward unsafe states; each carries its own WARNING and a restore path. Never run against real equipment.

| Script | What It Does |
| --- | --- |
| `oldsmar_setpoint.py` | Setpoint-manipulation class (Oldsmar, 2021) — write a dangerous setpoint, let the controller drive the process there, then restore |
| `stuxnet_drift.py` | Incremental parameter drift (Stuxnet) — `--subtle` trend-evading ramp vs `--aggressive` step |
| `frostygoop_recreation.py` | Brute-force shutdown (FrostyGoop, 2024) — one Modbus coil write trips the PLC safe-state |
| `max_all_setpoints.py` | Slams HR 1024–1028 to max. A single write is bounded by time, not impossibility; sustained (`--no-restore`, held for hours) it ruptures the sim — destructive |

---

## License

MIT
