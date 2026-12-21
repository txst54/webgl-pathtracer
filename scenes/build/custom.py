"""Convert a Y-up OBJ export in metres, preserving its original camera space.

    python3 -m scenes.build.custom room.obj --eye 0 1.5 3 --target 0 1.2 0
"""
import argparse
from pathlib import Path

from gpukit import obj, scenefile
from gpukit.shapes import Shapes

from .__main__ import OUTPUT
from .materials import GLASS, MATTE, MIRROR, TABLE

ILLUMINATION = {5: MIRROR, 6: GLASS, 7: GLASS}
GREY = [.55]*3


def convert(path):
    scene = Shapes()
    for a, b, c, look in obj.read(path):
        material = ILLUMINATION.get(look.get('illum', [2])[0], MATTE)
        tint = look.get('Kd', GREY)
        if material == GLASS:
            tint = [1-x for x in tint]   # a glass tint is absorption per metre
        scene.tri(a, b, c, tint, material)
    return scene


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument('mesh', type=Path)
    parser.add_argument('--eye', nargs=3, type=float, default=(0, 1.5, 3.5))
    parser.add_argument('--target', nargs=3, type=float, default=(0, 1.25, 0))
    args = parser.parse_args()
    scenefile.write(OUTPUT / 'custom.json', convert(args.mesh).items, TABLE)
    (OUTPUT / 'custom.gpu').write_text(f'''let data = json("scenes/custom.json")
let start = {tuple(args.eye)}, focus = {tuple(args.target)}
let sun = (1,.6,.11), exposure = 1
let env = texture("scenes/maps/chinese_garden.jpg")
import "../restir/main.gpu"
''')
