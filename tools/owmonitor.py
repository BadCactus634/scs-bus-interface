"""Read only OpenWebNet monitor and explorer: decodes and logs the events on a MyHOME gateway.

It never sends a command to the installation. It opens a MONITOR session (*99*1##), which only
listens, and it tries to log in once: if the gateway refuses, it stops.

OpenWebNet is not telnet. It looks similar because it is a plain text, line oriented protocol
over a raw TCP socket (usually port 20000), but telnet is a specific terminal protocol with its
own option negotiation; OpenWebNet has none of that, so a plain socket is enough. This script
uses Python's built in `socket` module, nothing more.

usage:
    python owmonitor.py <gateway IP> [--port 20000] [--out ow-monitor.log]
                        [--seconds 0] [--learn names.json]

The OPEN password (the one MyHOME_Suite uses) is typed at the prompt and never stored. If the
gateway accepts the IP of this computer without a password, leave it empty.
Gateways that ask for the newer SHA login are not supported: the script says so and stops.

--learn keeps a local file (never published, it is your own home's map) of WHO/WHERE pairs you
have named, and prints your own label next to every matching frame from then on. Build it with
--ask: the first time a new WHERE on a given WHO appears, it asks you what it is.

On exit (Ctrl+C, or when --seconds runs out) it prints a summary: every WHO/WHERE seen, how many
times, and whether it repeats at a steady interval (a gateway's own keep alive, a sensor polled on
a timer) or not (something that was actually operated). That is the quickest way to tell "the
installation talking to itself" apart from "someone pressed something".

Run it only on an installation you own or have permission to look at.
"""
import argparse
import getpass
import json
import socket
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

# ---- OpenWebNet frame decoding (WHO/WHERE/WHAT), public parts of the protocol ------------------
# A normal frame is *WHO*WHAT*WHERE## ; a dimension request/reply is *#WHO*WHERE*DIMENSION*val...##
# WHO says the domain (lighting, heating, ...), WHERE the object, WHAT the state or command.
WHO = {
    "0": "scenario", "1": "lighting", "2": "automation (shutters)", "4": "heating",
    "5": "alarm", "6": "video door entry (video)", "7": "video door entry (audio/calls)",
    "9": "auxiliary", "13": "gateway management", "14": "light/shutter actuators",
    "15": "CEN basic", "16": "sound diffusion (multichannel)", "17": "sound diffusion",
    "18": "energy management", "22": "thermoregulation diagnostics", "24": "lighting management",
    "25": "CEN plus / scenario scheduler", "1000": "automation diagnostics",
}
LIGHT_WHAT = {"0": "off", "1": "on", "2": "20%", "3": "30%", "4": "40%", "5": "50%",
              "6": "60%", "7": "70%", "8": "80%", "9": "90%", "10": "100%",
              "11": "on, 1 min", "12": "on, 2 min", "13": "on, 3 min", "18": "blinking"}
SHUTTER_WHAT = {"0": "stop", "1": "up", "2": "down"}
WHAT_BY_WHO = {"1": LIGHT_WHAT, "2": SHUTTER_WHAT}


def decode(frame: str) -> str:
    """A short, human readable description of a frame, or '' if it is not a plain WHO*WHAT*WHERE one."""
    body = frame.strip("*#")
    if not body.endswith("##") and "##" not in frame:
        return ""
    parts = frame.strip("*").rstrip("#").split("*")
    if frame.startswith("*#") or len(parts) < 3 or not all(p.lstrip("-").isdigit() or p == "" for p in parts):
        return ""
    who, what, where = parts[0], parts[1], "*".join(parts[2:])
    domain = WHO.get(who, f"WHO {who}")
    meaning = WHAT_BY_WHO.get(who, {}).get(what, f"WHAT {what}")
    return f"{domain}: {meaning} at {where or '(general)'}"


# ---- OPEN authentication (the algorithm published in the OpenWebNet documentation) -------------
def own_hash(password: str, nonce: str) -> int:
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


def load_names(path):
    return json.loads(Path(path).read_text(encoding="utf-8")) if path and Path(path).exists() else {}


def save_names(path, names):
    if path:
        Path(path).write_text(json.dumps(names, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def print_summary(seen, names):
    """seen: key -> list of timestamps. Tells a periodic key (steady gaps) from an operated one."""
    if not seen:
        print("\nNothing was logged.")
        return
    print(f"\n{'key':<22} {'label':<16} {'count':>6}  pattern")
    for key, times in sorted(seen.items(), key=lambda kv: -len(kv[1])):
        label = names.get(key, "")
        if len(times) < 3:
            pattern = "seen once" if len(times) == 1 else "too few to tell"
        else:
            gaps = [b - a for a, b in zip(times, times[1:])]
            med = statistics.median(gaps)
            spread = statistics.pstdev(gaps) if len(gaps) > 1 else 0
            pattern = (f"periodic, about every {med:.0f} s" if med > 1 and spread < med * 0.25
                       else "irregular (likely operated by hand)")
        print(f"{key:<22} {label:<16} {len(times):>6}  {pattern}")


def main():
    self_test()
    ap = argparse.ArgumentParser()
    ap.add_argument("host")
    ap.add_argument("--port", type=int, default=20000)
    ap.add_argument("--out", default="ow-monitor.log")
    ap.add_argument("--seconds", type=int, default=0, help="0 = until Ctrl+C")
    ap.add_argument("--learn", help="JSON file mapping 'WHO WHERE' to a name you choose; kept locally, never upload it")
    ap.add_argument("--ask", action="store_true", help="ask for a name the first time a new WHO/WHERE is seen")
    args = ap.parse_args()
    names = load_names(args.learn)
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
    seen = defaultdict(list)
    with out.open("a", encoding="utf-8") as f:
        try:
            while args.seconds == 0 or time.time() - start < args.seconds:
                chunk = read(sock, 5)
                if chunk is None:
                    break
                for frame in chunk.replace("##", "##\n").splitlines():
                    frame = frame.strip()
                    if not frame:
                        continue
                    now = time.time()
                    meaning = decode(frame)
                    if meaning:
                        parts = frame.strip("*").rstrip("#").split("*")
                        key = f"{parts[0]} {'*'.join(parts[2:])}"
                        seen[key].append(now)
                        if key in names:
                            meaning += f"  [{names[key]}]"
                        elif args.ask and args.learn:
                            label = input(f"New device, {meaning}. Name it (blank to skip): ").strip()
                            if label:
                                names[key] = label
                                save_names(args.learn, names)
                                meaning += f"  [{label}]"
                    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {frame}" + (f"   -- {meaning}" if meaning else "")
                    print(line)
                    f.write(line + "\n")
                    f.flush()
        except KeyboardInterrupt:
            print("\nStopped.")
    sock.close()
    print_summary(seen, names)


if __name__ == "__main__":
    main()
