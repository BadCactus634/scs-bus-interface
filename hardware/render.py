"""3D renders of the board into docs/images, from a temporary copy.

usage: python render.py [folder with extra 3D models] [board.step instead of the renders]

The copy gets a black solder mask and, for the three parts whose footprint comes from JLCPCB,
the 3D model found in the given folder (easyeda2kicad --3d). Needs the `cad` command and the
3D library of an installed KiCad.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE.parent / "docs" / "images"
LIBRARY = Path(os.environ.get("CAD_KICAD_3DMODELS", Path.home() /
               "AppData/Local/Programs/KiCad/10.0/share/kicad/3dmodels"))

STACKUP = """(stackup
		(layer "F.SilkS" (type "Top Silk Screen") (color "White"))
		(layer "F.Mask" (type "Top Solder Mask") (color "Black") (thickness 0.01))
		(layer "F.Cu" (type "copper") (thickness 0.035))
		(layer "dielectric 1" (type "prepreg") (thickness 0.21) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
		(layer "In1.Cu" (type "copper") (thickness 0.0152))
		(layer "dielectric 2" (type "core") (thickness 1.06) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
		(layer "In2.Cu" (type "copper") (thickness 0.0152))
		(layer "dielectric 3" (type "prepreg") (thickness 0.21) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
		(layer "B.Cu" (type "copper") (thickness 0.035))
		(layer "B.Mask" (type "Bottom Solder Mask") (color "Black") (thickness 0.01))
		(layer "B.SilkS" (type "Bottom Silk Screen") (color "White"))
		(copper_finish "HAL lead-free"))
	"""

VIEWS = {
    "board-top": ["--side", "top"],
    "board-bottom": ["--side", "bottom"],
    "board-angle": ["--side", "top", "--rotate", "-35,0,30", "--perspective", "--zoom", "0.9"],
    "board-front": ["--side", "top", "--rotate", "-55,0,-20", "--perspective", "--zoom", "0.9"],
}


# footprint on the board -> (LCSC code of the model, nudge in the model's own x, y)
PARTS = {
    "lcsc:WIFIM-SMD_ESP32-C3-MINI-1": ("C2838502", 0, 2.7),
    "lcsc:MBS_L4.7-W3.8-P2.40-LS7.0-TL": ("C2488", 0, 0),
    "lcsc:CONN-TH_2P-P5.08_KF2EDGR-5.08-2P": ("C441204", -2.4, -1.4),
    "Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A": ("C318884", 0, 0),
    "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12": ("C165948", 0, 0),
    "scs:Converter_URB_S_6WR3": ("C3031185", 8.89, -2.25, 12.0),
}

NOT_FITTED = ["Connector_PinHeader_2.54mm:PinHeader_1x05_P2.54mm_Vertical"]     # J3: bare holes


def end_of(text, start):
    """Index of the parenthesis that closes the one at start."""
    depth, i = 0, start
    while True:
        depth += {"(": 1, ")": -1}.get(text[i], 0)
        if depth == 0:
            return i
        i += 1


def add_models(text, extra):
    """Give these footprints the model downloaded with easyeda2kicad --3d into extra/<code>."""
    for footprint, (code, nx, ny, *nz) in PARTS.items():
        mod = next(extra.glob(f"{code}.pretty/*.kicad_mod"), None)
        step = next(extra.glob(f"{code}.3dshapes/*.step"), None)
        if not mod or not step:
            print("no model for", footprint)
            continue
        source = mod.read_text(encoding="utf-8")
        block = source[source.index("(model"):]
        block = block[:end_of(block, 0) + 1]
        block = re.sub(r'\(model\s+"[^"]*"', f'(model "{step.as_posix()}"', block)
        block = re.sub(r"(\(offset\s*\(xyz\s+)([-\d.]+)(\s+)([-\d.]+)",
                       lambda m: f"{m[1]}{float(m[2]) + nx:.3f}{m[3]}{float(m[4]) + ny:.3f}", block)
        block = re.sub(r"(\(offset\s*\(xyz\s+[-\d.]+\s+[-\d.]+\s+)([-\d.]+)",
                       lambda m: f"{m[1]}{float(m[2]) + sum(nz):.3f}", block)
        at = text.find(f'(footprint "{footprint}"')
        while at >= 0:
            end = end_of(text, at)
            body = text[at:end]
            while "(model" in body:
                m = body.index("(model")
                body = body[:m] + body[m + end_of(body[m:], 0) + 1:]
            body += block + "\n\t"
            text = text[:at] + body + text[end:]
            at = text.find(f'(footprint "{footprint}"', at + len(body))
    return text


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp, "board")
        shutil.copytree(HERE, work, ignore=shutil.ignore_patterns("stock", "tmp", "__pycache__"))
        board = work / "scs-interface.kicad_pcb"
        text = board.read_text(encoding="utf-8")
        if "(stackup" not in text:
            text = text.replace("(setup\n", "(setup\n\t\t" + STACKUP, 1)
        if len(sys.argv) > 1:
            text = add_models(text, Path(sys.argv[1]).resolve())
        for name in NOT_FITTED:
            at = text.index(f'(footprint "{name}"')
            model = text.index("(model", at)
            assert model < end_of(text, at)
            text = text[:model] + text[end_of(text, model) + 1:]
        board.write_text(text, encoding="utf-8")
        env = dict(os.environ, CAD_KICAD_3DMODELS=str(LIBRARY),
                   KICAD10_3DMODEL_DIR=str(LIBRARY))
        jobs = {OUT / f"{name}.png": ["render", *view, "--use-board-stackup-colors", "--width", "2400",
                                      "--height", "1600", "--quality", "high", "--background", "transparent"]
                for name, view in VIEWS.items()}
        if len(sys.argv) > 2:       # the board with its parts, to check the case against
            jobs = {Path(sys.argv[2]).resolve(): ["export", "step", "--force", "--subst-models", "--no-dnp",
                                                  "--user-origin", "100x118.8mm"]}
        for target, job in jobs.items():
            run = subprocess.run(
                ["cad", "run", "kicad-cli", "pcb", *job, "-o", str(target), str(board)], env=env,
                capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=500)
            print(target.name, "ok" if target.exists() else (run.stdout + run.stderr)[-600:])


if __name__ == "__main__":
    main()
