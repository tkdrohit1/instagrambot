import traceback
import sys

# Ensure UTF-8 output even on Windows command prompt to avoid UnicodeEncodeErrors
sys.stdout.reconfigure(encoding='utf-8')

try:
    import main
    print("Imported main.py successfully!")
    print("Calling job(override_mode='infographic', is_dry_run=True)...")
    main.job(override_mode='infographic', is_dry_run=True)
except Exception as e:
    print("EXCEPTION CAUGHT AT TOP LEVEL:")
    traceback.print_exc()
