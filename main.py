import os
import sys
import ctypes
import subprocess
from dotenv import load_dotenv

# --- CRITICAL FIX FOR FREE-THREADED PYTHON (python3.14t.exe) ---
# Pillow's C-extensions crash on 'python3.14t.exe'. This checks if we are running 
# the 't' variant and automatically relaunches the script using the standard 'python.exe'
if getattr(sys, "executable", None) and sys.executable.lower().endswith("t.exe"):
    std_python = os.path.join(os.path.dirname(sys.executable), "python.exe")
    if os.path.exists(std_python):
        subprocess.Popen([std_python] + sys.argv)
        sys.exit(0)

from ui import App

def configure_windows():
    """Optional: Makes GUI look sharper on Windows HDPI displays"""
    if os.name == 'nt':
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            pass

def main():
    # Load environment variables from .env file
    load_dotenv()
    
    # Configure High DPI settings for Windows
    configure_windows()
    
    # Initialize and run the application
    app = App()
    app.mainloop()

if __name__ == "__main__":
    main()
