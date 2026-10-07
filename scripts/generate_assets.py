#!/usr/bin/env python3
"""
SeedSafe Brand Asset Generator
Generates clean SVG and high-resolution PNG brand logos and banners.
"""
import os
import math
from PIL import Image, ImageDraw, ImageFont

ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="100%" height="100%">
  <defs>
    <!-- Gradients -->
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0F172A" />
      <stop offset="50%" stop-color="#111827" />
      <stop offset="100%" stop-color="#050B14" />
    </linearGradient>

    <linearGradient id="shieldBorder" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#10B981" />
      <stop offset="50%" stop-color="#06B6D4" />
      <stop offset="100%" stop-color="#3B82F6" />
    </linearGradient>

    <linearGradient id="leafGradLeft" x1="0%" y1="100%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#059669" />
      <stop offset="100%" stop-color="#10B981" />
    </linearGradient>

    <linearGradient id="leafGradRight" x1="0%" y1="100%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0D9488" />
      <stop offset="100%" stop-color="#06B6D4" />
    </linearGradient>

    <linearGradient id="dialGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#1E293B" />
      <stop offset="100%" stop-color="#0F172A" />
    </linearGradient>

    <radialGradient id="glowGrad" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#10B981" stop-opacity="0.25" />
      <stop offset="70%" stop-color="#06B6D4" stop-opacity="0.05" />
      <stop offset="100%" stop-color="#06B6D4" stop-opacity="0" />
    </radialGradient>

    <!-- Filters -->
    <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="12" result="blur" />
      <feComposite in="SourceGraphic" in2="blur" operator="over" />
    </filter>
  </defs>

  <!-- Ambient Glow -->
  <circle cx="256" cy="256" r="230" fill="url(#glowGrad)" />

  <!-- Shield Base Background -->
  <path d="M 256,36 
           C 360,36 436,80 436,192 
           C 436,328 340,432 256,476 
           C 172,432 76,328 76,192 
           C 76,80 152,36 256,36 Z" 
        fill="url(#bgGrad)" 
        stroke="url(#shieldBorder)" 
        stroke-width="8" 
        stroke-linejoin="round" />

  <!-- Inner Vault Ring / Dial -->
  <circle cx="256" cy="256" r="148" fill="url(#dialGrad)" stroke="#334155" stroke-width="4" stroke-dasharray="6 8" />
  <circle cx="256" cy="256" r="126" fill="none" stroke="#1E293B" stroke-width="3" />

  <!-- Dial Tick Accents -->
  <g stroke="#06B6D4" stroke-width="4" stroke-linecap="round" opacity="0.8">
    <line x1="256" y1="116" x2="256" y2="128" />
    <line x1="256" y1="384" x2="256" y2="396" />
    <line x1="116" y1="256" x2="128" y2="256" />
    <line x1="384" y1="256" x2="396" y2="256" />
    <line x1="157" y1="157" x2="166" y2="166" />
    <line x1="355" y1="157" x2="346" y2="166" />
    <line x1="157" y1="355" x2="166" y2="346" />
    <line x1="355" y1="355" x2="346" y2="346" />
  </g>

  <!-- Cryptographic Circuit Traces -->
  <path d="M 200,290 L 160,290 L 140,310" fill="none" stroke="#10B981" stroke-width="3" stroke-linecap="round" opacity="0.6"/>
  <circle cx="140" cy="310" r="4" fill="#10B981" />
  
  <path d="M 312,290 L 352,290 L 372,310" fill="none" stroke="#06B6D4" stroke-width="3" stroke-linecap="round" opacity="0.6"/>
  <circle cx="372" cy="310" r="4" fill="#06B6D4" />

  <!-- Central Vault Lock Base -->
  <circle cx="256" cy="285" r="44" fill="#0B132B" stroke="url(#shieldBorder)" stroke-width="4" />
  <!-- Keyhole Cutout -->
  <path d="M 256,268 
           C 250,268 246,273 246,278 
           C 246,282 249,286 252,287 
           L 250,302 
           L 262,302 
           L 260,287 
           C 263,286 266,282 266,278 
           C 266,273 262,268 256,268 Z" 
        fill="#10B981" />

  <!-- Cryptographic Seed Sprout (Twin Leaves) -->
  <!-- Left Sprout Leaf -->
  <path d="M 256,252 
           C 240,210 200,185 174,188 
           C 168,214 186,254 236,264 
           Z" 
        fill="url(#leafGradLeft)" 
        filter="url(#glow)" />
  
  <!-- Right Sprout Leaf -->
  <path d="M 256,242 
           C 276,190 326,160 354,166 
           C 358,198 334,242 274,256 
           Z" 
        fill="url(#leafGradRight)" 
        filter="url(#glow)" />

  <!-- Central Sprout Stem / Digital Line -->
  <path d="M 256,260 
           C 256,215 264,175 270,140" 
        fill="none" 
        stroke="#A7F3D0" 
        stroke-width="5" 
        stroke-linecap="round" />

  <circle cx="270" cy="140" r="6" fill="#34D399" filter="url(#glow)" />
