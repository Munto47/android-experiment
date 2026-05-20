#!/usr/bin/env python3
"""
Android experiment environment checker.
Detects Java, Android SDK, Gradle, and AVD availability.
Usage: python env_check.py [--json]
"""
import os
import sys
import json
import subprocess
import platform
from pathlib import Path


def find_java():
    """Detect Java JDK 17+ installation."""
    result = {"found": False, "path": None, "version": None}

    java_home = os.environ.get("JAVA_HOME", "")
    if java_home:
        java_bin = Path(java_home) / "bin" / ("java.exe" if sys.platform == "win32" else "java")
        if java_bin.exists():
            result["path"] = str(java_home)

    if not result["path"]:
        try:
            output = subprocess.check_output(
                ["java", "-version"], stderr=subprocess.STDOUT, text=True, timeout=10
            )
            # Parse version from "openjdk version \"17.0.19\" ..."
            for line in output.splitlines():
                if "version" in line:
                    result["version"] = line.strip()
                    result["found"] = True
                    break
        except Exception:
            pass

    # Check specific JDK paths on Windows
    if not result["found"] and sys.platform == "win32":
        common_paths = [
            "C:\\Program Files\\Eclipse Adoptium",
            "C:\\Program Files\\Java",
            "C:\\Program Files\\Android\\Android Studio\\jbr",
        ]
        for base in common_paths:
            if Path(base).exists():
                for d in Path(base).iterdir():
                    if d.is_dir() and "jdk" in d.name.lower():
                        result["path"] = str(d)
                        result["found"] = True
                        break

    return result


def find_android_sdk():
    """Detect Android SDK installation."""
    result = {
        "found": False,
        "path": None,
        "platforms": [],
        "build_tools": [],
        "system_images": [],
        "avds": [],
    }

    sdk_candidates = [
        os.environ.get("ANDROID_HOME", ""),
        os.environ.get("ANDROID_SDK_ROOT", ""),
    ]

    if sys.platform == "win32":
        sdk_candidates.extend([
            os.path.join(os.environ.get("LOCALAPPDATA", ""), "Android", "Sdk"),
            os.path.join(os.environ.get("APPDATA", ""), "Android", "Sdk"),
            "C:\\Android\\Sdk",
            "D:\\Android\\Sdk",
            os.path.join(os.environ.get("USERPROFILE", ""), "Android", "Sdk"),
        ])
    else:
        sdk_candidates.extend([
            os.path.join(os.path.expanduser("~"), "Android", "Sdk"),
            "/opt/android-sdk",
        ])

    for candidate in sdk_candidates:
        if candidate and Path(candidate).is_dir():
            sdk_path = Path(candidate)
            platforms_dir = sdk_path / "platforms"
            build_tools_dir = sdk_path / "build-tools"
            emulator_exe = sdk_path / "emulator" / ("emulator.exe" if sys.platform == "win32" else "emulator")

            if platforms_dir.exists() or build_tools_dir.exists():
                result["found"] = True
                result["path"] = str(sdk_path)

                if platforms_dir.exists():
                    result["platforms"] = sorted(
                        [d.name for d in platforms_dir.iterdir() if d.is_dir()],
                        reverse=True,
                    )

                if build_tools_dir.exists():
                    result["build_tools"] = sorted(
                        [d.name for d in build_tools_dir.iterdir() if d.is_dir()],
                        reverse=True,
                    )

                # System images
                sys_img_dir = sdk_path / "system-images"
                if sys_img_dir.exists():
                    for api_dir in sys_img_dir.iterdir():
                        if api_dir.is_dir():
                            for variant_dir in api_dir.iterdir():
                                if variant_dir.is_dir():
                                    for arch_dir in variant_dir.iterdir():
                                        if arch_dir.is_dir():
                                            result["system_images"].append(
                                                f"{api_dir.name}/{variant_dir.name}/{arch_dir.name}"
                                            )

                # AVDs
                avd_home = Path(os.environ.get("ANDROID_AVD_HOME",
                    os.path.join(os.path.expanduser("~"), ".android", "avd")))
                if avd_home.exists():
                    for avd_dir in avd_home.iterdir():
                        if avd_dir.suffix == ".avd":
                            result["avds"].append(avd_dir.stem)

                # Also check emulator
                if emulator_exe.exists():
                    try:
                        output = subprocess.check_output(
                            [str(emulator_exe), "-list-avds"], text=True, timeout=10
                        )
                        for line in output.strip().splitlines():
                            avd_name = line.strip()
                            if avd_name and avd_name not in result["avds"]:
                                result["avds"].append(avd_name)
                    except Exception:
                        pass

                break

    return result


