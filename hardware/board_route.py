"""Ground pours, antenna keepout and routing.  usage: cad run board_route.py"""
from cad import kicad_pcb
from cad.kicad import route

B = "scs-interface.kicad_pcb"
# the order was found by trying many: the board routes completely with this one
PLAN = [
    "UDM_J", "SCL", "TX_SCS", "IO8", "+3V3", "BOOT", "CC2", "UDM", "RX_SCS", "UDP_J", "LED_ACT", "CC1", "SDA",
    "UDP", "BUF_OUT", "IO2", "GATE", "OS", "USB_5V", "CMP_OUT", "SIG", "REF", "TX_B", "BUS_A", "PTC_OUT", "AC2",
    "TX_PTC", "3V3B", "VBUS", "USER_BTN", "AC1", "BUS_B", "SUP_D", "SUP_IN", "DRAIN", "LED_USER", "TX_L",
    "LED3_A", "EN", "LED1_A", "LED2_A", "PWR_D", "PI_TO_ESP", "PWR_L", "LED4_A", "CONV_5V", "+5V", "CONV_IN",
    "ESP_TO_PI",
]
# these end on pins too close together for the 0.5 mm of the power class
NARROW = {"USB_5V": 0.3, "+3V3": 0.3}
with kicad_pcb.edit(B) as b:
    names = {n.name for n in b.get_nets()}
    # In1 stays a whole ground plane; In2 is the second one and takes a track only where nothing else fits
    # first the corner ground pad of the module, which signals would otherwise wall in
    plan = [("U7.51", "U7.49")]
    for n in PLAN:
        net = n if n in names else "/" + n
        plan.append({"net": net, "width": NARROW[n]} if n in NARROW else net)
    result = route(b, plan, layers={"F.Cu": 1, "B.Cu": 1, "In2.Cu": 3}, via_cost=2.5)
print("\n".join(result.human_lines()))
