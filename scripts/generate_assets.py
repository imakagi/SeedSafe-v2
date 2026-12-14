#!/usr/bin/env python3
"""
SeedSafe Minecraft Monochrome Brand Asset Generator
Generates pixel-perfect Minecraft-style monochrome vault logos and banners.
Strictly monochrome, zero colors, authentic Minecraft pixel aesthetic.
"""

import os
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(ROOT_DIR, "assets")
STATIC_IMG_DIR = os.path.join(ROOT_DIR, "seedvault", "static", "img")
os.makedirs(ASSETS_DIR, exist_ok=True)
os.makedirs(STATIC_IMG_DIR, exist_ok=True)

# 32x32 Minecraft Vault Chest pixel grid
CHEST_GRID = [
    "                                ",
    "   BBBBBBBBBBBBBBBBBBBBBBBBBB   ",
    "  BWWWWWWWWWWWWWWWWWWWWWWWWWWWB ",
    " BWWWWWWWWWWWWWWWWWWWWWWWWWWWWWB",
    " BWGGGGGGGGGGGGDDDDGGGGGGGGGGGDB",
    " BWGGMMMMGGGGGGDDDDGGGGGGMMMGGBB",
    " BWGMMMMMMGGGGGDDDDGGGGGMMMMMGGB",
    " BWGMMMMMMGGGGGDDDDGGGGGMMMMMGGB",
    " BWGGMMMMGGGGGGDDDDGGGGGGMMMGGBB",
    " BWGGGGGGGGGGGGDDDDGGGGGGGGGGGDB",
    " BWDDDDDDDDDDDDDDDDDDDDDDDDDDDDB",
    " BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB",
    " BWDDDDDDDDDDDDDDDDDDDDDDDDDDDDB",
    " BWGGGGGGGGGGGDDDDDDGGGGGGGGGGDB",
    " BWGGGGGGGGGGGILLLLIIGGGGGGGGGDB",
    " BWGGMMMMGGGGIILLLLIIIGGGMMMGGBB",
    " BWGMMMMMMGGGIILLLLIIIGGMMMMMGGB",
    " BWGMMMMMMGGGIILLKKIIIGGMMMMMGGB",
    " BWGGMMMMGGGGIILLKKIIIGGGMMMGGBB",
    " BWGGGGGGGGGGGILLLLIIGGGGGGGGGDB",
    " BWGGGGGGGGGGGIILLIIIGGGGGGGGGDB",
    " BWGGGGGGGGGGGGIIDIIGGGGGGGGGGDB",
    " BWGGGGGGGGGGGGIIIIIGGGGGGGGGGDB",
    " BWGGMMMMGGGGGGDDDDGGGGGGMMMGGBB",
    " BWGMMMMMMGGGGGDDDDGGGGGMMMMMGGB",
    " BWGMMMMMMGGGGGDDDDGGGGGMMMMMGGB",
    " BWGGMMMMGGGGGGDDDDGGGGGGMMMGGBB",
    " BWDDDDDDDDDDDDDDDDDDDDDDDDDDDDB",
    " BDDDDDDDDDDDDDDDDDDDDDDDDDDDDDB",
    "  BBBBBBBBBBBBBBBBBBBBBBBBBBBBB ",
    "   BBBBBBBBBBBBBBBBBBBBBBBBBB   ",
    "                                ",
]

COLOR_MAP = {
    " ": (0, 0, 0, 0),         # Transparent
    "B": (10, 10, 10, 255),     # Pitch black outer pixel border
    "W": (230, 230, 230, 255),  # Pure white highlight bevel
    "G": (90, 90, 90, 255),     # Iron / stone chest face
    "M": (135, 135, 135, 255),  # Chest plate highlight
    "D": (38, 38, 38, 255),     # Recessed seam shadow
    "I": (60, 60, 60, 255),     # Iron latch bracket
    "L": (245, 245, 245, 255),  # Silver iron lock latch
    "K": (0, 0, 0, 255),        # Keyhole
}

