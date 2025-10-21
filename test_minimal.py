#!/usr/bin/env python3
# -*- coding: utf-8 -*-

print("Testing minimal bulk-transcriber functionality...")

try:
    import src.config
    print("OK: config imported")
except Exception as e:
    print(f"ERROR: config import failed: {e}")

try:
    import src.rate_limiter
    print("OK: rate_limiter imported")
except Exception as e:
    print(f"ERROR: rate_limiter import failed: {e}")

try:
    import src.merger
    print("OK: merger imported")
except Exception as e:
    print(f"ERROR: merger import failed: {e}")

try:
    import src.transcriber
    print("OK: transcriber imported")
except Exception as e:
    print(f"ERROR: transcriber import failed: {e}")

# Test rate limiter functionality
try:
    from src.rate_limiter import RateLimiter
    limiter = RateLimiter()
    status = limiter.get_status()
    print(f"OK: Rate limiter working - {status['requests_last_minute']} requests/min")
except Exception as e:
    print(f"ERROR: Rate limiter test failed: {e}")

# Test config values
try:
    from src.config import VIDEOS_DIR, TEMP_DIR, OUTPUT_DIR, GOOGLE_API_KEY
    print(f"OK: Config loaded - Videos: {VIDEOS_DIR}, Temp: {TEMP_DIR}, Output: {OUTPUT_DIR}")
    if GOOGLE_API_KEY == "your_api_key_here":
        print("WARNING: API key not configured")
    else:
        print("OK: API key configured")
except Exception as e:
    print(f"ERROR: Config test failed: {e}")

print("\nMinimal test completed!")
print("\nTo use the system:")
print("1. Install FFmpeg: https://ffmpeg.org/download.html")
print("2. Create .env file with GOOGLE_API_KEY")
print("3. Place videos in videos/ folder")
print("4. Run: python src/main.py")