</svg>
"""

BANNER_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 400" width="100%" height="100%">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#080D1A" />
      <stop offset="50%" stop-color="#0F172A" />
      <stop offset="100%" stop-color="#050B14" />
    </linearGradient>

    <linearGradient id="shieldBorder" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#10B981" />
      <stop offset="50%" stop-color="#06B6D4" />
      <stop offset="100%" stop-color="#3B82F6" />
    </linearGradient>

    <linearGradient id="accentText" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#10B981" />
      <stop offset="100%" stop-color="#06B6D4" />
    </linearGradient>

    <radialGradient id="bannerGlow" cx="20%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#10B981" stop-opacity="0.18" />
      <stop offset="60%" stop-color="#06B6D4" stop-opacity="0.05" />
      <stop offset="100%" stop-color="#06B6D4" stop-opacity="0" />
    </radialGradient>
  </defs>

  <!-- Background -->
  <rect width="1200" height="400" fill="url(#bgGrad)" rx="16" />
  <circle cx="240" cy="200" r="220" fill="url(#bannerGlow)" />

  <!-- Border Frame -->
  <rect x="2" y="2" width="1196" height="396" fill="none" stroke="#1E293B" stroke-width="2" rx="16" />

  <!-- Mini Logo Embedded Left -->
  <g transform="translate(100, 60) scale(0.55)">
    <!-- Shield Base -->
    <path d="M 256,36 C 360,36 436,80 436,192 C 436,328 340,432 256,476 C 172,432 76,328 76,192 C 76,80 152,36 256,36 Z" 
          fill="#111827" stroke="url(#shieldBorder)" stroke-width="12" />
    <!-- Vault Dial -->
    <circle cx="256" cy="256" r="148" fill="#0F172A" stroke="#334155" stroke-width="6" stroke-dasharray="10 12" />
    <!-- Lock Base -->
    <circle cx="256" cy="285" r="44" fill="#0B132B" stroke="url(#shieldBorder)" stroke-width="6" />
    <path d="M 256,268 C 250,268 246,273 246,278 C 246,282 249,286 252,287 L 250,302 L 262,302 L 260,287 C 263,286 266,282 266,278 C 266,273 262,268 256,268 Z" fill="#10B981" />
    <!-- Leaves -->
    <path d="M 256,252 C 240,210 200,185 174,188 C 168,214 186,254 236,264 Z" fill="#10B981" />
    <path d="M 256,242 C 276,190 326,160 354,166 C 358,198 334,242 274,256 Z" fill="#06B6D4" />
    <path d="M 256,260 C 256,215 264,175 270,140" fill="none" stroke="#A7F3D0" stroke-width="8" stroke-linecap="round" />
    <circle cx="270" cy="140" r="10" fill="#34D399" />
  </g>

  <!-- Typography Right -->
  <g transform="translate(420, 150)">
    <!-- Brand Title -->
    <text x="0" y="30" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-size="82" font-weight="900" fill="#FFFFFF" letter-spacing="-1">Seed<tspan fill="url(#accentText)">Safe</tspan></text>
    
    <!-- Tagline -->
    <text x="4" y="85" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-size="24" font-weight="600" fill="#94A3B8" letter-spacing="1">Air-Gapped BIP-39 Cryptographic Vault</text>
    
    <!-- Security Badges -->
    <g transform="translate(4, 120)">
      <!-- Badge 1: Offline -->
      <rect x="0" y="0" width="116" height="32" rx="16" fill="#132E27" stroke="#059669" stroke-width="1.5" />
      <text x="58" y="21" font-family="sans-serif" font-size="13" font-weight="bold" fill="#34D399" text-anchor="middle">OFFLINE</text>

      <!-- Badge 2: Argon2id -->
      <rect x="126" y="0" width="138" height="32" rx="16" fill="#152638" stroke="#0284C7" stroke-width="1.5" />
      <text x="195" y="21" font-family="sans-serif" font-size="13" font-weight="bold" fill="#38BDF8" text-anchor="middle">ARGON2ID</text>

      <!-- Badge 3: AES-256-GCM -->
      <rect x="274" y="0" width="160" height="32" rx="16" fill="#1E1B4B" stroke="#6366F1" stroke-width="1.5" />
      <text x="354" y="21" font-family="sans-serif" font-size="13" font-weight="bold" fill="#818CF8" text-anchor="middle">AES-256-GCM</text>

      <!-- Badge 4: .xxxx -->
      <rect x="444" y="0" width="112" height="32" rx="16" fill="#1F2937" stroke="#4B5563" stroke-width="1.5" />
      <text x="500" y="21" font-family="sans-serif" font-size="13" font-weight="bold" fill="#E5E7EB" text-anchor="middle">.XXXX FORMAT</text>
    </g>
  </g>
</svg>
"""

