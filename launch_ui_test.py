#!/usr/bin/env python3
"""Local-only UI launcher for interaction testing (no public share, no auto-browser)."""
import stella_core
from stella_ui_english import StellaEnglishUI

print("init: initializing Stella core (manager + dev + critic on MiniMax)...")
ok = stella_core.initialize_stella(use_template=True, use_mem0=False, enable_tool_creation=False)
print("init:", "OK" if ok else "FAILED")

ui = StellaEnglishUI()
ui.launch(
    server_name="127.0.0.1",
    server_port=7860,
    share=False,        # no flaky frpc public tunnel
    debug=False,
    inbrowser=False,    # headless-friendly
)
