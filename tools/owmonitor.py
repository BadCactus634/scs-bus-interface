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
a timer) or not (probably something that was actually operated). That is a quick way to tell "the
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

# ---- OpenWebNet frame decoding, from the public BTicino/Legrand "WHO" documents --------------------
# *WHO*WHAT*WHERE##                 command or event
# *#WHO*WHERE##                     status request
# *#WHO*WHERE*DIMENSION*val...##    value of a dimension (a request when there are no values)
# *#WHO*WHERE*#DIMENSION*val...##   writing of a dimension
WHO = {
    "0": "scenario", "1": "lighting", "2": "shutters", "4": "heating", "5": "alarm",
    "6": "video door entry (video)", "7": "video door entry (calls)", "9": "auxiliary",
    "13": "gateway", "14": "actuator lock", "15": "push button (CEN)", "16": "sound",
    "17": "scene", "18": "energy", "22": "sound diffusion", "24": "lighting management",
    "25": "push button or contact (CEN+)",
}

_LIGHT = {"0": "turn off", "1": "turn on", "11": "on for 1 min", "12": "on for 2 min",
          "13": "on for 3 min", "14": "on for 4 min", "15": "on for 5 min",
          "16": "on for 15 min", "17": "on for 30 s", "18": "on for 0.5 s",
          "30": "dim up one step", "31": "dim down one step"}
_LIGHT.update({str(n): f"dim to {n * 10}%" for n in range(2, 11)})
_LIGHT.update({str(20 + n): f"blink every {(n + 1) / 2:g} s" for n in range(10)})

WHAT = {
    "1": _LIGHT,
    "2": {"0": "stop", "1": "up", "2": "down", "10": "stop", "11": "up", "12": "down"},
    "5": {"0": "maintenance", "1": "activation", "2": "deactivation", "3": "delay end",
          "4": "battery fault", "5": "battery ok", "6": "no mains", "7": "mains present",
          "8": "armed", "9": "disarmed", "10": "battery flat", "11": "zone active",
          "12": "technical alarm", "13": "technical alarm reset", "14": "device not answering",
          "15": "intrusion alarm", "16": "tamper or 24 h alarm", "17": "panic alarm",
          "18": "zone not active", "26": "programming started", "27": "programming ended",
          "31": "silent alarm"},
    "14": {"0": "lock", "1": "unlock"},
}

DIMENSION = {
    "1": {"1": "dim level", "2": "timer (h m s)", "3": "which light is on", "4": "status",
          "8": "hours of use", "9": "maximum hours"},
    "2": {"10": "shutter status (state level priority info)", "11": "go to level"},
    "4": {"0": "measured temperature", "11": "fan speed", "12": "probe status",
          "13": "local offset", "14": "set point", "19": "valve status", "20": "actuator status"},
    "13": {"0": "clock time", "1": "date", "10": "IP address", "11": "netmask",
           "12": "MAC address", "15": "device type", "16": "firmware version", "19": "uptime",
           "22": "date and time", "23": "kernel version", "24": "distribution version"},
    "18": {"51": "total energy (Wh)", "53": "energy this month (Wh)",
           "54": "energy today (Wh)", "113": "active power (W)"},
}

ACTUATOR = {"0": "off", "1": "on", "2": "opened", "3": "closed", "4": "stop",
            "5": "off (fan coil)", "6": "fan speed 1", "7": "fan speed 2", "8": "fan speed 3"}
DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]


def domain(who):
    if who in WHO:
        return WHO[who]
    if who.isdigit() and int(who) >= 1000:
        return f"diagnostics (WHO {who})"
    return f"WHO {who}"


def point(who, where):
    """The WHERE field in words."""
    if not where:
        return ""
    where, _, bus = where.partition("#4#")
    local = f" on local bus {bus}" if bus else ""
    text = f"address {where}"
    if who in ("1", "2", "14"):
        if where == "0":
            text = "everything"
        elif where.startswith("#"):
            text = f"group {where[1:]}"
        elif where in ("00", "100") or (len(where) == 1 and where.isdigit()):
            text = f"whole area {10 if where == '100' else int(where)}"
        elif len(where) == 2 and where.isdigit():
            text = f"area {where[0]} point {where[1]} ({where})"
        elif len(where) == 4 and where.isdigit():
            text = f"area {int(where[:2])} point {int(where[2:])} ({where})"
    elif who == "4":
        zone, _, actuator = where.partition("#")
        if not zone:
            text = f"zone {actuator} via central unit"
        else:
            text = f"zone {zone}" + (f" actuator {actuator}" if actuator else "")
    return text + local


def what_text(who, what):
    base, *params = what.split("#")
    if base == "1000" and params:                       # command translation
        return what_text(who, "#".join(params)) + " (translated command)"
    if who in ("0", "17"):
        return f"scenario {what}"
    if who == "15":
        press = {"": "pressed", "1": "released after a short press",
                 "2": "released after a long press", "3": "held down"}
        kind = params[0] if params else ""
        return f"button {base} {press.get(kind, kind)}"
    if who == "25":
        if base in ("31", "32"):
            return "contact or sensor " + ("ON" if base == "31" else "OFF")
        press = {"21": "short press", "22": "long press started", "23": "held down",
                 "24": "released after a long press"}
        if base in press:
            return f"button {params[0] if params else '?'} {press[base]}"
    text = WHAT.get(who, {}).get(base, f"command {base} (unknown)")
    return text + (f" (parameters {' '.join(params)})" if params else "")


