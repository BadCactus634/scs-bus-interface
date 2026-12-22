"""Board outline and the few positions the case depends on, in mm. Used by the board scripts and by ../case/case.py.

Origin at the board's top left corner, y down, components side seen from above. The bus is on the left.
Two DIN modules wide (30.8 mm of board in 35 mm), with a notch in the bottom left corner for the bus plug.
"""
X0, Y0 = 100.0, 88.0            # where that corner sits on the KiCad sheet
W, H, T = 85.6, 30.8, 1.6
NOTCH_X, NOTCH_Y = 8.5, 17.9    # the notch goes from x 0 to NOTCH_X and from NOTCH_Y down to the edge
R_OUT, R_IN = 1.0, 1.0          # outer corners, inner corner (routed with a 2 mm bit)
BARRIER = 45.0                  # centre of the isolation barrier
BARRIER_HALF = 2.05             # no tracks this far from it on both sides (3 mm between pads of U4 and U8)
HOLES = [(3.6, 3.6), (82.0, 3.6)]
HOLE_D = 3.2
BUTTONS = {"RESET": (49.6, 15.6), "BOOT": (55.4, 15.6), "USER": (61.2, 15.6)}
LEDS = {"BUS": (38.6, 22.2), "PWR": (49.6, 22.2), "ACT": (55.4, 22.2), "USR": (61.2, 22.2)}
BUS_PLUG_Y = 25.4               # centre line of the bus terminal
CUT = (36.0, 12.4)              # JP1, cut to stop feeding the logic side from the bus
USB_Y = 25.1                    # centre line of the USB connector, on the right edge


def corners():
    """(x, y, radius) of every corner, clockwise from the top left one."""
    return [(0, 0, R_OUT), (W, 0, R_OUT), (W, H, R_OUT), (NOTCH_X, H, R_OUT / 2),
            (NOTCH_X, NOTCH_Y, R_IN), (0, NOTCH_Y, R_OUT)]


def sheet(x, y):
    return X0 + x, Y0 + y
