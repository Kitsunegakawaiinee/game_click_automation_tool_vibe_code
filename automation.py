"""
Root compatibility wrapper for automation
Redirects imports to src.autoclick_bot.automation
"""
import sys
import os

src_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), 'src'))
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

from autoclick_bot.automation import AutomationController
