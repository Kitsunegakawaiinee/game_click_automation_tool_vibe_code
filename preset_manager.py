import json
import os

PRESETS_FILE = "presets.json"

# Behavior Function IDs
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

DEFAULT_PRESETS = {
    "Default (Receive Event)": {
        "cooldown": 10,
        "steps": [
            {"x": 286, "y": 1053, "behavior": BEHAVIOR_CLICK, "delay": 2.0, "auto_click_count": 1},
            {"x": 1071, "y": 854, "behavior": BEHAVIOR_CLICK, "delay": 2.0, "auto_click_count": 1},
            {"x": 738, "y": 826, "behavior": BEHAVIOR_CLICK, "delay": 2.0, "auto_click_count": 1},
            {"x": 1107, "y": 795, "behavior": BEHAVIOR_CLICK, "delay": 2.0, "auto_click_count": 1},
            {"x": 964, "y": 716, "behavior": BEHAVIOR_CLICK, "delay": 2.0, "auto_click_count": 1},
            {"x": 941, "y": 922, "behavior": BEHAVIOR_CLICK, "delay": 2.0, "auto_click_count": 1},
            {"x": 692, "y": 980, "behavior": BEHAVIOR_CLICK, "delay": 2.0, "auto_click_count": 1},
            {"x": 1789, "y": 4, "behavior": BEHAVIOR_MOVE, "delay": 2.0, "auto_click_count": 1}
        ]
    },
    "Demo Auto-Click Sequence": {
        "cooldown": 5,
        "steps": [
            {"x": 500, "y": 500, "behavior": BEHAVIOR_MOVE, "delay": 1.0, "auto_click_count": 1},
            {"x": 500, "y": 500, "behavior": BEHAVIOR_AUTO_CLICK, "delay": 1.0, "auto_click_count": 10},
            {"x": 600, "y": 600, "behavior": BEHAVIOR_CLICK, "delay": 1.0, "auto_click_count": 1}
        ]
    }
}

class PresetManager:
    def __init__(self, filename=PRESETS_FILE):
        self.filename = filename
        self.presets = {}
        self.load_presets()

    def load_presets(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r', encoding='utf-8') as f:
                    self.presets = json.load(f)
                self._normalize_behavior_ids()
            except Exception as e:
                print(f"Error loading presets: {e}. Falling back to default.")
                self.presets = DEFAULT_PRESETS.copy()
        else:
            self.presets = DEFAULT_PRESETS.copy()
            self.save_presets()

    def _normalize_behavior_ids(self):
        """ Convert legacy string behavior names to integer behavior IDs """
        for preset in self.presets.values():
            for step in preset.get("steps", []):
                beh = step.get("behavior", BEHAVIOR_CLICK)
                if isinstance(beh, str):
                    step["behavior"] = BEHAVIOR_IDS.get(beh.lower(), BEHAVIOR_CLICK)

    def save_presets(self):
        try:
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(self.presets, f, indent=4)
        except Exception as e:
            print(f"Error saving presets: {e}")

    def get_preset_names(self):
        return list(self.presets.keys())

    def get_preset(self, name):
        return self.presets.get(name, {"cooldown": 5, "steps": []})

    def add_preset(self, name):
        if name and name not in self.presets:
            self.presets[name] = {"cooldown": 5, "steps": []}
            self.save_presets()
            return True
        return False

    def delete_preset(self, name):
        if name in self.presets:
            del self.presets[name]
            self.save_presets()
            return True
        return False

    def update_cooldown(self, preset_name, cooldown):
        if preset_name in self.presets:
            self.presets[preset_name]["cooldown"] = max(0, cooldown)
            self.save_presets()

    def add_step(self, preset_name, x, y, behavior=BEHAVIOR_CLICK, delay=1.0, auto_click_count=1):
        if preset_name in self.presets:
            beh_id = BEHAVIOR_IDS.get(behavior, BEHAVIOR_CLICK) if isinstance(behavior, (str, int)) else BEHAVIOR_CLICK
            step = {
                "x": int(x),
                "y": int(y),
                "behavior": beh_id,
                "delay": max(0.01, float(delay)),
                "auto_click_count": max(1, int(auto_click_count))
            }
            self.presets[preset_name]["steps"].append(step)
            self.save_presets()

    def remove_step(self, preset_name, index):
        if preset_name in self.presets and 0 <= index < len(self.presets[preset_name]["steps"]):
            self.presets[preset_name]["steps"].pop(index)
            self.save_presets()
            return True
        return False

    def move_step(self, preset_name, index, direction):
        """ direction: -1 for UP, 1 for DOWN """
        if preset_name in self.presets:
            steps = self.presets[preset_name]["steps"]
            target = index + direction
            if 0 <= index < len(steps) and 0 <= target < len(steps):
                steps[index], steps[target] = steps[target], steps[index]
                self.save_presets()
                return True
        return False

    def update_step(self, preset_name, index, x, y, behavior, delay, auto_click_count):
        if preset_name in self.presets and 0 <= index < len(self.presets[preset_name]["steps"]):
            beh_id = BEHAVIOR_IDS.get(behavior, BEHAVIOR_CLICK) if isinstance(behavior, (str, int)) else BEHAVIOR_CLICK
            self.presets[preset_name]["steps"][index] = {
                "x": int(x),
                "y": int(y),
                "behavior": beh_id,
                "delay": max(0.01, float(delay)),
                "auto_click_count": max(1, int(auto_click_count))
            }
            self.save_presets()
            return True
        return False
