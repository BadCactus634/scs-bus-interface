# The board

85.6 x 30.8 mm, 4 layers, 1.6 mm FR4, parts on both sides, two 3.2 mm holes. Tall parts, connectors, buttons and LEDs are on top, most of the small ones on the back. The notch in the bottom left corner makes room for the bus plug, which ends up inside the outline. The outline is made for the [DIN rail case](case.md), two modules wide.

The inner layers are ground, split by the isolation barrier like the outer ones; the second one also carries a few short signal tracks.

![Front](images/board-front.png)

## Block diagram

```
 bus      PTC + damped      bridge +
 2 wires  inductors         TVS
 ----------------------------+------------------------+
                             |                        |
                   3V3 LDO   RX: two dividers,        TX: MOSFET, PTC + 82 ohm,
                   (bus      comparator               pulse limiter
                   side)
========================= digital isolator (CA-IS3721LS) =========================
                             RX = GPIO3               TX = GPIO10
                                     ESP32-C3-WROOM-02U
                      USB-C, UART pads, buttons, LEDs
```

## Requirements it was designed to

| | |
|---|---|
| Bus voltage | 18 to 28 V, either polarity |
| Pulse | 34 µs in a 104 µs bit, 3 to 6 V deep |
| Idle draw from the bus | below 10 mA |
| Towards the ESP32 | RX idle high, low during a pulse; TX high drives a pulse |
| Stuck transmitter | releases the bus within 200 µs |
| Isolation | functional, 3 mm minimum between the two sides (both are SELV) |

## How the front end works

**Input.** A resettable fuse, one 100 µH inductor per wire damped by 1 k, a bridge rectifier and a TVS. The inductors sit in front so that the capacitance of bridge and TVS does not load the high frequencies of video door entry systems. In the model the board still shows a few hundred ohm at 39 MHz at worst, depending on the inductors' parasitics: **check the video with the board connected.**

**Receiver.** Two dividers from the rectified bus into an LM393. One is fast and sees the pulses. The other has a 10 µF capacitor, keeps the average and sits about 1.45 V lower: that is the threshold, and it moves with the bus. The four divider resistors are 0.1 %: with 1 % parts the threshold could drift between 0.55 and 2.93 V and miss the weakest measured pulse.

**Transmitter.** The signal is AC coupled (1 nF, 100 k) into a Schmitt buffer, so a pulse can only last so long. The MOSFET pulls the bus through a 50 mA PTC (F2), 82 Ω (2 W) and 10 µH. The AC coupling protects against a stuck output; the PTC protects against a shorted MOSFET or firmware that keeps sending pulses forever (it opens in under 5 s in every simulated case, where a plain 100 Ω resistor would burn).

**Supply.** The bus side runs from the bus through a linear regulator. The logic side gets 5 V from USB or from an isolated 6 W converter that is always fed by the bus (10 mH, 47 Ω and 100 µF keep its switching noise off the bus); the two 5 V sources are joined with diodes, so either one is enough. Bus power is on unless you cut JP1. **Check the video with the board connected.**

**Known limit.** If C16, C17 or the converter input failed short, about 260 mA would flow, which is not enough to open F1: R27 would take about 3 W, far above its 0.75 W, and L4 as much. R27 is expected to overheat and burn open, which ends the fault; this has not been tried. It takes a part failing first, so no extra fuse was added.

**Not taking power from the bus.** Cut the thin copper bridge between the two pads of JP1 (`CUT = USB POWER ONLY` on the board) and the converter is off the bus: the logic side then needs the USB. Do it if the converter disturbs the video, or if the bus is shared and you do not want to load it. The bus side still takes a few milliamps. A drop of solder on JP1 puts it back.

What the bus has to give, from `sim/supply.py` (logic side only, the bus side adds less than 10 mA):

| ESP32-C3 | From a 27 V bus | Lowest bus voltage |
|---|---|---|
| WiFi in modem sleep (the ESP-IDF default) | about 10 mA | 18 V |
| WiFi always listening | about 25 to 30 mA, peaks of 40 | 18 V |
| the same, plus 50 mA taken from J3 | about 45 mA, peaks of 60 | 22 V |
| heavy traffic, sending 20 % of the time | about 45 mA, peaks of 50 | 22 V |

These are milliamps at 27 V, not at 3.3 V: the converter trades voltage for current, so 30 mA from the bus are about 95 mA on the 5 V side. The ESP32-C3 takes 82 mA while it receives and up to 345 mA while it sends at full power. Sending lasts milliseconds and the 100 µF capacitor covers it. **The bus alone cannot feed non stop sending**, at any voltage: if the converter drops out the ESP32 restarts. Status messages are far below that; long downloads (a firmware update over WiFi) are the case to watch, so limit their speed or plug in the USB.

