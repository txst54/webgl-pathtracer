"""Convert a Y-up OBJ export in metres, preserving its original camera space."""
import argparse
from pathlib import Path
from geometry import ROOT, Scene, GLASS, MIRROR, DIFFUSE


def materials(path):
    values = {}
    name = None
    for line in path.read_text(errors='replace').splitlines():
        fields = line.partition('#')[0].split()
        if not fields:
            continue
        op, *args = fields
        if op == 'newmtl':
            name = ' '.join(args)
            values[name] = {}
        elif name and op in ('Kd', 'illum'):
            values[name][op] = list(map(float, args))
    return values


def read_obj(path):
    scene, vertices, library, material = Scene(), [], {}, ''
    with path.open(errors='replace') as stream:
        for line in stream:
            fields = line.partition('#')[0].split()
            if not fields:
                continue
            op, *args = fields
            if op == 'mtllib':
                library.update(materials(path.parent / ' '.join(args)))
            elif op == 'usemtl':
                material = ' '.join(args)
            elif op == 'v':
                vertices.append(tuple(map(float,args[:3])))
            elif op == 'f':
                m = library.get(material,{})
                model = m.get('illum',[2])[0]
                kind = {5:MIRROR,6:GLASS,7:GLASS}.get(model,DIFFUSE)
                color = m.get('Kd',[.55]*3)
                if kind == GLASS:
                    color = [1-x for x in color]
                indices = [int(s.split('/')[0]) for s in args]
                if 0 in indices:
                    raise ValueError('OBJ indices start at 1')
                face = [vertices[i-1 if i>0 else i] for i in indices]
                for b,c in zip(face[1:],face[2:]):
                    scene.tri(face[0],b,c,color,kind)
    return scene


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mesh',type=Path)
    parser.add_argument('--eye',nargs=3,type=float,default=(0,1.5,3.5))
    parser.add_argument('--target',nargs=3,type=float,default=(0,1.25,0))
    args = parser.parse_args()
    read_obj(args.mesh).save('custom')
    (ROOT/'custom.gpu').write_text(f'''let data = json("custom.json")
let start = {tuple(args.eye)}, focus = {tuple(args.target)}, sun = (1,.6,.11)
let env = texture("maps/chinese_garden.jpg")
let exposure = 1
import "render.gpu"
''')
