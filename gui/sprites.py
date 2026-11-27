import os
from PIL import Image, ImageTk

FRAME_SIZE = 256
N_FRAMES = 8
N_TILES = 6

ASSETS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets"))

JET_FILES = {
    "R": "jets/jet_right.png",
    "L": "jets/jet_left.png",
    "U": "jets/jet_up.png",
    "D": "jets/jet_down.png",
    "UR": "jets/jet_upright.png",
    "UL": "jets/jet_upleft.png",
}

FX_FILES = {
    "muzzle": "fx/fx_muzzle.png",
    "bullet": "fx/fx_bullet.png",
    "explosion": "fx/fx_explosion.png",
    "powerup": "fx/fx_powerup.png",
    "penalty": "fx/fx_penalty.png",
}

ANGLES = {"R": 0, "UR": 45, "U": 90, "UL": 135, "L": 180, "D": 270}


def _open(rel):
    return Image.open(os.path.join(ASSETS, rel)).convert("RGBA")


def load_strip(rel, size):
    sheet = _open(rel)
    frames = []
    for i in range(N_FRAMES):
        f = sheet.crop((i * FRAME_SIZE, 0, (i + 1) * FRAME_SIZE, FRAME_SIZE))
        frames.append(f.resize((size, size), Image.LANCZOS))
    return frames


def load_tiles(rel, size):
    sheet = _open(rel)
    tw = sheet.width // N_TILES
    tiles = []
    for i in range(N_TILES):
        t = sheet.crop((i * tw, 0, (i + 1) * tw, sheet.height))
        tiles.append(t.resize((size, size), Image.LANCZOS))
    return tiles


def rotate_frames(frames, theta):
    return [f.rotate(theta, resample=Image.BICUBIC) for f in frames]


def to_photo(frames):
    return [ImageTk.PhotoImage(f) for f in frames]


class SpriteBank:

    def __init__(self, cell):
        self.cell = cell
        self.J = int(cell * 1.45)
        self.aura_size = int(self.J * 1.6)

        self.jets = {d: to_photo(load_strip(p, self.J)) for d, p in JET_FILES.items()}
        self.muzzle_pil = load_strip(FX_FILES["muzzle"], int(self.J * 0.6))
        self.bullet_pil = load_strip(FX_FILES["bullet"], int(self.J * 0.5))
        self.explosion = to_photo(load_strip(FX_FILES["explosion"], int(self.J * 1.2)))
        self.powerup = to_photo(load_strip(FX_FILES["powerup"], self.aura_size))
        self.penalty = to_photo(load_strip(FX_FILES["penalty"], self.aura_size))

        self.tiles = to_photo(load_tiles("tiles/tileset.png", cell))
        self.flag_start = to_photo(load_strip("tiles/flag_start.png", cell))
        self.flag_end = to_photo(load_strip("tiles/flag_end.png", cell))

        self._cache = {}

    def muzzle(self, theta):
        key = ("m", theta)
        if key not in self._cache:
            self._cache[key] = to_photo(rotate_frames(self.muzzle_pil, theta))
        return self._cache[key]

    def bullet(self, theta):
        key = ("b", theta)
        if key not in self._cache:
            self._cache[key] = to_photo(rotate_frames(self.bullet_pil, theta))
        return self._cache[key]