COLOR_HEX_MAP = {
    "B": "#0a0a0a",
    "W": "#e6e6e6",
    "G": "#5a5a5a",
    "M": "#878787",
    "D": "#262626",
    "I": "#3c3c3c",
    "L": "#f5f5f5",
    "K": "#000000",
}


def create_pixel_image(grid=CHEST_GRID, scale=1):
    """Creates a PIL RGBA image of the pixel grid scaled up cleanly."""
    height = len(grid)
    width = len(grid[0])
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    for y, row in enumerate(grid):
        for x, char in enumerate(row):
            img.putpixel((x, y), COLOR_MAP.get(char, (0, 0, 0, 0)))
    if scale > 1:
        img = img.resize((width * scale, height * scale), Image.NEAREST)
    return img


def create_pixel_svg(grid=CHEST_GRID):
    """Creates a resolution-independent SVG with crisp pixel rectangles."""
    width = len(grid[0])
    height = len(grid)
    rects = []
    for y, row in enumerate(grid):
        for x, char in enumerate(row):
            if char != " " and char in COLOR_HEX_MAP:
                color = COLOR_HEX_MAP[char]
                rects.append(f'  <rect x="{x}" y="{y}" width="1" height="1" fill="{color}" />')
    
    rect_str = "\n".join(rects)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" shape-rendering="crispEdges">
{rect_str}
</svg>"""
    return svg


def create_banner_svg():
    """Generates a Minecraft-style monochrome banner SVG."""
    chest_svg_rects = []
    for y, row in enumerate(CHEST_GRID):
        for x, char in enumerate(row):
            if char != " " and char in COLOR_HEX_MAP:
                color = COLOR_HEX_MAP[char]
                chest_svg_rects.append(f'    <rect x="{x * 8}" y="{y * 8}" width="8" height="8" fill="{color}" />')
    chest_str = "\n".join(chest_svg_rects)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 400" width="100%" height="100%" shape-rendering="crispEdges">
  <!-- Outer Frame -->
  <rect width="1200" height="400" fill="#141414" />
  <!-- Minecraft Bevel Border -->
  <rect x="0" y="0" width="1200" height="8" fill="#383838" />
  <rect x="0" y="0" width="8" height="400" fill="#383838" />
  <rect x="0" y="392" width="1200" height="8" fill="#080808" />
  <rect x="1192" y="0" width="8" height="400" fill="#080808" />

  <!-- Inner Inset Panel -->
  <rect x="24" y="24" width="1152" height="352" fill="#222222" />
  <rect x="24" y="24" width="1152" height="6" fill="#0c0c0c" />
  <rect x="24" y="24" width="6" height="352" fill="#0c0c0c" />
  <rect x="24" y="370" width="1152" height="6" fill="#444444" />
  <rect x="1170" y="24" width="6" height="352" fill="#444444" />

  <!-- Minecraft Chest Pixel Art -->
  <g transform="translate(68, 72)">
{chest_str}
  </g>

  <!-- Typography Right -->
  <g transform="translate(370, 100)">
    <!-- Brand Title -->
    <text x="0" y="60" font-family="'Press Start 2P', 'Courier New', monospace" font-size="54" font-weight="bold" fill="#FFFFFF" letter-spacing="2">SEEDSAFE</text>
    <text x="4" y="64" font-family="'Press Start 2P', 'Courier New', monospace" font-size="54" font-weight="bold" fill="#000000" letter-spacing="2" style="opacity: 0.6;">SEEDSAFE</text>

    <!-- Subtitle -->
    <text x="4" y="115" font-family="'Silkscreen', 'Courier New', monospace" font-size="20" fill="#AAAAAA" letter-spacing="1">BIP-39 AIR-GAPPED CRYPTOGRAPHIC VAULT</text>

    <!-- Badges -->
    <g transform="translate(4, 155)">
      <!-- Badge 1: OFFLINE -->
      <rect x="0" y="0" width="120" height="36" fill="#333333" stroke="#555555" stroke-width="3" />
      <text x="60" y="23" font-family="'Silkscreen', monospace" font-size="13" font-weight="bold" fill="#FFFFFF" text-anchor="middle">OFFLINE</text>

      <!-- Badge 2: ARGON2ID -->
      <rect x="135" y="0" width="140" height="36" fill="#333333" stroke="#555555" stroke-width="3" />
      <text x="205" y="23" font-family="'Silkscreen', monospace" font-size="13" font-weight="bold" fill="#FFFFFF" text-anchor="middle">ARGON2ID</text>

      <!-- Badge 3: AES-256-GCM -->
      <rect x="290" y="0" width="170" height="36" fill="#333333" stroke="#555555" stroke-width="3" />
      <text x="375" y="23" font-family="'Silkscreen', monospace" font-size="13" font-weight="bold" fill="#FFFFFF" text-anchor="middle">AES-256-GCM</text>

      <!-- Badge 4: .XXXX FORMAT -->
      <rect x="475" y="0" width="150" height="36" fill="#333333" stroke="#555555" stroke-width="3" />
      <text x="550" y="23" font-family="'Silkscreen', monospace" font-size="13" font-weight="bold" fill="#FFFFFF" text-anchor="middle">.XXXX FORMAT</text>
    </g>
  </g>
</svg>"""
    return svg


