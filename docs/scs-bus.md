# The SCS bus

SCS ("Sistema a Cablaggio Semplificato") is the two wire bus used by BTicino and Legrand for MyHOME automation and for 2 wire video door entry. The same pair carries power and data (and, on door entry systems, audio and video). The protocol is proprietary.

How to read this page:

* **official**: a BTicino or Legrand document.
* **community**: measurements and schematics published by people. Good, but not guaranteed.
* **unverified**: seen once, check before relying on it.

## Power and wiring

| What | Value | Confidence |
|---|---|---|
| Nominal voltage | 27 V DC, SELV | official |
| Power supply output tolerance | 27 V ±2 % (127 V mains version) | official |
| Voltage accepted by devices | 18 to 27 V (F454), 20 to 27 V (344652) | official |
| E46ADCN supply | 1.2 A on the bus, 8 DIN modules | official |
| E49 supply | 600 mA | official |
| 346050 supply (door entry) | 27 V, 1.2 A in total, 6 DIN modules | official |
| Farthest device from the supply | 250 m | official |
| Total cable length | 500 m | official |
| Current available at 250 m | 600 mA with L4669, 400 mA with telephone cable | official |
| Cable | 2 twisted conductors, unshielded. L4669 (300/500 V), 336904/336905 (0.5 mm²) | official |
| With UTP5 cable | distances are halved | official |

What a device normally draws, in mA (official, maximum values): 2 module control 7.5, 3 module control 8, IR receiver 8.5, scenario unit 9, 1 relay actuator 15.5, 2 relay actuator 12.5, dimmer 5, 1 module actuator 13, F411/1 13.5, F411/2 14 to 25.5, F411/4 20.5 to 37.5, 2 input interface 3.5.

## Signal

| What | Value | Confidence |
|---|---|---|
| Speed | 9600 baud, 104 µs per bit | community, consistent |
| Logic 0 | the sender pulls the bus down for about 34 µs, then releases it | community, consistent |
| Logic 1 | no pulse | community, consistent |
| Byte | 1 start bit, 8 data bits LSB first, like a UART | community |
| Pulse depth | 28 V to 22 V (Stapelberg, door entry) or 27 V to about 24 V (guidopic) | community, they disagree |
| Pulse depth, measured here | 2.8 to 4.2 V below 27 V idle, then a 1 to 1.5 V bounce above idle | one MyHOME automation system, [measurements](measurements.md) |
| Video on 2 wire systems | modulated carriers in the MHz range | **unverified** |

A normal UART cannot read the line directly because the low time is only a third of the bit: sample at about 20 % of the bit, or stretch the pulse, or capture edges with a peripheral such as the ESP32 RMT.

## Telegrams

All community findings. The best written reference is the [protocol notes of ESPHome SCS Bridge](https://github.com/r0bb10/ESPHome-SCS-Bridge/blob/main/re/README.md).

| Frame | Bytes |
|---|---|
| Standard, 7 bytes | `A8 P0 P1 P2 P3 XOR A3` |
| Extended, 11 bytes | `A8 P0 … P7 XOR A3` |
| Acknowledge, 1 byte | `A5` |

* The XOR covers the payload bytes only.
* Example: `A8 11 00 12 00 03 A3` switches on the light at address 11.
* Commands are usually repeated (three times is common) when no `A5` comes back.
* Collisions: before each pulse a sender checks that the bus is not already low; if it is, it gives up and retries after a pause.

The waveform printed on the board is the byte `A8` that opens every frame.

## Door entry (2 wire)

The 2 wire door entry system uses the same electrical signalling for its data, so the same interface can read ring events and send the lock command. Which bytes open your door depends on how the system is configured: listen first and note what your own panel sends.
