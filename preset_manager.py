"""
Root compatibility wrapper for preset_manager
Redirects imports to src.autoclick_bot.preset_manager
"""
import sys
import os

src_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), 'src'))
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

from autoclick_bot.constants import (
    BEHAVIOR_MOVE, BEHAVIOR_CLICK, BEHAVIOR_AUTO_CLICK,
    BEHAVIOR_NAMES, BEHAVIOR_IDS
)
from autoclick_bot.preset_manager import PresetManager, PRESETS_FILE, DEFAULT_PRESETS
