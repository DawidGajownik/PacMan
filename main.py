import os
import sys
import traceback

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from pacman.main import main

if __name__ == "__main__":
    main()
    try:
        main()
    except Exception:
        traceback.print_exc()
