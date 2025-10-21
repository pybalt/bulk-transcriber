#!/usr/bin/env python3
# -*- coding: utf-8 -*-

print("Testing basic imports...")

try:
    import os
    print("OK: os imported")
except Exception as e:
    print(f"ERROR: os import failed: {e}")

try:
    from pathlib import Path
    print("OK: pathlib imported")
except Exception as e:
    print(f"ERROR: pathlib import failed: {e}")

try:
    import dotenv
    print("OK: dotenv imported")
except Exception as e:
    print(f"ERROR: dotenv import failed: {e}")

print("Basic imports test completed.")
