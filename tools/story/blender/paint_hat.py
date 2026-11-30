"""hat.png (128 px): flat colours with a little grain; top row the cap (crown, peak, -, button), bottom row the fedora
(crown, brim, band, -). python3 tools/story/blender/paint_hat.py assets/story/puddle"""
import sys, os
import numpy as np
from PIL import Image
im = np.zeros((128, 128, 3), np.float32)
rng = np.random.default_rng(3)
cols = [[(0.70, 0.12, 0.12), (0.62, 0.10, 0.10), (0.92, 0.92, 0.90), (0.95, 0.95, 0.95)],
        [(0.36, 0.27, 0.19), (0.32, 0.24, 0.17), (0.10, 0.08, 0.07), (0.30, 0.22, 0.15)]]
for r, cs in enumerate(cols):
    for i, c in enumerate(cs):
        im[r * 64:(r + 1) * 64, i * 32:(i + 1) * 32] = c
im *= 1 + (rng.random((128, 128, 1)) - 0.5) * 0.06
Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(os.path.join(sys.argv[1], 'hat.png'))
print('PAINTED hat.png')
