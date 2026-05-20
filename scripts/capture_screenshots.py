#!/usr/bin/env python3
"""
ADB-based screenshot capture for Android experiments.
Navigates through app activities and captures screenshots automatically.

Usage:
  python capture_screenshots.py --adb <adb-path> --package <pkg> \
    --output <screenshots-dir> --taps taps.json
"""
import os
import sys
import json
import time
import subprocess
import argparse
from pathlib import Path


class ScreenshotCapture:
    def __init__(self, adb_path="adb", skip_launch=False):
        self.adb = adb_path
        self.skip_launch = skip_launch

    def _run(self, *args, timeout=30):
        """Run an ADB command."""
        cmd = [self.adb] + list(args)
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return result.stdout.strip(), result.stderr.strip(), result.returncode

    def is_booted(self):
        """Check if emulator is fully booted."""
        stdout, _, _ = self._run("shell", "getprop", "sys.boot_completed")
        return stdout.strip() == "1"

    def wait_boot(self, max_wait=120):
        """Wait for emulator to finish booting."""
        for i in range(max_wait // 2):
            if self.is_booted():
                return True
            time.sleep(2)
        return False

    def install_apk(self, apk_path):
        """Install APK on the device."""
        stdout, stderr, rc = self._run("install", "-r", apk_path, timeout=60)
        return rc == 0 and "Success" in stdout

    def launch_activity(self, activity):
        """Launch a specific activity. Returns True if started."""
        stdout, _, _ = self._run("shell", "am", "start", "-n", activity)
        return "Error" not in stdout

    def tap(self, x, y):
        """Tap at screen coordinates."""
        self._run("shell", "input", "tap", str(x), str(y))

    def type_text(self, text):
        """Type text (spaces replaced with %s)."""
        safe_text = text.replace(" ", "%s")
        self._run("shell", "input", "text", safe_text)

    def press_back(self):
        """Press the Back button."""
        self._run("shell", "input", "keyevent", "4")

    def swipe(self, x1, y1, x2, y2, duration=300):
        """Swipe from (x1,y1) to (x2,y2)."""
        self._run("shell", "input", "swipe",
                  str(x1), str(y1), str(x2), str(y2), str(duration))

    def screenshot(self, filename):
        """Take screenshot and pull to local file."""
        remote_path = "/sdcard/capture_temp.png"
        self._run("shell", "screencap", "-p", remote_path)
        self._run("pull", remote_path, filename)
        self._run("shell", "rm", remote_path)
        return Path(filename).exists()

    def capture_sequence(self, output_dir, taps_config):
        """Run a full capture sequence from config.

        taps_config format:
        [
          {"action": "launch", "activity": "com.example/.MainActivity", "wait": 2},
          {"action": "tap", "x": 360, "y": 420, "wait": 2, "screenshot": "01_main"},
          {"action": "tap", "x": 360, "y": 500, "wait": 2, "screenshot": "02_ui"},
          {"action": "swipe", "x1": 360, "y1": 1000, "x2": 360, "y2": 300, "wait": 1},
          {"action": "screenshot", "name": "03_ui_bottom"},
          {"action": "back", "wait": 1},
          {"action": "text", "text": "Hello", "wait": 1},
          {"action": "screenshot", "name": "04_input"},
        ]
        """
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        captured = []

        for step in taps_config:
            action = step["action"]
            wait = step.get("wait", 1)

            if action == "launch":
                ok = self.launch_activity(step["activity"])
                if not ok:
                    print(f"  WARN: launch failed for {step['activity']}")

            elif action == "tap":
                self.tap(step["x"], step["y"])

            elif action == "swipe":
                self.swipe(
                    step.get("x1", 360), step.get("y1", 800),
                    step.get("x2", 360), step.get("y2", 400),
                    step.get("duration", 300),
                )

            elif action == "back":
                self.press_back()

            elif action == "text":
                self.type_text(step["text"])

            elif action == "screenshot":
                pass  # handled below

            time.sleep(wait)

            # Take screenshot if specified
            shot_name = step.get("screenshot") or step.get("name")
            if shot_name:
                filepath = os.path.join(output_dir, f"{shot_name}.png")
                if self.screenshot(filepath):
                    captured.append(filepath)
                    print(f"  Captured: {shot_name}.png")
                else:
                    print(f"  FAILED: {shot_name}.png")

        return captured


def main():
    parser = argparse.ArgumentParser(description="Android experiment screenshot capture")
    parser.add_argument("--adb", default="adb", help="Path to ADB executable")
    parser.add_argument("--package", required=True, help="App package name")
    parser.add_argument("--output", required=True, help="Output directory for screenshots")
    parser.add_argument("--config", help="JSON file with tap sequence config")
    parser.add_argument("--apk", help="APK to install before capturing")
    parser.add_argument("--wait-boot", action="store_true", help="Wait for emulator boot")

    args = parser.parse_args()

    capture = ScreenshotCapture(adb_path=args.adb)

    if args.wait_boot:
        print("Waiting for emulator to boot...")
        if not capture.wait_boot():
            print("ERROR: Emulator did not boot in time")
            sys.exit(1)
        print("Emulator booted!")

    if args.apk:
        print(f"Installing APK: {args.apk}")
        if not capture.install_apk(args.apk):
            print("ERROR: APK install failed")
            sys.exit(1)
        print("APK installed!")

    if args.config:
        with open(args.config, "r", encoding="utf-8") as f:
            taps = json.load(f)
        print(f"Running capture sequence ({len(taps)} steps)...")
        captured = capture.capture_sequence(args.output, taps)
        print(f"\nCaptured {len(captured)} screenshots to {args.output}")
    else:
        print("No config provided. Use --config to specify tap sequence JSON.")
        print("\nExample config:")
        print(json.dumps([
            {"action": "launch", "activity": "com.example.exp02/.MainActivity", "wait": 2},
            {"action": "tap", "x": 360, "y": 420, "wait": 2, "screenshot": "01_main"},
        ], indent=2))


if __name__ == "__main__":
    main()
