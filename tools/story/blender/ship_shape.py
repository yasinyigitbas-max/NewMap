"""The ship atlas layout (pixels x0, y0, x1, y1 in the 1024 ship_atlas.png), shared by paint_ship.py and ship_build.py."""
SHIP_BOX = {
    'hull': (0, 0, 512, 512), 'dome': (512, 0, 768, 256), 'rim': (768, 0, 1024, 256), 'under': (512, 256, 1024, 512),
    'wall': (0, 512, 512, 768), 'floor': (0, 768, 256, 1024), 'ceil': (256, 768, 512, 1024),
    'seat': (512, 512, 640, 640), 'console': (640, 512, 768, 640), 'screen': (768, 512, 1024, 640),
    'trim': (512, 640, 768, 768), 'strip': (768, 640, 1024, 672), 'port': (768, 672, 1024, 928),
    'frame': (512, 768, 768, 1024), 'dark': (768, 928, 1024, 1024),
}