def generate_png_logo():
    """Renders a crisp 512x512 PNG logo using Pillow supersampling."""
    # Render at 1024x1024 and scale down for smooth anti-aliased edges
    scale = 2
    size = 512 * scale
    center = size // 2
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Ambient radial glow
    for r in range(480 * scale, 200 * scale, -20):
        alpha = int(25 * (1.0 - (r - 200 * scale) / (280 * scale)))
        draw.ellipse([center - r, center - r, center + r, center + r], fill=(16, 185, 129, alpha))

    # Shield polygon points (supersampled)
    shield_pts = [
        (256 * scale, 40 * scale),
        (430 * scale, 120 * scale),
        (430 * scale, 240 * scale),
        (360 * scale, 370 * scale),
        (256 * scale, 470 * scale),
        (152 * scale, 370 * scale),
        (82 * scale, 240 * scale),
        (82 * scale, 120 * scale),
    ]

    # Outer border
    draw.polygon(shield_pts, fill=(17, 24, 39, 255), outline=(16, 185, 129, 255), width=10 * scale)

    # Inner vault circle
    r_vault = 145 * scale
    draw.ellipse([center - r_vault, center - r_vault, center + r_vault, center + r_vault],
                 fill=(15, 23, 42, 255), outline=(51, 65, 85, 255), width=5 * scale)

    # Dials / Ticks
    for angle_deg in range(0, 360, 45):
        rad = math.radians(angle_deg)
        x1 = center + int((r_vault - 12 * scale) * math.cos(rad))
        y1 = center + int((r_vault - 12 * scale) * math.sin(rad))
        x2 = center + int((r_vault - 24 * scale) * math.cos(rad))
        y2 = center + int((r_vault - 24 * scale) * math.sin(rad))
        draw.line([(x1, y1), (x2, y2)], fill=(6, 182, 212, 230), width=4 * scale)

    # Central lock cylinder
    r_core = 48 * scale
    y_core = center + 30 * scale
    draw.ellipse([center - r_core, y_core - r_core, center + r_core, y_core + r_core],
                 fill=(11, 19, 43, 255), outline=(6, 182, 212, 255), width=6 * scale)

    # Keyhole
    draw.ellipse([center - 12 * scale, y_core - 22 * scale, center + 12 * scale, y_core + 2 * scale],
                 fill=(16, 185, 129, 255))
    draw.polygon([
        (center - 8 * scale, y_core - 8 * scale),
        (center + 8 * scale, y_core - 8 * scale),
        (center + 14 * scale, y_core + 22 * scale),
        (center - 14 * scale, y_core + 22 * scale),
    ], fill=(16, 185, 129, 255))

    # Dual sprout leaves (geometric curves)
    # Left leaf
    left_leaf = [
        (center, y_core - 20 * scale),
        (center - 30 * scale, y_core - 60 * scale),
        (center - 80 * scale, y_core - 85 * scale),
        (center - 100 * scale, y_core - 110 * scale),
        (center - 60 * scale, y_core - 130 * scale),
        (center - 20 * scale, y_core - 90 * scale),
        (center, y_core - 40 * scale),
    ]
    draw.polygon(left_leaf, fill=(16, 185, 129, 255))

    # Right leaf
    right_leaf = [
        (center, y_core - 35 * scale),
        (center + 35 * scale, y_core - 80 * scale),
        (center + 85 * scale, y_core - 110 * scale),
        (center + 110 * scale, y_core - 140 * scale),
        (center + 70 * scale, y_core - 160 * scale),
        (center + 20 * scale, y_core - 110 * scale),
        (center, y_core - 55 * scale),
    ]
    draw.polygon(right_leaf, fill=(6, 182, 212, 255))

    # Sprout stem line
    draw.line([(center, y_core - 10 * scale), (center + 15 * scale, y_core - 150 * scale)],
              fill=(167, 243, 208, 255), width=6 * scale)
    draw.ellipse([center + 8 * scale, y_core - 160 * scale, center + 24 * scale, y_core - 144 * scale],
                 fill=(52, 211, 153, 255))

    # Downsample for pristine anti-aliasing
    final_512 = img.resize((512, 512), Image.Resampling.LANCZOS)
    final_512.save(os.path.join(ASSETS_DIR, "logo.png"))

    final_128 = img.resize((128, 128), Image.Resampling.LANCZOS)
    final_128.save(os.path.join(ASSETS_DIR, "logo_128.png"))

    final_64 = img.resize((64, 64), Image.Resampling.LANCZOS)
    final_64.save(os.path.join(ASSETS_DIR, "logo_64.png"))
    final_64.save(os.path.join(ASSETS_DIR, "icon.png"))
    print("Generated PNG assets (512, 128, 64)")


