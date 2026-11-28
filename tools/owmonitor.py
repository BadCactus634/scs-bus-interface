"""Read only OpenWebNet monitor: writes the events that go by on a MyHOME gateway to a log file.

It never sends a command to the installation. It opens a MONITOR session (*99*1##), which only
listens, and it tries to log in once: if the gateway refuses, it stops.

usage:  python owmonitor.py <gateway IP> [--port 20000] [--out ow-monitor.log] [--seconds 0]

The OPEN password (the one MyHOME_Suite uses) is typed at the prompt and never stored. If the
gateway accepts the IP of this computer without a password, leave it empty.
Gateways that ask for the newer SHA login are not supported: the script says so and stops.
Run it only on an installation you own or have permission to look at.
"""
import argparse
import getpass
import socket
import sys
import time
from pathlib import Path


def own_hash(password: str, nonce: str) -> int:
    """Answer to the gateway's challenge (the OPEN algorithm published by BTicino)."""
    start = True
    num1 = num2 = 0
    pwd = int(password)
    for c in nonce:
        if c != "0" and start:
            num2 = pwd
            start = False
        if c == "1":
            num1 = (num2 & 0xFFFFFF80) >> 7
            num2 = num2 << 25
        elif c == "2":
            num1 = (num2 & 0xFFFFFFF0) >> 4
            num2 = num2 << 28
        elif c == "3":
            num1 = (num2 & 0xFFFFFFF8) >> 3
            num2 = num2 << 29
        elif c == "4":
            num1 = num2 << 1
            num2 = num2 >> 31
        elif c == "5":
            num1 = num2 << 5
            num2 = num2 >> 27
        elif c == "6":
            num1 = num2 << 12
            num2 = num2 >> 20
        elif c == "7":
            num1 = (num2 & 0x0000FF00) | ((num2 & 0x000000FF) << 24) | ((num2 & 0x00FF0000) >> 16)
            num2 = (num2 & 0xFF000000) >> 8
        elif c == "8":
            num1 = ((num2 & 0x0000FFFF) << 16) | (num2 >> 24)
            num2 = (num2 & 0x00FF0000) >> 8
        elif c == "9":
            num1 = ~num2
        else:
            num1 = num2
        num1 &= 0xFFFFFFFF
        num2 &= 0xFFFFFFFF
        if c not in "09":
            num1 |= num2
        num2 = num1
    return num1


def self_test():
    # example from the OpenWebNet documentation: password 12345, challenge 603356072 -> 25280520
    assert own_hash("12345", "603356072") == 25280520, "login algorithm not verified"


def read(sock, wait):
    """What arrives within `wait` seconds; None when the gateway has closed the connection."""
    sock.settimeout(wait)
    try:
        data = sock.recv(4096)
    except socket.timeout:
        return ""
    except OSError as e:
        print("connection closed by the gateway:", e)
        return None
    return data.decode(errors="replace") if data else None


def main():
    self_test()
    ap = argparse.ArgumentParser()
    ap.add_argument("host")
    ap.add_argument("--port", type=int, default=20000)
    ap.add_argument("--out", default="ow-monitor.log")
    ap.add_argument("--seconds", type=int, default=0, help="0 = until Ctrl+C")
    args = ap.parse_args()
    password = getpass.getpass("OPEN password (empty if the gateway does not ask): ").strip()

    sock = socket.create_connection((args.host, args.port), timeout=5)
    hello = read(sock, 3)
    print("gateway:", hello)
    if not hello or "*#*1##" not in hello:
        sys.exit("Unexpected answer: stopping, this is not an OpenWebNet gateway as expected.")

    sock.sendall(b"*99*1##")                      # monitor session, listen only
    reply = read(sock, 3)
    print("answer:", reply)
    if reply is None:
        sys.exit("The gateway closed the connection.")
    if reply.startswith("*#") and not reply.startswith("*#*"):
        nonce = reply[2:].split("##")[0]
        if not nonce.isdigit():
            sys.exit(f"Challenge in an unexpected format ({reply!r}): stopping.")
        if not password.isdigit():
            sys.exit("The gateway asks for a password and the one given is not numeric: stopping.")
        sock.sendall(f"*#{own_hash(password, nonce)}##".encode())
        reply = read(sock, 3)
        print("login:", reply)
    elif reply.startswith("*98*"):
        sys.exit("This gateway uses the newer SHA login, not supported here: stopping.")
    if reply is None or "*#*1##" not in reply:
        sys.exit("Login not confirmed by the gateway: no further attempt.")

    out = Path(args.out)
    print(f"Listening. Writing to {out.resolve()}. Ctrl+C to stop.")
    start = time.time()
    with out.open("a", encoding="utf-8") as f:
        try:
            while args.seconds == 0 or time.time() - start < args.seconds:
                chunk = read(sock, 5)
                if chunk is None:
                    break
                for frame in chunk.replace("##", "##\n").splitlines():
                    if frame.strip():
                        line = f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {frame.strip()}"
                        print(line)
                        f.write(line + "\n")
                        f.flush()
        except KeyboardInterrupt:
            print("\nStopped.")
    sock.close()


if __name__ == "__main__":
    main()
