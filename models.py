"""Read positions and UVs from the bundled Poly Haven glTF meshes."""
import json
import struct
from functools import lru_cache
from math import sin, cos
from geometry import ROOT, add, mul

FERN_SCAN, BUST = 5, 6


@lru_cache(None)
def geometry(name, index):
    directory = ROOT.parent / 'models'
    doc = json.loads((directory / (name+'.gltf')).read_text())
    binary = (directory / doc['buffers'][0]['uri']).read_bytes()

    def read(i):
        accessor = doc['accessors'][i]
        view = doc['bufferViews'][accessor['bufferView']]
        start = view.get('byteOffset',0)+accessor.get('byteOffset',0)
        fmt = {5123:'H',5125:'I',5126:'f'}[accessor['componentType']]
        size = {'SCALAR':1, 'VEC2':2, 'VEC3':3}[accessor['type']]
        element = struct.Struct('<'+size*fmt)
        stride = view.get('byteStride', element.size)
        return [element.unpack_from(binary, start+j*stride) for j in range(accessor['count'])]

    mesh = doc['meshes'][index]['primitives'][0]
    positions = read(mesh['attributes']['POSITION'])
    uvs = read(mesh['attributes']['TEXCOORD_0'])
    indices = [v[0] for v in read(mesh['indices'])]
    return positions, uvs, indices


def plant(scene, pos, scale):
    place(scene, 'fern_02', scene.rng.choice([2,3]), pos, scale, scene.rand(0,6.28), FERN_SCAN)


def place(scene, name, index, pos, scale, angle, kind):
    points, uvs, indices = geometry(name,index)
    s, c = sin(angle), cos(angle)
    vertices = [add(pos,mul((x*c+z*s,y,z*c-x*s),scale)) for x,y,z in points]
    for k in range(0,len(indices),3):
        a,b,c = indices[k:k+3]
        scene.tri(vertices[a], vertices[b], vertices[c], (0,0,0), kind)
        # Textured triangles use the spare radius and tint slots for three UV pairs.
        data = scene.primitives[-1][2]
        data[7] = -1-uvs[a][0]
        data[11] = uvs[a][1]
        data[12:16] = [*uvs[b], *uvs[c]]
