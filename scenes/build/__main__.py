"""Build every scene file, or only those named: python3 -m scenes.build corridor pond"""
from pathlib import Path
import sys

from gpukit import scenefile

from .gardens import Cloister, Pond
from .hall import Hall
from .materials import TABLE

OUTPUT = Path(__file__).resolve().parent.parent
SCENES = {
    'corridor': (Hall, {}),
    'bleed': (Hall, {'red': True}),
    'arcade': (Cloister, {}),
    'pond': (Pond, {}),
}


def build(name):
    kind, options = SCENES[name]
    scene = kind()
    scene.build(**options)
    scenefile.write(OUTPUT / (name+'.json'), scene.items, TABLE)


if __name__ == '__main__':
    names = sys.argv[1:] or list(SCENES)
    unknown = set(names) - set(SCENES)
    if unknown:
        sys.exit(f'Unknown scene {", ".join(sorted(unknown))}. Choose from {", ".join(SCENES)}.')
    for name in names:
        build(name)
