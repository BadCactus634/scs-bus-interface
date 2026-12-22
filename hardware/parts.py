"""Every part of the board: symbol, footprint, value, LCSC code and nets.

The schematic is drawn from this table by schematic.py.
"""

R0603 = "Resistor_SMD:R_0603_1608Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
C1206 = "Capacitor_SMD:C_1206_3216Metric"
SOD323 = "Diode_SMD:D_SOD-323"
TP_FP = "TestPoint:TestPoint_Pad_D1.5mm"

RES = {"100k": "C25803", "5.1k": "C23186", "4.75k": "C25972", "4.99k": "C23046", "1M": "C22935",
       "4.7k": "C23162", "1k": "C21190", "10k": "C25804", "100": "C22775"}
CAP = {"220pF": ("C1603", C0603), "1nF": ("C1588", C0603),
       "100nF": ("C14663", C0603), "1uF": ("C15849", C0603),
       "10uF": ("C15850", C0805), "10uF/50V": ("C13585", C1206)}

# block -> list of (ref, symbol, footprint, value, lcsc, {pin: net or None})
BLOCKS = {}


def part(block, ref, symbol, footprint, value, lcsc, pins):
    BLOCKS.setdefault(block, []).append((ref, symbol, footprint, value, lcsc, pins))


def r(block, ref, value, a, b):
    part(block, ref, "Device:R", R0603, value, RES[value], {"1": a, "2": b})


def c(block, ref, value, a, b):
    lcsc, footprint = CAP[value]
    part(block, ref, "Device:C", footprint, value, lcsc, {"1": a, "2": b})


def tp(block, ref, net):
    part(block, ref, "Connector:TestPoint", TP_FP, net, "", {"1": net})


B = "1 Bus input"
part(B, "J1", "lcsc:KF2EDGR-5.08-2P", "lcsc:CONN-TH_2P-P5.08_KF2EDGR-5.08-2P",
     "SCS BUS", "C441204", {"1": "BUS_A", "2": "BUS_B"})
part(B, "F1", "Device:Polyfuse", "Fuse:Fuse_1206_3216Metric", "250mA/33V", "C2977524",
     {"1": "BUS_A", "2": "PTC_OUT"})
for ref, a, b in (("L1", "PTC_OUT", "AC1"), ("L2", "BUS_B", "AC2")):
    part(B, ref, "Device:L", "Inductor_SMD:L_Sunlord_SWPA4030S", "100uH", "C83471",
         {"1": a, "2": b})
r(B, "R1", "1k", "PTC_OUT", "AC1")
r(B, "R2", "1k", "BUS_B", "AC2")
part(B, "D1", "lcsc:MB10S_C2488", "lcsc:MBS_L4.7-W3.8-P2.40-LS7.0-TL", "MB10S", "C2488",
     {"1": "VBUS", "2": "BGND", "3": "AC1", "4": "AC2"})
part(B, "D2", "Device:D_Zener", "Diode_SMD:D_SMB", "SMBJ33A", "C353366",
     {"1": "VBUS", "2": "BGND"})
tp(B, "TP1", "VBUS")
tp(B, "TP2", "BGND")

S = "2 Bus side supply"
part(S, "D3", "Device:D", SOD323, "1N4148WS", "C2128", {"2": "VBUS", "1": "SUP_D"})
r(S, "R3", "1k", "SUP_D", "SUP_IN")
c(S, "C1", "10uF/50V", "SUP_IN", "BGND")
part(S, "U1", "Regulator_Linear:XC6206PxxxMR", "Package_TO_SOT_SMD:SOT-23",
     "ME6203A33M3G", "C87842", {"1": "BGND", "2": "3V3B", "3": "SUP_IN"})
c(S, "C2", "10uF", "3V3B", "BGND")

X = "3 Receiver"
# R4-R7 at 0.1 % (thin film): with 1 % parts the threshold could drift from 0.55 to 2.93 V under idle and miss
# the weakest measured pulse (2.8 V); with 0.1 % it stays between 1.44 and 2.04 V (found by Edoardo, mebb-it/scs-esp32)
part(X, "R4", "Device:R", R0603, "100k 0.1%", "C122538", {"1": "VBUS", "2": "SIG"})
part(X, "R5", "Device:R", R0603, "4.99k 0.1%", "C723532", {"1": "SIG", "2": "BGND"})
c(X, "C3", "220pF", "SIG", "BGND")
part(X, "R6", "Device:R", R0603, "100k 0.1%", "C122538", {"1": "VBUS", "2": "REF"})
part(X, "R7", "Device:R", R0603, "4.7k 0.1%", "C513565", {"1": "REF", "2": "BGND"})
c(X, "C4", "10uF", "REF", "BGND")
r(X, "R8", "1M", "CMP_OUT", "SIG")
part(X, "U2", "Comparator:LM393", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "LM393DR2G",
     "C7955", {"1": "CMP_OUT", "2": "REF", "3": "SIG", "4": "BGND",
               "5": "BGND", "6": "3V3B", "7": None, "8": "3V3B"})
