"""
Constants and definitions for AutoClick & Bot QT Automation
"""

# Step Behavior Function IDs
BEHAVIOR_MOVE = 1
BEHAVIOR_CLICK = 2
BEHAVIOR_AUTO_CLICK = 3

BEHAVIOR_NAMES = {
    BEHAVIOR_MOVE: "move",
    BEHAVIOR_CLICK: "click",
    BEHAVIOR_AUTO_CLICK: "auto_click"
}

BEHAVIOR_IDS = {
    "move": BEHAVIOR_MOVE,
    "click": BEHAVIOR_CLICK,
    "auto_click": BEHAVIOR_AUTO_CLICK,
    1: BEHAVIOR_MOVE,
    2: BEHAVIOR_CLICK,
    3: BEHAVIOR_AUTO_CLICK
}

# Windows Virtual Key Codes (VK) for language-independent keyboard listening
VK_CODES_END = [35, 0x23]              # VK_END
VK_CODES_ESC = [27, 0x1B]              # VK_ESCAPE
VK_CODES_KEY_1 = [49, 0x31]            # VK_1 (main row only)
VK_CODES_NUMPAD_1 = [97, 0x61]         # VK_NUMPAD1 (explicitly ignored)
VK_CODES_KEY_2_SLASH = [50, 98, 191, 111, 0x32, 0x62, 0xBF, 0x6F] # VK_2, VK_NUMPAD2, VK_OEM_2, VK_DIVIDE
VK_CODES_KEY_C = [67, 0x43]            # VK_C
VK_CODES_KEY_S = [83, 0x53]            # VK_S