def main():
    print("[*] Generating Minecraft Monochrome Assets...")

    # 1. Base pixel image
    base_img = create_pixel_image(scale=1)
    img_512 = create_pixel_image(scale=16)  # 32 * 16 = 512
    img_128 = create_pixel_image(scale=4)   # 32 * 4 = 128
    img_64 = create_pixel_image(scale=2)    # 32 * 2 = 64

    # Save PNGs in assets/
    img_512.save(os.path.join(ASSETS_DIR, "logo.png"))
    img_128.save(os.path.join(ASSETS_DIR, "logo_128.png"))
    img_64.save(os.path.join(ASSETS_DIR, "logo_64.png"))
    img_64.save(os.path.join(ASSETS_DIR, "icon.png"))

    # Save PNGs in seedvault/static/img/
    img_64.save(os.path.join(STATIC_IMG_DIR, "logo_64.png"))
    img_64.save(os.path.join(STATIC_IMG_DIR, "icon.png"))

    # 2. SVGs
    logo_svg = create_pixel_svg()
    with open(os.path.join(ASSETS_DIR, "logo.svg"), "w") as f:
        f.write(logo_svg)
    with open(os.path.join(STATIC_IMG_DIR, "logo.svg"), "w") as f:
        f.write(logo_svg)

    banner_svg = create_banner_svg()
    with open(os.path.join(ASSETS_DIR, "logo_banner.svg"), "w") as f:
        f.write(banner_svg)

    # Render banner PNG
    banner_img = Image.new("RGBA", (1200, 400), (20, 20, 20, 255))
    draw = ImageDraw.Draw(banner_img)
    # Bevel
    draw.rectangle([0, 0, 1199, 7], fill=(56, 56, 56, 255))
    draw.rectangle([0, 0, 7, 399], fill=(56, 56, 56, 255))
    draw.rectangle([0, 392, 1199, 399], fill=(8, 8, 8, 255))
    draw.rectangle([1192, 0, 1199, 399], fill=(8, 8, 8, 255))
    # Inner panel
    draw.rectangle([24, 24, 1175, 375], fill=(34, 34, 34, 255))
    draw.rectangle([24, 24, 1175, 29], fill=(12, 12, 12, 255))
    draw.rectangle([24, 24, 29, 375], fill=(12, 12, 12, 255))
    draw.rectangle([24, 370, 1175, 375], fill=(68, 68, 68, 255))
    draw.rectangle([1170, 24, 1175, 375], fill=(68, 68, 68, 255))

    # Paste chest
    chest_banner = create_pixel_image(scale=8)  # 256x256
    banner_img.paste(chest_banner, (68, 72), mask=chest_banner)
    banner_img.save(os.path.join(ASSETS_DIR, "logo_banner.png"))

    print("[✓] All Minecraft monochrome assets successfully generated!")


if __name__ == "__main__":
    main()