r(X, "R9", "4.7k", "3V3B", "CMP_OUT")
c(X, "C5", "100nF", "3V3B", "BGND")
tp(X, "TP3", "SIG")
tp(X, "TP4", "REF")
tp(X, "TP5", "CMP_OUT")

T = "4 Transmitter"
c(T, "C6", "1nF", "TX_B", "OS")
r(T, "R10", "100k", "OS", "BGND")
part(T, "D4", "Device:D_Schottky", SOD323, "BAT54WS", "C3040452", {"1": "OS", "2": "BGND"})
part(T, "D5", "Device:D_Schottky", SOD323, "BAT54WS", "C3040452", {"2": "OS", "1": "3V3B"})
part(T, "U3", "74xGxx:74LVC1G17", "Package_TO_SOT_SMD:SOT-23-5", "SN74LVC1G17",
     "C19829662", {"1": None, "2": "OS", "3": "BGND", "4": "BUF_OUT", "5": "3V3B"})
c(T, "C7", "100nF", "3V3B", "BGND")
r(T, "R11", "100", "BUF_OUT", "GATE")
r(T, "R12", "100k", "GATE", "BGND")
part(T, "Q1", "Transistor_FET:AO3400A", "Package_TO_SOT_SMD:SOT-23", "SI2310", "C2938374",
     {"1": "GATE", "2": "BGND", "3": "DRAIN"})
# F2 and R13 (found by Edoardo, mebb-it/scs-esp32, simulated): with Q1 shorted the bus sees R13 and 27 V / 100 ohm = 270 mA
# burns a 1 W resistor. A 50 mA PTC (trip 150 mA) opens in 0.7 to 4.8 s in 12 cases out of 12, with R13 82 ohm 2 W.
part(T, "F2", "Device:Polyfuse", "Fuse:Fuse_1206_3216Metric", "50mA/60V", "C883115",
     {"1": "VBUS", "2": "TX_PTC"})
part(T, "R13", "Device:R", "Resistor_SMD:R_2512_6332Metric", "82 2W", "C7468298",
     {"1": "TX_PTC", "2": "TX_L"})
part(T, "L3", "Device:L", "Inductor_SMD:L_Sunlord_SWPA4030S", "10uH", "C38117",
     {"1": "TX_L", "2": "DRAIN"})
part(T, "D6", "Device:D", SOD323, "1N4148WS", "C2128", {"2": "DRAIN", "1": "VBUS"})
tp(T, "TP6", "GATE")

I = "5 Isolation"
part(I, "U4", "scs:CA-IS3721LS", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "CA-IS3721LS",
     "C5121216", {"1": "+3V3", "2": "TX_SCS", "3": "RX_SCS", "4": "GND",
                  "5": "BGND", "6": "CMP_OUT", "7": "TX_B", "8": "3V3B"})
c(I, "C8", "100nF", "+3V3", "GND")
c(I, "C9", "100nF", "3V3B", "BGND")
r(I, "R14", "10k", "TX_SCS", "GND")

U = "6 USB and power"
part(U, "J2", "Connector:USB_C_Receptacle_USB2.0_16P",
     "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12", "USB-C", "C165948",
     {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND", "SH": "GND",
      "A4": "USB_5V", "A9": "USB_5V", "B4": "USB_5V", "B9": "USB_5V",
      "A5": "CC1", "B5": "CC2", "A6": "UDP_J", "B6": "UDP_J",
      "A7": "UDM_J", "B7": "UDM_J", "A8": None, "B8": None})
r(U, "R15", "5.1k", "CC1", "GND")
r(U, "R16", "5.1k", "CC2", "GND")
part(U, "U5", "Power_Protection:USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6",
     "USBLC6-2SC6", "C7519",
     {"1": "UDM_J", "2": "GND", "3": "UDP_J", "4": "UDP", "5": "USB_5V", "6": "UDM"})
part(U, "D7", "Device:D_Schottky", "Diode_SMD:D_SMA", "SS34", "C8678",
     {"2": "USB_5V", "1": "+5V"})
c(U, "C15", "100nF", "USB_5V", "GND")
c(U, "C10", "10uF", "+5V", "GND")
part(U, "U6", "Regulator_Linear:AMS1117-3.3", "Package_TO_SOT_SMD:SOT-223-3_TabPin2",
     "AMS1117-3.3", "C6186", {"1": "GND", "2": "+3V3", "3": "+5V"})
c(U, "C11", "10uF", "+3V3", "GND")

M = "7 ESP32-C3"
module = {str(n): "GND" for n in [9] + list(range(19, 28))}
module.update({"1": "+3V3", "2": "EN", "3": "LED_ACT", "4": "LED_USER", "5": None, "6": None, "7": "IO8", "8": "BOOT",
               "10": "TX_SCS", "11": "PI_TO_ESP", "12": "ESP_TO_PI", "13": "UDM", "14": "UDP", "15": "RX_SCS",
               "16": "IO2", "17": "USER_BTN", "18": None})
