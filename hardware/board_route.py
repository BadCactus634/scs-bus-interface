"""Ground pours, antenna keepout and routing.  usage: cad run board_route.py"""
from cad import kicad_pcb
from cad.kicad import route

B = "scs-interface.kicad_pcb"
# connections with the least room first, long nets last
PLAN = [
    "UDM_J", "UDP_J", "CC1", "CC2", "UDM", "UDP", "+3V3", "USB_5V",
    "OS", "BUF_OUT", "GATE", "SIG", "REF", "CMP_OUT", "TX_B",
    "BUS_A", "BUS_B", "PTC_OUT", "AC1", "AC2", "SUP_D", "SUP_IN",
    "DRAIN", "TX_PTC", "TX_L", "3V3B", "VBUS",
    "SDA", "SCL", "LED3_A", "LED4_A", "LED_USER", "USER_BTN",
    "IO2", "IO8", "EN", "BOOT", "LED1_A", "LED2_A", "LED_ACT",
    "PWR_D", "PWR_L", "CONV_IN", "CONV_5V", "RX_SCS", "TX_SCS", "PI_TO_ESP", "ESP_TO_PI", "+5V",
]
with kicad_pcb.edit(B) as b:
    names = {n.name for n in b.get_nets()}
    # first the corner ground pad of the module, which signals would otherwise wall in
    plan = [("U7.51", "U7.49")] + [n if n in names else "/" + n for n in PLAN]
    result = route(b, plan, layers={"F.Cu": 1, "B.Cu": 1.2}, via_cost=1.5)
print("\n".join(result.human_lines()))
