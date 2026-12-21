"""The material table, shared by every scene. restir/surface.gpu reads these rows.

Most new materials only need a row here. Add a `look` when a surface needs its
own color formula, and handle it in `paint` in surface.gpu.
"""
# How light continues after a hit
DIFFUSE, MIRROR_LIKE, GLASS_LIKE, WATER_LIKE, SHEET = range(5)
# Color formulas
PLAIN, STAINED, OXIDE, LIVING, DRIED = range(5)
# Texture files: none, maps/atlas.jpg (3 x 3), maps/garden.jpg (4 x 3), maps/arrowhead.png
NONE, ATLAS, GARDEN_MAP, BLADES = range(4)
DETAIL = 1                    # relief in maps/detail.jpg (3 x 2)
OPAQUE, FERN_MASK, BLADE_ALPHA = range(3)

TABLE = []


def material(surface=DIFFUSE, look=PLAIN, cutout=OPAQUE, scale=1.8, color=(NONE, 0), gain=1,
             relief=(NONE, 0), strength=1):
    """Add a row and return its index.

    scale is metres per texture repeat. color and relief are (file, tile).
    Without relief a surface is perfectly matte.
    """
    TABLE.append([surface, look, cutout, scale, *color, gain, 0, *relief, strength, 0])
    return len(TABLE)-1


# Untextured
MATTE = material()
MIRROR = material(MIRROR_LIKE)
GLASS = material(GLASS_LIKE)      # tint is absorption per metre
WATER = material(WATER_LIKE)

# Meshes with their own texture coordinates
FERN = material(SHEET, cutout=FERN_MASK, color=(ATLAS, 0))
BUST = material(color=(ATLAS, 1))
LEAF = material(SHEET, LIVING, BLADE_ALPHA, color=(BLADES, 0), relief=(DETAIL, 5), strength=.36)
DRY_LEAF = material(DIFFUSE, DRIED, BLADE_ALPHA, color=(BLADES, 0), relief=(DETAIL, 5), strength=.36)

# Building materials, projected onto the nearest axis
SANDSTONE = material(color=(ATLAS, 2), gain=1.6)
PAVING = material(color=(ATLAS, 3))
PLANKS = material(color=(ATLAS, 4), scale=1.92, relief=(DETAIL, 0))
PLASTER = material(look=STAINED, color=(ATLAS, 5), scale=2.8, relief=(DETAIL, 1), strength=2.2)
DAMP = material(color=(ATLAS, 6), relief=(DETAIL, 2))
RUST = material(look=OXIDE, color=(ATLAS, 7), scale=.68, relief=(DETAIL, 3))
TIMBER = material(color=(ATLAS, 8), relief=(DETAIL, 4), strength=1.42)
CEDAR = material(color=(GARDEN_MAP, 0), relief=(GARDEN_MAP, 4))
LICHEN = material(color=(GARDEN_MAP, 1), relief=(GARDEN_MAP, 5))
EARTH = material(color=(GARDEN_MAP, 2), relief=(GARDEN_MAP, 6))
GRAVEL = material(color=(GARDEN_MAP, 3), relief=(GARDEN_MAP, 7))

# Tints multiply the texture, or set the color of an untextured surface.
WHITE = (1, 1, 1)
INK = (.037, .043, .044)
SILVER = (.96, .975, .99)