# the version with a connector for the antenna, first generation (U.FL, MHF I, "IPEX 1"): the cables sold everywhere
part(M, "U7", "lcsc:ESP32-C3-WROOM-02U-N4", "lcsc:WIFI-SMD_ESP32-C3-WROOM-02U",
     "ESP32-C3-WROOM-02U-N4", "C2926676", module)
c(M, "C12", "10uF", "+3V3", "GND")
c(M, "C13", "100nF", "+3V3", "GND")
r(M, "R17", "10k", "+3V3", "EN")
c(M, "C14", "1uF", "EN", "GND")
r(M, "R18", "10k", "+3V3", "BOOT")
r(M, "R19", "10k", "+3V3", "IO8")
r(M, "R20", "10k", "+3V3", "IO2")
for ref, net, label in (("SW1", "EN", "RESET"), ("SW2", "BOOT", "BOOT")):
    part(M, ref, "Switch:SW_Push", "Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A",
         label, "C318884", {"1": net, "2": "GND"})

H = "8 LEDs, header, test points, holes"
r(H, "R21", "1k", "+3V3", "LED1_A")
part(H, "D8", "Device:LED", "LED_SMD:LED_0603_1608Metric", "WHITE PWR", "C2290",
     {"2": "LED1_A", "1": "GND"})
r(H, "R22", "1k", "LED_ACT", "LED2_A")
part(H, "D9", "Device:LED", "LED_SMD:LED_0603_1608Metric", "WHITE ACT", "C2290",
     {"2": "LED2_A", "1": "GND"})
r(H, "R25", "1k", "LED_USER", "LED3_A")
part(H, "D11", "Device:LED", "LED_SMD:LED_0603_1608Metric", "RED USR", "C2286",
     {"2": "LED3_A", "1": "GND"})
r(H, "R26", "1k", "3V3B", "LED4_A")
part(H, "D10", "Device:LED", "LED_SMD:LED_0603_1608Metric", "RED BUS ON", "C2286",
     {"2": "LED4_A", "1": "BGND"})
part(H, "SW3", "Switch:SW_Push", "Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A",
     "USER", "C318884", {"1": "USER_BTN", "2": "GND"})
part(H, "J3", "Connector_Generic:Conn_01x05",
     "Connector_PinHeader_2.54mm:PinHeader_1x05_P2.54mm_Vertical", "UART (not fitted)",
     "C492404", {"1": "+5V", "2": "+3V3", "3": "GND", "4": "ESP_TO_PI", "5": "PI_TO_ESP"})
tp(H, "TP7", "GND")
tp(H, "TP8", "+3V3")
for n in range(1, 3):
    part(H, f"H{n}", "Mechanical:MountingHole", "MountingHole:MountingHole_3.2mm_M3",
         "M3", "", {})

P = "9 Power from the bus (isolated)"
# closed as made; cut it and the converter takes nothing from the bus, the logic side then needs USB
part(P, "JP1", "Jumper:SolderJumper_2_Bridged", "Jumper:SolderJumper-2_P1.3mm_Bridged_RoundedPad1.0x1.5mm",
     "bus power", "", {"1": "VBUS", "2": "PWR_IN"})
part(P, "D12", "Device:D_Schottky", "Diode_SMD:D_SMA", "SS34", "C8678",
     {"2": "PWR_IN", "1": "PWR_D"})
# 47 ohm, not 100: with 100 the supply collapses at 20 V when the radio is always listening (sim/supply.py)
part(P, "R27", "Device:R", "Resistor_SMD:R_1206_3216Metric", "47 0.75W", "C3008836",
     {"1": "PWR_D", "2": "PWR_L"})
part(P, "L4", "Device:L", "Inductor_SMD:L_Changjiang_FNR6045S", "10mH", "C168108",
     {"1": "PWR_L", "2": "CONV_IN"})
part(P, "C16", "Device:C_Polarized", "Capacitor_SMD:CP_Elec_8x10", "100uF/63V", "C487384",
     {"1": "CONV_IN", "2": "BGND"})
c(P, "C17", "10uF/50V", "CONV_IN", "BGND")
part(P, "U8", "scs:URB2405S-6WR3", "scs:Converter_URB_S_6WR3", "URB2405S-6WR3", "C3031185",
     {"1": "BGND", "2": "CONV_IN", "3": None, "5": None, "6": "CONV_5V", "7": "GND", "8": None})
c(P, "C18", "10uF", "CONV_5V", "GND")
part(P, "D13", "Device:D_Schottky", "Diode_SMD:D_SMA", "SS34", "C8678",
     {"2": "CONV_5V", "1": "+5V"})

# nets whose only driver is a connector or a passive: ERC needs a power flag
FLAGS = ["BGND", "VBUS", "SUP_IN", "GND", "USB_5V", "+5V", "CONV_IN"]