def find_gradle():
    """Detect Gradle availability."""
    result = {
        "found": False,
        "path": None,
        "version": None,
        "distributions": [],
    }

    # Check PATH
    gradle_cmd = "gradle.bat" if sys.platform == "win32" else "gradle"
    try:
        output = subprocess.check_output(
            [gradle_cmd, "--version"], text=True, timeout=10
        )
        for line in output.splitlines():
            if "Gradle" in line and "." in line:
                result["version"] = line.strip()
                result["found"] = True
                break
    except Exception:
        pass

    # Check downloaded distributions
    gradle_home = Path(os.path.expanduser("~")) / ".gradle" / "wrapper" / "dists"
    if gradle_home.exists():
        for dist_dir in gradle_home.iterdir():
            if dist_dir.is_dir():
                result["distributions"].append(dist_dir.name)
                # Find actual gradle binary
                for subdir in dist_dir.iterdir():
                    gradle_bin = subdir / "bin" / gradle_cmd
                    if gradle_bin.exists():
                        result["path"] = str(gradle_bin)
                        result["found"] = True
                        break

    return result


def main():
    """Run environment check and print results."""
    env_info = {
        "os": platform.system(),
        "os_version": platform.version(),
        "java": find_java(),
        "android_sdk": find_android_sdk(),
        "gradle": find_gradle(),
    }

    if "--json" in sys.argv:
        print(json.dumps(env_info, indent=2, ensure_ascii=False))
    else:
        print("=" * 60)
        print("Android Experiment Environment Check")
        print("=" * 60)

        print(f"\nOS: {env_info['os']} {env_info['os_version']}")

        print(f"\n--- Java ---")
        j = env_info["java"]
        print(f"  Found: {j['found']}")
        if j["path"]:
            print(f"  Path: {j['path']}")
        if j["version"]:
            print(f"  Version: {j['version']}")

        print(f"\n--- Android SDK ---")
        s = env_info["android_sdk"]
        print(f"  Found: {s['found']}")
        if s["path"]:
            print(f"  Path: {s['path']}")
        if s["platforms"]:
            print(f"  Platforms: {', '.join(s['platforms'])}")
        if s["build_tools"]:
            print(f"  Build Tools: {', '.join(s['build_tools'][:5])}")
        if s["system_images"]:
            print(f"  System Images: {', '.join(s['system_images'])}")
        if s["avds"]:
            print(f"  AVDs: {', '.join(s['avds'])}")

        print(f"\n--- Gradle ---")
        g = env_info["gradle"]
        print(f"  Found: {g['found']}")
        if g["path"]:
            print(f"  Path: {g['path']}")
        if g["version"]:
            print(f"  Version: {g['version']}")
        if g["distributions"]:
            print(f"  Cached distributions: {', '.join(g['distributions'])}")

        # Summary
        issues = []
        if not j["found"]:
            issues.append("Java JDK 17+ not found — required for building")
        if not s["found"]:
            issues.append("Android SDK not found — required for building and running")
        if not s["platforms"]:
            issues.append("No SDK platforms installed — add via sdkmanager")
        if not s["build_tools"]:
            issues.append("No build-tools installed — add via sdkmanager")
        if not s["avds"]:
            issues.append("No AVDs configured — needed to run emulator")

        if issues:
            print(f"\n--- Issues ({len(issues)}) ---")
            for issue in issues:
                print(f"  [!] {issue}")
        else:
            print(f"\n--- All checks passed ---")

    return 0 if env_info["java"]["found"] and env_info["android_sdk"]["found"] else 1


if __name__ == "__main__":
    sys.exit(main())
