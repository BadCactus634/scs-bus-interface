# SCS bus interface

A small board that reads and writes the BTicino / Legrand SCS bus (MyHOME automation and 2 wire video door entry) and talks to it with an ESP32-C3 over WiFi, USB or UART.

![The board](docs/images/board-angle.png)

> **Status: revision 2.2, not built yet.** The circuit passes simulation, ERC and DRC, and the receiver was tuned on [measurements](docs/measurements.md) of a real MyHOME automation bus (the video door entry is still to be measured), but no board has been assembled or connected to a bus. If you order it now you are ordering a prototype. Photos of the real board will land here when it arrives.

## What it does

* Receives and transmits on the 2 wire bus, either polarity.
* Galvanically isolated, and powered from the bus alone through an isolated converter. USB also works, and flashes the ESP32-C3.
* The receive threshold follows the bus level, so it does not care whether the bus sits at 20 or 28 V.
* The transmit pulse is limited in hardware: if the firmware hangs with the output high, the bus is released within 200 µs.
* ESP32-C3 with a connector for an [antenna](docs/board.md#wifi-antenna) (bought separately), USB-C (power, programming, serial) and pads for a UART header, to connect a Raspberry Pi or another microcontroller.
* Reset, boot and user buttons, LEDs for power, bus, activity and one free for you.
* 86 x 31 mm, made for a [DIN rail case](docs/case.md) two modules wide that you can print, without screws.

![In its case](docs/images/case.png)

![Top view](docs/images/board-top.png)

## Documentation

| | |
|---|---|
| [The SCS bus](docs/scs-bus.md) | voltages, signal, telegrams, installation limits, and how sure each number is |
| [The board](docs/board.md) | block diagram, circuit, connectors, test points, simulation |
| [Panels and MyHOME_Suite](docs/myhome.md) | DIN modules, power supplies, configuration, OpenWebNet |
| [The OpenWebNet gateway](docs/openwebnet-gateway.md) | the gateway's own protocol: frames, sessions, login, and a read only explorer |
| [Case](docs/case.md) | printable DIN rail case |
| [Measurements](docs/measurements.md) | what was measured on a real bus, and how to measure yours |
| [Ordering](docs/ordering.md) | JLCPCB files, costs, bring up |
| [Sources](docs/sources.md) | everything I read |
| [Schematic (PDF)](docs/scs-interface.pdf) | |

## Layout of the repository

```
hardware/     KiCad project and the scripts that draw, place, route and export it
production/   gerbers, BOM and placement file for JLCPCB
case/         3D printable case (build123d, STL, STEP)
sim/          ngspice model of the front end, its checks, and replay of oscilloscope captures
tools/        owmonitor.py, a read only OpenWebNet logger and decoder
docs/         documentation and renders
```

The board is generated from `hardware/parts.py`: edit the table, run `cad run schematic.py`, then `sh build_board.sh` and, for the production files, `sh fab.sh`. The outline and the positions the case depends on are in `hardware/outline.py`, which the case reads too. The scripts use [text-to-cad](https://github.com/earthtojake/text-to-cad) to drive KiCad without its interface. You can also just open the `.kicad_pro` in a recent KiCad (the files are saved by a 10.99 nightly; for KiCad 10 use `kicad-cli project downgrade`).

## Not included

Firmware. It comes after the board has been measured and tested. [ESPHome SCS Bridge](https://github.com/r0bb10/ESPHome-SCS-Bridge) expects the same signal polarity as this board (RX idle high, TX high drives a pulse) and uses an external interface circuit.

## Safety

The SCS bus is SELV, but it is in the same building as 230 V. Work on the bus terminals only, and know what you are touching. In an apartment block the door entry riser is shared: connect on your own branch and ask the administrator first. A door that opens over WiFi needs passwords and must not be exposed to the Internet.

This project is not made or endorsed by BTicino or Legrand. SCS, MyHOME and BTicino are their trademarks.

## Credits

Designed by **Stefano Rossi**, [natmus.net](https://natmus.net), [@BadCactus634](https://github.com/BadCactus634).

It would not exist without the people who studied this bus first: G. Pagani (guidopic), Michael Stapelberg, r0bb10 and the others listed in [sources](docs/sources.md).

Free for non commercial use: software under [PolyForm Noncommercial 1.0.0](licenses/PolyForm-Noncommercial-1.0.0.md), hardware, case and documentation under [CC BY-NC-SA 4.0](licenses/CC-BY-NC-SA-4.0.txt), see [LICENSE](LICENSE). Selling it or using it in a commercial product needs the author's written permission. Third party material is listed in [THIRD-PARTY.md](THIRD-PARTY.md).

## In italiano

Scheda per leggere e scrivere sul bus SCS BTicino (automazione MyHOME e videocitofono 2 fili) con un ESP32. È la revisione 2.2, ancora da costruire e provare. La documentazione è in inglese perché SCS si usa anche fuori dall'Italia; il racconto in italiano è su [natmus.net](https://natmus.net).