At power up it takes up to 250 mA for a few milliseconds. A MyHOME supply gives 600 mA (E49) or 1.2 A (E46ADCN) for the whole system: count this board as one more device and check what is left. On a long line what matters is the voltage where the board is connected; next to the supply, in the panel, it is the highest.

**Isolator.** The "L" version keeps its outputs low when the other side is off, so the transmitter stays off when the ESP32 is unpowered.

## Connectors and controls

| Name | What |
|---|---|
| SCS BUS | pluggable terminal, 5.08 mm (2EDG family). Right angle (90 degrees) socket and its plug, bought as a pair, you solder the socket |
| USB | power, programming and serial, all through the ESP32-C3's native USB (hold BOOT, press RESET, flash). No header is needed to program it |
| UART (J3) | five bare holes, 2.54 mm: 5V, 3V3, GND, TX (from the board), RX (into the board). 3.3 V logic. For a Raspberry Pi or another microcontroller: solder a header if you need one |
| RESET, BOOT, USER | EN, GPIO9, GPIO1 |

**Feeding something from J3.** The 5V and 3V3 pins together can give 50 mA at most (`MAX 50mA` on the board), and less if the bus is under 22 V. Anything that takes more, such as a Raspberry Pi or a LoRa board, needs its own supply: then connect only GND, TX and RX. Do not feed the board from J3.

| LED | Meaning |
|---|---|
| BUS ON | the bus is connected and the bus side is powered |
| PWR | the logic side has 3V3, from USB or from the bus |
| ACT | GPIO4, for the firmware to show bus activity |
| USR | GPIO5, free |

## GPIO map

| GPIO | Use |
|---|---|
| 1 | USER button (to ground, use the internal pull up) |
| 3 | SCS receive |
| 4 | ACT LED |
| 5 | USR LED |
| 9 | BOOT |
| 10 | SCS transmit |
| 18, 19 | USB |
| 20, 21 | UART header RXD, TXD |

## Notes for the firmware

Found while comparing with Edoardo's gateway board (mebb-it/scs-esp32), which has the same front end.

* **Bus absent.** The isolator is the "L" version: with the bus side unpowered RX stays low. Treat RX low for more than 1 s as "bus absent" and RX high for more than 1 s as "bus back", not as traffic.
* **TX timing.** Bytes leave about 1060 to 1070 us apart and a frame must not be interrupted. The ESP32-C3 has one core, so send with the RMT peripheral and keep the transmit path out of anything that stalls on flash writes or WiFi; a software loop is not enough.
* **TX rate.** No more than 5 frames per second on average (the 50 mA PTC F2 is in the transmit path). Read RX before each pulse: if the bus is already low, someone else is sending, so give up and retry after a pause.
* **Start up.** TX (GPIO10) must stay low while booting and resetting. The 10 k pull-down on the logic side guarantees it, so never drive it high before transmission is enabled.
* **Power.** Leave WiFi modem sleep on: it cuts the draw from the bus to a third. Set the lowest WiFi transmit power that gives a stable link, and do not send in long bursts. Measure the current from the bus with WiFi on before relying on the numbers above.

## WiFi antenna

The module (ESP32-C3-WROOM-02U) has **no antenna of its own**: it has a U.FL connector, the common first generation one, also sold as IPEX 1 or MHF I. **Connect an antenna before you turn WiFi on.** Two ways:

* **Inside the case**: a small 2.4 GHz stick-on antenna with an IPEX 1 plug. Enough in a plastic panel with the router not far away. Keep it flat on the plastic, away from the board and from the rail.
* **Outside the panel**: an IPEX 1 to RP-SMA female bulkhead cable, 10 to 15 cm, and a normal 2.4 GHz WiFi antenna (RP-SMA male). Needed in a metal panel. The [case](case.md) has a place for the socket.

RP-SMA is what most WiFi antennas use, while plain SMA is common on other radios: the two screw together but the centre pin does not touch. IPEX 3 and IPEX 4 plugs are smaller and do not fit.

## Test points

`V+` rectified bus, `0V` bus side ground, `SIG` and `REF` comparator inputs, `CMP` comparator output, `GATE` MOSFET gate, `3V3` and `GND` on the logic side. Do not clip an earthed oscilloscope ground to both sides at once: you would remove the isolation.

## Simulation

`sim/check.py` runs the front end in ngspice and checks 38 conditions: every pulse detected with the bus at 20, 27 and 28 V, pulses of 3 and 6 V, the shape measured on a real system (dip and bounce, also weaker and stronger) and the comparator offset at both extremes; swapped terminals; no false pulse with 1 Vpp of 1 and 5 MHz; a 35 µs transmit pulse and 8 bits in a row at both extremes of buffer and MOSFET thresholds; release of a stuck transmitter (79 to 143 µs). All pass.

`sim/supply.py` checks that the bus alone can feed the ESP32 at 18, 20, 22 and 27 V.

The simulation uses simplified models, in particular for the bus and its power supply. It does not replace measurements.