def generate_png_banner():
    """Generates banner PNG for README display."""
    banner = Image.new("RGBA", (1200, 400), (15, 23, 42, 255))
    draw = ImageDraw.Draw(banner)
    
    # Outer stroke
    draw.rounded_rectangle([2, 2, 1198, 398], radius=16, outline=(30, 41, 59, 255), width=2)
    
    # Load 512 logo and paste on left
    logo = Image.open(os.path.join(ASSETS_DIR, "logo.png")).resize((280, 280), Image.Resampling.LANCZOS)
    banner.paste(logo, (70, 60), logo)

    # Draw text fallback if fonts not found
    try:
        font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 64)
        font_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
        font_badge = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13)
    except Exception:
        font_large = ImageFont.load_default()
        font_sub = ImageFont.load_default()
        font_badge = ImageFont.load_default()

    draw.text((380, 95), "Seed", fill=(255, 255, 255, 255), font=font_large)
    draw.text((545, 95), "Safe", fill=(16, 185, 129, 255), font=font_large)
    draw.text((385, 175), "Air-Gapped BIP-39 Cryptographic Vault", fill=(148, 163, 184, 255), font=font_sub)

    # Badges
    badges = [
        ("OFFLINE", (19, 46, 39), (5, 150, 105), (52, 211, 153)),
        ("ARGON2ID", (21, 38, 56), (2, 132, 199), (56, 189, 248)),
        ("AES-256-GCM", (30, 27, 75), (99, 102, 241), (129, 140, 248)),
        (".XXXX FORMAT", (31, 41, 55), (75, 85, 99), (229, 231, 235)),
    ]
    cur_x = 385
    for text, bg_col, stroke_col, txt_col in badges:
        bw = 120 if len(text) <= 8 else 145
        draw.rounded_rectangle([cur_x, 225, cur_x + bw, 257], radius=16, fill=bg_col, outline=stroke_col, width=1)
        draw.text((cur_x + 16, 234), text, fill=txt_col, font=font_badge)
        cur_x += bw + 12

    banner.save(os.path.join(ASSETS_DIR, "logo_banner.png"))
    print("Generated logo_banner.png")


def main():
    with open(os.path.join(ASSETS_DIR, "logo.svg"), "w", encoding="utf-8") as f:
        f.write(LOGO_SVG.strip())

    with open(os.path.join(ASSETS_DIR, "logo_banner.svg"), "w", encoding="utf-8") as f:
        f.write(BANNER_SVG.strip())

    print("Generated SVG assets (logo.svg, logo_banner.svg)")

    generate_png_logo()
    generate_png_banner()
    print("All assets successfully generated!")

if __name__ == "__main__":
    main()
