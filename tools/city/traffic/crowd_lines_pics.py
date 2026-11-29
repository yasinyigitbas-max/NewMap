# The "lines" bench's pictures (native/tests/crowd_lines.cpp --pics=DIR): each scene's text file -> a PNG from straight
# above, 120 m across round the camera. Pavements grey (as wide as they are), crossings striped light; every person a
# dot with a tick the way he faces (walking: dark blue; standing: orange; in a group: the group's colour ring); the last
# minute of each person's way as a thin line (a straight line = he migrates past; a short loop = he lives here).
#   python3 -I tools/city/traffic/crowd_lines_pics.py DIR [OUT_DIR]
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

SIZE = 1000
SPAN = 120.0   # metres across


def render(path, out):
	cam = None
	segs, people, trails = [], [], []
	with open(path) as f:
		for ln in f:
			p = ln.split()
			if not p:
				continue
			if p[0] == "C":
				cam = (float(p[1]), float(p[2]), float(p[3]), float(p[4]), int(p[5]), int(p[6]))
			elif p[0] == "S":
				xs = [float(v) for v in p[3:]]
				segs.append((int(p[1]), float(p[2]), list(zip(xs[0::2], xs[1::2]))))
			elif p[0] == "P":
				people.append((float(p[1]), float(p[2]), float(p[3]), int(p[4]), int(p[5]), int(p[6])))
			elif p[0] == "T":
				xs = [float(v) for v in p[1:]]
				trails.append(list(zip(xs[0::2], xs[1::2])))
	cx, cz, fx, fz, scene, logic = cam
	sc = SIZE / SPAN

	def to_px(x, z):   # north (-z) up, east (+x) right
		return ((x - cx) * sc + SIZE / 2, (z - cz) * sc + SIZE / 2)

	img = Image.new("RGB", (SIZE, SIZE), (236, 236, 230))
	d = ImageDraw.Draw(img)
	for kind, hw, pts in segs:
		q = [to_px(x, z) for x, z in pts]
		if len(q) < 2:
			continue
		d.line(q, fill=(200, 200, 205) if kind == 1 else (176, 176, 176), width=max(2, int(hw * 2 * sc)))
	for tr in trails:
		q = [to_px(x, z) for x, z in tr]
		if len(q) > 1:
			d.line(q, fill=(120, 150, 210), width=1)
	group_col = {}
	for x, z, yaw, moving, party, act in people:
		px, pz = to_px(x, z)
		if not (-20 < px < SIZE + 20 and -20 < pz < SIZE + 20):
			continue
		r = 0.21 * sc
		col = (30, 50, 150) if moving else (230, 120, 20)
		if party:
			if party not in group_col:
				h = (party * 2654435761) & 0xFFFFFF
				group_col[party] = (60 + (h & 0x7F), 60 + ((h >> 8) & 0x7F), 60 + ((h >> 16) & 0x7F))
			d.ellipse([px - r - 3, pz - r - 3, px + r + 3, pz + r + 3], outline=group_col[party], width=3)
		d.ellipse([px - r, pz - r, px + r, pz + r], fill=col)
		d.line([px, pz, px + math.sin(yaw) * r * 2.2, pz + math.cos(yaw) * r * 2.2], fill=(0, 0, 0), width=2)
	# the camera and its view (the screen's width, 50 m)
	ox, oz = to_px(cx, cz)
	a0 = math.atan2(fx, fz)
	for s in (-1, 1):
		a = a0 + s * math.radians(60)
		d.line([ox, oz, ox + math.sin(a) * 50 * sc, oz + math.cos(a) * 50 * sc], fill=(200, 40, 40), width=2)
	d.ellipse([ox - 6, oz - 6, ox + 6, oz + 6], fill=(200, 40, 40))
	names = ["stands", "walks", "drives", "stands on the promenade"]
	title = "%s logic (%s), the player %s; 120 m across" % ("OLD" if logic == 0 else "NEW", "goals 120-520 m" if logic == 0 else "local street life", names[scene])
	title2 = "blue = walking, orange = standing, a ring = a group; thin lines = each one's last minute; red = the camera's view"
	try:
		font = ImageFont.load_default(size=18)
	except TypeError:
		font = ImageFont.load_default()
	d.rectangle([0, 0, SIZE, 54], fill=(255, 255, 255))
	d.text((8, 4), title, fill=(0, 0, 0), font=font)
	d.text((8, 28), title2, fill=(60, 60, 60), font=font)
	img.save(out)


def main():
	src = sys.argv[1]
	dst = sys.argv[2] if len(sys.argv) > 2 else src
	os.makedirs(dst, exist_ok=True)
	for fn in sorted(os.listdir(src)):
		if fn.endswith(".txt"):
			render(os.path.join(src, fn), os.path.join(dst, fn[:-4] + ".png"))
			print("PICS", os.path.join(dst, fn[:-4] + ".png"))


if __name__ == "__main__":
	main()
