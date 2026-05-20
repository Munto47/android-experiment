---
name: android-experiment
description: >
  Complete workflow for Android app development experiments. Use this skill
  whenever the user needs to create, build, run, test, or generate reports for
  Android application projects — especially student lab experiments, course
  assignments, or prototyping. Handles environment detection (Java, Android
  SDK, Gradle, AVD), project scaffolding, Gradle build fixes, emulator
  management, ADB-based screenshot capture, and docx experiment report
  generation. Triggers on: Android experiments, Android lab reports, Android
  project creation, Android APK building, Android emulator screenshots, Android
  teaching demos, or any task mentioning Android components (Activity,
  lifecycle, Intent, UI widgets) in an educational context.
---

# Android Experiment Skill

Complete workflow for creating, building, running, and reporting on Android
app development experiments. This skill automates the full cycle: environment
detection → project creation → coding → building → emulator testing → report
generation.

## When to use this skill

Trigger this skill when the user wants to:

- Create a new Android project for a lab experiment or course assignment
- Build an Android APK from source code
- Run an Android app on an emulator and capture screenshots
- Generate a docx experiment report with embedded screenshots and code
- Debug Android build issues (SDK version mismatches, missing resources,
  Gradle compatibility)
- Demonstrate Android concepts: Activity lifecycle, UI components, Intent
  communication

## Workflow overview

The skill follows a progression of stages. Not every stage is needed for every
task — read the user's request and execute only the relevant stages.

### Stage 1: Environment detection

Before doing anything, discover what's available on the machine:

1. **Java**: Check `java -version` and `$env:JAVA_HOME` (Windows) or
   `$JAVA_HOME` (Unix). Look for JDK 17+.
2. **Android SDK**: Check common paths:
   - Windows: `$env:LOCALAPPDATA\Android\Sdk`, `C:\Android\Sdk`,
     `$env:ANDROID_HOME`
   - Unix: `~/Android/Sdk`, `$ANDROID_HOME`
   - Verify with `ls <sdk-path>/platforms` and `ls <sdk-path>/build-tools`
3. **Gradle**: Check `gradle --version` or look for existing distributions in
   `~/.gradle/wrapper/dists/`. If Gradle is not in PATH, find it with
   `find ~/.gradle -name "gradle.bat" -o -name "gradle"`.
4. **Emulator / AVD**: List AVDs with
   `<sdk-path>/emulator/emulator -list-avds`. Check for system images.

Run the bundled script for automated detection:
```bash
python <skill-path>/scripts/env_check.py
```

Report findings to the user. If critical components are missing (SDK, JDK),
explain what's needed and offer to install SDK command-line tools.

### Stage 2: Project creation

When the user needs a new Android project, use `scripts/create_project.py` to
scaffold the complete project structure:

```bash
python <skill-path>/scripts/create_project.py \
  --output <target-dir> \
  --package com.example.experiment \
  --name "实验名称" \
  --compile-sdk <version> \
  --min-sdk 24
```

The script creates:
- Gradle build files (`build.gradle.kts`, `settings.gradle.kts`,
  `gradle.properties`, `gradle-wrapper.properties`)
- `AndroidManifest.xml` with all activities registered
- Package directory with Kotlin source files
- `res/layout/` with XML layout files
- `res/values/` with `strings.xml`, `colors.xml`, `themes.xml`

If the script isn't available (first-time use), create the files manually
following the patterns in `references/project-structure.md`:

Key files to create:
```
app/
├── build.gradle.kts        # AGP + Kotlin plugins, dependencies, compileSdk
├── src/main/
│   ├── AndroidManifest.xml # Activities, permissions
│   ├── java/<package>/
│   │   └── *.kt            # Activity source files
│   └── res/
│       ├── layout/*.xml    # Layout XML files
│       └── values/*.xml    # strings, colors, themes
build.gradle.kts             # Project-level plugins
settings.gradle.kts          # dependencyResolutionManagement, include(:app)
gradle.properties            # AndroidX, JVM args
gradle/wrapper/
  gradle-wrapper.properties  # distributionUrl for Gradle version
```

#### SDK version matching

**Critical**: Match `compileSdk` to what's actually installed. Check the SDK
with `ls $ANDROID_HOME/platforms/`. If you set compileSdk to a version not
installed, AGP will auto-download it (which is fine but takes time). If the
installed version is newer than what AGP 8.2.0 tested (compileSdk > 34), add
to `gradle.properties`:
```
android.suppressUnsupportedCompileSdk=<version>
```

