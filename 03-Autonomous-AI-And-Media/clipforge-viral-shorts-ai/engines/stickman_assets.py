import os
from pathlib import Path
from core.config import settings
from core.logger import logger

STICKMAN_SVGS = {
    "idle": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 400" width="300" height="400">
  <!-- Idle Mascot -->
  <circle cx="150" cy="80" r="45" stroke="#FFFFFF" stroke-width="8" fill="#1E293B" />
  <!-- Eyes -->
  <circle cx="135" cy="75" r="5" fill="#38BDF8" />
  <circle cx="165" cy="75" r="5" fill="#38BDF8" />
  <!-- Gentle Smile -->
  <path d="M 135 95 Q 150 108 165 95" stroke="#38BDF8" stroke-width="4" fill="none" stroke-linecap="round" />
  <!-- Spine -->
  <line x1="150" y1="125" x2="150" y2="250" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
  <!-- Arms relaxed -->
  <line x1="150" y1="150" x2="105" y2="210" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
  <line x1="150" y1="150" x2="195" y2="210" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
  <!-- Legs relaxed -->
  <line x1="150" y1="250" x2="115" y2="360" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
  <line x1="150" y1="250" x2="185" y2="360" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
</svg>""",

    "talking": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 400" width="300" height="400">
  <!-- Talking Mascot -->
  <circle cx="150" cy="80" r="45" stroke="#FFFFFF" stroke-width="8" fill="#1E293B" />
  <!-- Eyes Animated -->
  <circle cx="135" cy="72" r="6" fill="#38BDF8" />
  <circle cx="165" cy="72" r="6" fill="#38BDF8" />
  <!-- Open Mouth -->
  <ellipse cx="150" cy="98" rx="14" ry="10" fill="#EF4444" stroke="#FFFFFF" stroke-width="3" />
  <!-- Spine -->
  <line x1="150" y1="125" x2="150" y2="250" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
  <!-- Left arm expressive -->
  <path d="M 150 150 L 110 180 L 80 155" stroke="#FFFFFF" stroke-width="8" fill="none" stroke-linecap="round" />
  <!-- Right arm relaxed -->
  <line x1="150" y1="150" x2="195" y2="215" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
  <!-- Legs -->
  <line x1="150" y1="250" x2="115" y2="360" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
  <line x1="150" y1="250" x2="185" y2="360" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
</svg>""",

    "pointing": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 400" width="300" height="400">
  <!-- Pointing Mascot -->
  <circle cx="150" cy="80" r="45" stroke="#FFFFFF" stroke-width="8" fill="#1E293B" />
  <!-- Focused Eyes looking left -->
  <circle cx="130" cy="75" r="6" fill="#F59E0B" />
  <circle cx="160" cy="75" r="6" fill="#F59E0B" />
  <path d="M 135 95 Q 150 102 165 95" stroke="#F59E0B" stroke-width="4" fill="none" stroke-linecap="round" />
  <!-- Spine -->
  <line x1="150" y1="125" x2="150" y2="250" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
  <!-- Left arm pointing decisively outward -->
  <path d="M 150 155 L 80 145 L 35 140" stroke="#38BDF8" stroke-width="10" fill="none" stroke-linecap="round" />
  <polygon points="30,140 45,130 45,150" fill="#38BDF8" />
  <!-- Right hand on hip -->
  <path d="M 150 155 L 195 180 L 175 220" stroke="#FFFFFF" stroke-width="8" fill="none" stroke-linecap="round" />
  <!-- Legs -->
  <line x1="150" y1="250" x2="110" y2="360" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
  <line x1="150" y1="250" x2="190" y2="360" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
</svg>""",

    "surprised": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 400" width="300" height="400">
  <!-- Surprised Mascot -->
  <circle cx="150" cy="75" r="48" stroke="#FFFFFF" stroke-width="8" fill="#1E293B" />
  <!-- Big wide eyes -->
  <circle cx="130" cy="68" r="9" fill="#FFFFFF" />
  <circle cx="130" cy="68" r="4" fill="#000000" />
  <circle cx="170" cy="68" r="9" fill="#FFFFFF" />
  <circle cx="170" cy="68" r="4" fill="#000000" />
  <!-- O-shaped mouth -->
  <circle cx="150" cy="98" r="12" fill="#EF4444" stroke="#FFFFFF" stroke-width="4" />
  <!-- Exclamation markers -->
  <path d="M 115 20 L 120 40 M 185 20 L 180 40" stroke="#FBBF24" stroke-width="5" stroke-linecap="round" />
  <!-- Spine -->
  <line x1="150" y1="123" x2="150" y2="250" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
  <!-- Hands on cheeks / head in shock -->
  <path d="M 150 160 L 105 130 L 115 90" stroke="#FFFFFF" stroke-width="8" fill="none" stroke-linecap="round" />
  <path d="M 150 160 L 195 130 L 185 90" stroke="#FFFFFF" stroke-width="8" fill="none" stroke-linecap="round" />
  <!-- Legs slightly bent -->
  <path d="M 150 250 L 120 305 L 110 360" stroke="#FFFFFF" stroke-width="8" fill="none" stroke-linecap="round" />
  <path d="M 150 250 L 180 305 L 190 360" stroke="#FFFFFF" stroke-width="8" fill="none" stroke-linecap="round" />
</svg>""",

    "laughing": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 400" width="300" height="400">
  <!-- Laughing Mascot -->
  <circle cx="150" cy="80" r="45" stroke="#FFFFFF" stroke-width="8" fill="#1E293B" />
  <!-- Happy closed squinting eyes -->
  <path d="M 125 75 Q 135 65 145 75" stroke="#38BDF8" stroke-width="5" fill="none" stroke-linecap="round" />
  <path d="M 155 75 Q 165 65 175 75" stroke="#38BDF8" stroke-width="5" fill="none" stroke-linecap="round" />
  <!-- Huge open laughing smile -->
  <path d="M 130 92 Q 150 120 170 92 Z" fill="#EF4444" stroke="#FFFFFF" stroke-width="4" />
  <!-- Spine tilted back -->
  <line x1="150" y1="125" x2="145" y2="250" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
  <!-- Hands holding stomach -->
  <path d="M 148 160 L 110 195 L 140 215" stroke="#FFFFFF" stroke-width="8" fill="none" stroke-linecap="round" />
  <path d="M 148 160 L 185 195 L 155 215" stroke="#FFFFFF" stroke-width="8" fill="none" stroke-linecap="round" />
  <!-- Legs kicking in laughter -->
  <line x1="145" y1="250" x2="105" y2="355" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
  <line x1="145" y1="250" x2="195" y2="345" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
</svg>""",

    "thinking": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 400" width="300" height="400">
  <!-- Thinking Mascot -->
  <circle cx="150" cy="80" r="45" stroke="#FFFFFF" stroke-width="8" fill="#1E293B" />
  <!-- Eyes looking upward -->
  <circle cx="135" cy="65" r="5" fill="#A855F7" />
  <circle cx="165" cy="65" r="5" fill="#A855F7" />
  <!-- Thoughtful squiggle mouth -->
  <path d="M 135 98 Q 145 92 155 98 Q 165 104 170 98" stroke="#A855F7" stroke-width="4" fill="none" stroke-linecap="round" />
  <!-- Thought bubble -->
  <circle cx="210" cy="40" r="8" fill="#A855F7" opacity="0.8" />
  <circle cx="230" cy="25" r="14" fill="#A855F7" opacity="0.8" />
  <text x="225" y="30" font-size="16" fill="#FFFFFF" font-family="sans-serif">?</text>
  <!-- Spine -->
  <line x1="150" y1="125" x2="150" y2="250" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
  <!-- Right hand on chin -->
  <path d="M 150 160 L 190 180 L 170 115" stroke="#FFFFFF" stroke-width="8" fill="none" stroke-linecap="round" />
  <!-- Left arm crossed -->
  <line x1="150" y1="160" x2="105" y2="210" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
  <!-- Legs -->
  <line x1="150" y1="250" x2="120" y2="360" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
  <line x1="150" y1="250" x2="180" y2="360" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
</svg>""",

    "explaining": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 400" width="300" height="400">
  <!-- Explaining Mascot -->
  <circle cx="150" cy="80" r="45" stroke="#FFFFFF" stroke-width="8" fill="#1E293B" />
  <circle cx="135" cy="74" r="5" fill="#10B981" />
  <circle cx="165" cy="74" r="5" fill="#10B981" />
  <path d="M 138 96 Q 150 106 162 96" stroke="#10B981" stroke-width="4" fill="none" stroke-linecap="round" />
  <!-- Spine -->
  <line x1="150" y1="125" x2="150" y2="250" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
  <!-- Both hands open and gesturing outwards -->
  <path d="M 150 155 L 100 175 L 60 160" stroke="#FFFFFF" stroke-width="8" fill="none" stroke-linecap="round" />
  <circle cx="55" cy="158" r="6" fill="#10B981" />
  <path d="M 150 155 L 200 175 L 240 160" stroke="#FFFFFF" stroke-width="8" fill="none" stroke-linecap="round" />
  <circle cx="245" cy="158" r="6" fill="#10B981" />
  <!-- Legs stance confident -->
  <line x1="150" y1="250" x2="110" y2="360" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
  <line x1="150" y1="250" x2="190" y2="360" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
</svg>""",

    "warning": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 400" width="300" height="400">
  <!-- Warning Mascot -->
  <circle cx="150" cy="80" r="45" stroke="#F59E0B" stroke-width="8" fill="#1E293B" />
  <!-- Alert eyes -->
  <circle cx="135" cy="74" r="6" fill="#EF4444" />
  <circle cx="165" cy="74" r="6" fill="#EF4444" />
  <line x1="135" y1="96" x2="165" y2="96" stroke="#EF4444" stroke-width="4" stroke-linecap="round" />
  <!-- Warning sign badge held -->
  <polygon points="65,90 95,140 35,140" fill="#F59E0B" stroke="#FFFFFF" stroke-width="3" />
  <text x="61" y="132" font-size="20" font-weight="bold" fill="#000000">!</text>
  <!-- Spine -->
  <line x1="150" y1="125" x2="150" y2="250" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
  <!-- Left hand holding sign up -->
  <path d="M 150 155 L 100 160 L 65 140" stroke="#FFFFFF" stroke-width="8" fill="none" stroke-linecap="round" />
  <!-- Right hand stop gesture -->
  <path d="M 150 155 L 210 150 L 235 130" stroke="#FFFFFF" stroke-width="8" fill="none" stroke-linecap="round" />
  <!-- Legs braced -->
  <line x1="150" y1="250" x2="105" y2="360" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
  <line x1="150" y1="250" x2="195" y2="360" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
</svg>""",

    "celebrating": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 400" width="300" height="400">
  <!-- Celebrating Mascot -->
  <circle cx="150" cy="75" r="45" stroke="#FFFFFF" stroke-width="8" fill="#1E293B" />
  <!-- Star eyes -->
  <polygon points="135,68 138,76 146,76 140,81 142,89 135,84 128,89 130,81 124,76 132,76" fill="#F59E0B" />
  <polygon points="165,68 168,76 176,76 170,81 172,89 165,84 158,89 160,81 154,76 162,76" fill="#F59E0B" />
  <!-- Joyful open mouth -->
  <path d="M 135 95 Q 150 115 165 95 Z" fill="#10B981" stroke="#FFFFFF" stroke-width="3" />
  <!-- Confetti sparkles -->
  <circle cx="80" cy="50" r="5" fill="#EC4899" />
  <circle cx="220" cy="40" r="6" fill="#3B82F6" />
  <circle cx="240" cy="70" r="4" fill="#F59E0B" />
  <circle cx="60" cy="90" r="4" fill="#10B981" />
  <!-- Spine leaping -->
  <line x1="150" y1="120" x2="150" y2="240" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
  <!-- Both arms raised in V-victory -->
  <path d="M 150 145 L 90 90 L 70 50" stroke="#F59E0B" stroke-width="10" fill="none" stroke-linecap="round" />
  <path d="M 150 145 L 210 90 L 230 50" stroke="#F59E0B" stroke-width="10" fill="none" stroke-linecap="round" />
  <!-- Jumping legs -->
  <path d="M 150 240 L 115 290 L 95 340" stroke="#FFFFFF" stroke-width="8" fill="none" stroke-linecap="round" />
  <path d="M 150 240 L 185 290 L 205 340" stroke="#FFFFFF" stroke-width="8" fill="none" stroke-linecap="round" />
</svg>""",

    "waving": """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 400" width="300" height="400">
  <!-- Waving Mascot -->
  <circle cx="150" cy="80" r="45" stroke="#FFFFFF" stroke-width="8" fill="#1E293B" />
  <!-- Happy friendly eyes -->
  <circle cx="135" cy="74" r="6" fill="#38BDF8" />
  <circle cx="165" cy="74" r="6" fill="#38BDF8" />
  <path d="M 135 94 Q 150 110 165 94" stroke="#38BDF8" stroke-width="4" fill="none" stroke-linecap="round" />
  <!-- Spine -->
  <line x1="150" y1="125" x2="150" y2="250" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
  <!-- Left hand relaxed -->
  <line x1="150" y1="150" x2="100" y2="210" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
  <!-- Right arm raised and waving -->
  <path d="M 150 150 L 205 120 L 225 65" stroke="#38BDF8" stroke-width="10" fill="none" stroke-linecap="round" />
  <!-- Waving motion lines -->
  <path d="M 235 60 Q 245 70 235 80" stroke="#FFFFFF" stroke-width="3" fill="none" />
  <path d="M 245 55 Q 255 70 245 85" stroke="#FFFFFF" stroke-width="3" fill="none" />
  <!-- Legs -->
  <line x1="150" y1="250" x2="115" y2="360" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
  <line x1="150" y1="250" x2="185" y2="360" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" />
</svg>"""
}

def generate_stickman_assets():
    """Write all 10 original SVG vector assets into assets/stickman directory."""
    target_dir = settings.STICKMAN_ASSETS_DIR
    target_dir.mkdir(parents=True, exist_ok=True)

    for state, svg_content in STICKMAN_SVGS.items():
        file_path = target_dir / f"{state}.svg"
        file_path.write_text(svg_content.strip(), encoding="utf-8")
    
    logger.info(f"Generated 10 Stickman SVG character assets in {target_dir}")

if __name__ == "__main__":
    generate_stickman_assets()
