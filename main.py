"""
Main entry point for AutoClick & Bot QT Automation Application
"""
import sys
import os

# Add src directory to sys.path
src_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), 'src'))
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

from autoclick_bot.ui.app import AutoClickBotApp

if __name__ == '__main__':
    AutoClickBotApp().run()