#### Gradle wrapper setup

If `gradlew` doesn't exist, generate it. Find the system Gradle (check
`~/.gradle/wrapper/dists/` for downloaded distributions), then:
```bash
<path-to-gradle>/bin/gradle wrapper --gradle-version 8.5
```

The wrapper ensures reproducible builds regardless of what Gradle version is
installed globally.

### Stage 3: Coding the experiments

The skill supports three standard Android teaching experiments. Read
`references/android-lifecycle.md`, `references/android-intent.md`, and
`references/android-ui-components.md` for detailed patterns.

#### Experiment A: Activity Lifecycle

Add logging to all 7 lifecycle callbacks:
```kotlin
override fun onCreate(savedInstanceState: Bundle?) {
    super.onCreate(savedInstanceState)
    Log.d(TAG, "onCreate: Activity created")
    // ... init views ...
}
override fun onStart() { super.onStart(); Log.d(TAG, "onStart") }
override fun onResume() { super.onResume(); Log.d(TAG, "onResume") }
override fun onPause() { super.onPause(); Log.d(TAG, "onPause") }
override fun onStop() { super.onStop(); Log.d(TAG, "onStop") }
override fun onRestart() { super.onRestart(); Log.d(TAG, "onRestart") }
override fun onDestroy() { super.onDestroy(); Log.d(TAG, "onDestroy") }
```

Provide UI buttons to trigger lifecycle transitions (start another Activity →
triggers onPause/onStop; press Back → triggers onRestart/onStart/onResume;
call finish() → triggers onDestroy).

#### Experiment B: UI Components

Demonstrate common widgets in a ScrollView:
- **TextView**: Display text, update programmatically
- **EditText**: Input field with hint text
- **Button**: Click handler that reads EditText and updates TextView
- **ImageView**: Display images from resources
- **CheckBox**: Multi-select with state check via `isChecked`
- **RadioGroup/RadioButton**: Single-select via `checkedRadioButtonId`
- **ToggleButton**: On/off with `setOnCheckedChangeListener`
- **Switch**: Material toggle with Toast feedback
- **SeekBar**: Slider with `onProgressChanged` listener
- **ProgressBar**: Horizontal progress with incremental updates
- **RatingBar**: Star rating with `onRatingBarChangeListener`
- **Spinner**: Dropdown with ArrayAdapter and `onItemSelectedListener`

#### Experiment C: Intent Communication

- **Explicit Intent**: `Intent(this, TargetActivity::class.java)` → `startActivity()`
- **Data passing**: `intent.putExtra("key", value)` → `getStringExtra("key")` on receiver
- **startActivityForResult**: Use `registerForActivityResult(ActivityResultContracts.StartActivityForResult())` (AndroidX modern API, not deprecated `startActivityForResult`)
- **Implicit Intent**: `ACTION_VIEW` (web), `ACTION_DIAL` (phone), `ACTION_SENDTO` (SMS). Always check `intent.resolveActivity(packageManager) != null` before launching.

### Stage 4: Building

Build with the Gradle wrapper (not system Gradle):
```bash
export ANDROID_HOME="<sdk-path>"
cd <project-dir>
./gradlew assembleDebug --no-daemon
```

Common build issues and fixes:

| Problem | Fix |
|---------|-----|
| `resource mipmap/ic_launcher not found` | Change manifest icon to `@android:drawable/sym_def_app_icon` |
| `compileSdk version not tested` warning | Add `android.suppressUnsupportedCompileSdk=<ver>` to gradle.properties |
| `dependencyResolution` syntax error | Use `dependencyResolutionManagement` (Gradle 8.x syntax) |
| Kotlin plugin incompatible with Gradle | Generate wrapper for Gradle 8.5, not 9.x |
| `package.xml parsing problem` | Warning only — SDK XML version mismatch, build continues |

The output APK is at `app/build/outputs/apk/debug/app-debug.apk`.

### Stage 5: Emulator and screenshots

Use `scripts/capture_screenshots.py` for automated capture. For manual control:

**Start emulator** (in background):
```bash
nohup $ANDROID_HOME/emulator/emulator \
  -avd <avd-name> \
  -no-audio -no-window \
  -gpu swiftshader_indirect &
```