def values_text(who, dim, values):
    try:
        if who == "13" and dim == "0":
            return f"{values[0]}:{values[1]}:{values[2]}"
        if who == "13" and dim == "1":
            return f"{DAYS[int(values[0])]} {values[1]}/{values[2]}/{values[3]}"
        if who == "4" and dim in ("0", "14"):
            return " ".join([f"{int(values[0]) / 10:.1f} C"] + values[1:])
        if who == "4" and dim == "20":
            return ACTUATOR.get(values[0], values[0])
        if who == "1" and dim == "1":
            return " ".join([f"{int(values[0]) - 100}%"] + values[1:])
    except (ValueError, IndexError):
        pass
    return " ".join(values)


def parse(frame):
    """(kind, who, where, rest) or None. kind is command, status or dimension."""
    if not (frame.startswith("*") and frame.endswith("##")):
        return None
    body = frame[1:-2]
    if body.startswith("#"):
        fields = body[1:].split("*")
        if not fields[0].isdigit():
            return None
        where = fields[1] if len(fields) > 1 else ""
        return ("dimension" if len(fields) > 2 else "status"), fields[0], where, fields[2:]
    fields = body.split("*")
    if len(fields) < 3 or not fields[0].isdigit():
        return None
    return "command", fields[0], "*".join(fields[2:]).strip("*"), [fields[1]]


def title(who, where):
    at = point(who, where)
    return domain(who) + (f", {at}" if at else "")


def decode(frame: str) -> str:
    """A short, human readable description of any frame."""
    if frame == "*#*1##":
        return "acknowledged (ACK)"
    if frame == "*#*0##":
        return "refused (NACK)"
    parsed = parse(frame)
    if not parsed:
        return "not recognised"
    kind, who, where, rest = parsed
    head = title(who, where)
    if kind == "command":
        return f"{head}: {what_text(who, rest[0])}"
    if kind == "status":
        return f"{head}: status request"
    dim, values = rest[0], rest[1:]
    verb = "sets " if dim.startswith("#") else ""
    dim = dim.lstrip("#")
    name = DIMENSION.get(who, {}).get(dim, f"value {dim} (unknown)")
    if not values:
        return f"{head}: asks for {name}"
    return f"{head}: {verb}{name} = {values_text(who, dim, values)}"


def split_frames(buffer):
    """The complete frames in the buffer, and what is left of the last one (TCP may cut it)."""
    *frames, rest = buffer.split("##")
    return [f.strip() + "##" for f in frames if f.strip()], rest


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


def bursts(times, window=5.0):
    """Frames a few seconds apart are one event: the gateway sends its reports in groups."""
    starts = []
    last = None
    for t in times:
        if last is None or t - last > window:
            starts.append(t)
        last = t
    return starts


def print_summary(seen, names):
    """seen: key -> list of timestamps. Tells a periodic key (steady gaps) from an operated one."""
    if not seen:
        print("\nNothing was logged.")
        return
    print(f"\n{'what':<48} {'label':<16} {'count':>6}  pattern")
    for key, times in sorted(seen.items(), key=lambda kv: -len(kv[1])):
        label = names.get(key, "")
        events = bursts(times)
        if len(events) < 3:
            pattern = "seen once" if len(times) == 1 else "too few to tell"
        else:
            gaps = [b - a for a, b in zip(events, events[1:])]
            med = statistics.median(gaps)
            spread = statistics.pstdev(gaps) if len(gaps) > 1 else 0
            pattern = (f"periodic, about every {med:.0f} s" if med > 1 and spread < med * 0.25
                       else "irregular")
        who, _, where = key.partition(" ")
        print(f"{title(who, where):<48} {label:<16} {len(times):>6}  {pattern}")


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
    buffer = ""
    with out.open("a", encoding="utf-8") as f:
        try:
            while args.seconds == 0 or time.time() - start < args.seconds:
                chunk = read(sock, 5)
                if chunk is None:
                    break
                frames, buffer = split_frames(buffer + chunk)
                for frame in frames:
                    meaning = decode(frame)
                    parsed = parse(frame)
                    if parsed:
                        kind, who, where, _ = parsed
                        key = f"{who} {where}"
                        seen[key].append(time.time())
                        # ask only about things that get operated, not about diagnostics
                        if args.ask and args.learn and key not in names and kind == "command":
                            label = input(f"New: {meaning}. Name it (blank to skip): ").strip()
                            if label:
                                names[key] = label
                                save_names(args.learn, names)
                        if key in names:
                            meaning += f"  [{names[key]}]"
                    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {frame:<28}  {meaning}"
                    print(line)
                    f.write(line + "\n")
                    f.flush()
        except KeyboardInterrupt:
            print("\nStopped.")
    sock.close()
    print_summary(seen, names)


if __name__ == "__main__":
    main()