**Wait for boot** (poll `sys.boot_completed`):
```bash
# Restart adb if connection fails
$ANDROID_HOME/platform-tools/adb kill-server
$ANDROID_HOME/platform-tools/adb start-server

# Wait for boot
until [ "$($ANDROID_HOME/platform-tools/adb shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" = "1" ]; do
  sleep 5
done
```

**Install and launch**:
```bash
adb install -r app/build/outputs/apk/debug/app-debug.apk
adb shell am start -n <package>/.MainActivity
```

**Navigate and screenshot**:
Since non-launcher Activities aren't exported, navigate via UI taps:
```bash
adb shell input tap <x> <y>          # Tap button
adb shell input text "some_text"       # Type text
adb shell input keyevent 4             # Press Back
adb shell screencap -p /sdcard/cap.png # Screenshot
adb pull /sdcard/cap.png ./cap.png     # Download
```

For PowerShell (Windows), use:
```powershell
& $ADB shell "screencap -p /sdcard/cap.png"
& $ADB pull "/sdcard/cap.png" "$dir\cap.png"
```

**Important**: `adb shell screencap` in Git Bash on Windows may mangle paths.
Use PowerShell for ADB commands on Windows to avoid path resolution issues.

### Stage 6: Report generation

Use `scripts/generate_report.py` to create a docx experiment report:
```bash
python <skill-path>/scripts/generate_report.py \
  --project-dir <project-dir> \
  --screenshots-dir <screenshots-dir> \
  --output <output-path>.docx \
  --title "实验X：标题" \
  --course "Android 应用开发"
```

The script produces a report with:
1. **封面**: Title, course name, date
2. **实验目的**: Numbered objectives
3. **实验原理**: Lifecycle, Intent, UI component explanations
4. **实验内容与步骤**: Environment, project structure, implementation steps
5. **实验结果**: Screenshots with captions, organized by module
6. **分析与讨论**: Analysis of results, problems encountered, solutions
7. **实验总结**: Summary of learning outcomes

The report uses proper Chinese academic formatting (宋体/黑体 fonts, specific
margins, heading styles). Screenshots are embedded inline with figure captions.
Code blocks are formatted with Consolas font and gray background.

If the bundled script isn't available, install `python-docx` and write the
report programmatically. See `assets/report_template.py` for the full template.

## Key rules

1. **Detect before you create**: Always check what SDK platforms and build tools
   exist before configuring compileSdk.
2. **Use the Gradle wrapper**: Never rely on system Gradle — generate `gradlew`
   and use it for all builds.
3. **Match AGP to Gradle**: AGP 8.2.0 → Gradle 8.2–8.9. AGP 8.9+ → Gradle
   8.11+. If unsure, Gradle 8.5 is the safest default.
4. **PowerShell for ADB on Windows**: Bash (Git Bash/MSYS2) has path
   translation issues with `adb shell`. Use PowerShell for screenshot commands
   on Windows.
5. **Use `registerForActivityResult`**: Never use the deprecated
   `startActivityForResult`. The AndroidX Activity Result API is the modern
   standard.
6. **Check intent receiver exists**: Before firing implicit Intents, verify
   with `intent.resolveActivity(packageManager) != null`.
7. **Chinese quotes in Python**: When writing report-generation Python code
   that contains Chinese text with quotation marks, use single quotes for
   Python string delimiters or escape inner quotes with `\"`.

## Dependencies

- Python 3.8+ with `python-docx` (`pip install python-docx`)
- Java JDK 17+
- Android SDK (platform-tools, build-tools, platforms, emulator, system-images)
- Gradle (auto-downloaded by wrapper)

## Reference files

- `references/android-lifecycle.md` — Activity lifecycle details and code patterns
- `references/android-intent.md` — Intent types, data passing, result contracts
- `references/android-ui-components.md` — Widget catalog with XML and Kotlin examples
- `references/project-structure.md` — Complete project file reference
- `assets/report_template.py` — Full docx report generation template

## Scripts

- `scripts/env_check.py` — Detect Java, SDK, Gradle, AVD availability
- `scripts/create_project.py` — Scaffold a new Android experiment project
- `scripts/capture_screenshots.py` — ADB-based automated screenshot capture
- `scripts/generate_report.py` — Generate formatted docx experiment report
