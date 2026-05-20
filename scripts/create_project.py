#!/usr/bin/env python3
"""
Android experiment project scaffolder.
Creates a complete Android project with Gradle build system.

Usage:
  python create_project.py --output <dir> --package com.example.exp \
    --name "实验项目" --compile-sdk 36 --min-sdk 24
"""
import os
import sys
import argparse
from pathlib import Path


TEMPLATES = {}


def make_gradle_properties(compile_sdk=36):
    """Generate gradle.properties content."""
    props = [
        "org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8",
        "android.useAndroidX=true",
        "kotlin.code.style=official",
        "android.nonTransitiveRClass=true",
    ]
    if compile_sdk > 34:
        props.append(f"android.suppressUnsupportedCompileSdk={compile_sdk}")
    return "\n".join(props) + "\n"


def make_settings_gradle(project_name="experiment"):
    """Generate settings.gradle.kts content."""
    return f'''pluginManagement {{
    repositories {{
        google()
        mavenCentral()
        gradlePluginPortal()
    }}
}}
dependencyResolutionManagement {{
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {{
        google()
        mavenCentral()
    }}
}}

rootProject.name = "{project_name}"
include(":app")
'''


def make_project_build_gradle(agp_version="8.2.0", kotlin_version="1.9.20"):
    """Generate project-level build.gradle.kts."""
    return f'''plugins {{
    id("com.android.application") version "{agp_version}" apply false
    id("org.jetbrains.kotlin.android") version "{kotlin_version}" apply false
}}
'''


def make_app_build_gradle(package, compile_sdk=36, min_sdk=24, target_sdk=36,
                          agp_version="8.2.0", kotlin_version="1.9.20"):
    """Generate app/build.gradle.kts."""
    return f'''plugins {{
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}}

android {{
    namespace = "{package}"
    compileSdk = {compile_sdk}

    defaultConfig {{
        applicationId = "{package}"
        minSdk = {min_sdk}
        targetSdk = {target_sdk}
        versionCode = 1
        versionName = "1.0"
    }}

    buildTypes {{
        release {{
            isMinifyEnabled = false
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }}
    }}
    compileOptions {{
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }}
    kotlinOptions {{
        jvmTarget = "17"
    }}
}}

dependencies {{
    implementation("androidx.core:core-ktx:1.12.0")
    implementation("androidx.appcompat:appcompat:1.6.1")
    implementation("com.google.android.material:material:1.10.0")
    implementation("androidx.constraintlayout:constraintlayout:2.1.4")
}}
'''


def make_gradle_wrapper_properties(gradle_version="8.5"):
    """Generate gradle-wrapper.properties."""
    return f'''distributionBase=GRADLE_USER_HOME
distributionPath=wrapper/dists
distributionUrl=https\\://services.gradle.org/distributions/gradle-{gradle_version}-bin.zip
zipStoreBase=GRADLE_USER_HOME
zipStorePath=wrapper/dists
'''


def make_manifest(package, activities):
    """Generate AndroidManifest.xml."""
    activity_entries = []
    for i, act_info in enumerate(activities):
        name = act_info["name"]
        exported = act_info.get("exported", False)
        is_main = act_info.get("main", False)

        if is_main:
            activity_entries.append(f'''        <activity
            android:name=".{name}"
            android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>''')
        else:
            activity_entries.append(f'        <activity android:name=".{name}" />')

    activities_xml = "\n".join(activity_entries)

    return f'''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <uses-permission android:name="android.permission.INTERNET" />

    <application
        android:allowBackup="true"
        android:icon="@android:drawable/sym_def_app_icon"
        android:label="@string/app_name"
        android:theme="@style/Theme.Experiment">

{activities_xml}

    </application>

</manifest>
'''


def make_strings_xml(app_name="实验项目"):
    """Generate res/values/strings.xml."""
    return f'''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="app_name">{app_name}</string>
</resources>
'''


def make_colors_xml():
    """Generate res/values/colors.xml."""
    return '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="purple_200">#FFBB86FC</color>
    <color name="purple_500">#FF6200EE</color>
    <color name="purple_700">#FF3700B3</color>
    <color name="teal_200">#FF03DAC5</color>
    <color name="teal_700">#FF018786</color>
    <color name="black">#FF000000</color>
    <color name="white">#FFFFFFFF</color>
</resources>
'''


def make_themes_xml():
    """Generate res/values/themes.xml."""
    return '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="Theme.Experiment" parent="Theme.MaterialComponents.Light.NoActionBar">
        <item name="colorPrimary">@color/purple_500</item>
        <item name="colorPrimaryVariant">@color/purple_700</item>
        <item name="colorOnPrimary">@color/white</item>
        <item name="colorSecondary">@color/teal_200</item>
        <item name="colorSecondaryVariant">@color/teal_700</item>
        <item name="colorOnSecondary">@color/black</item>
    </style>
</resources>
'''


def make_main_layout():
    """Generate default main activity layout."""
    return '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:gravity="center"
    android:orientation="vertical"
    android:padding="24dp">

    <TextView
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:text="Android 实验"
        android:textSize="24sp"
        android:textStyle="bold" />

</LinearLayout>
'''


def scaffold_project(output_dir, package, name, compile_sdk=36, min_sdk=24,
                     activities=None, agp_version="8.2.0", kotlin_version="1.9.20",
                     gradle_version="8.5"):
    """Create the complete project structure."""
    if activities is None:
        activities = [
            {"name": "MainActivity", "exported": True, "main": True},
        ]

    project_dir = Path(output_dir)
    project_dir.mkdir(parents=True, exist_ok=True)

    package_path = package.replace(".", "/")

    dirs = [
        "app/src/main/java/" + package_path,
        "app/src/main/res/layout",
        "app/src/main/res/values",
        "app/src/main/res/drawable",
        "gradle/wrapper",
    ]

    for d in dirs:
        (project_dir / d).mkdir(parents=True, exist_ok=True)

    # Write build files
    files = {
        "build.gradle.kts": make_project_build_gradle(agp_version, kotlin_version),
        "settings.gradle.kts": make_settings_gradle(project_dir.name),
        "gradle.properties": make_gradle_properties(compile_sdk),
        "gradle/wrapper/gradle-wrapper.properties": make_gradle_wrapper_properties(gradle_version),
        "app/build.gradle.kts": make_app_build_gradle(
            package, compile_sdk, min_sdk, compile_sdk, agp_version, kotlin_version
        ),
        "app/src/main/AndroidManifest.xml": make_manifest(package, activities),
        "app/src/main/res/values/strings.xml": make_strings_xml(name),
        "app/src/main/res/values/colors.xml": make_colors_xml(),
        "app/src/main/res/values/themes.xml": make_themes_xml(),
        "app/src/main/res/layout/activity_main.xml": make_main_layout(),
    }

    for rel_path, content in files.items():
        filepath = project_dir / rel_path
        filepath.write_text(content, encoding="utf-8")
        print(f"  Created: {rel_path}")

    # Write a minimal MainActivity.kt
    main_kt_path = project_dir / "app/src/main/java" / package_path / "MainActivity.kt"
    main_kt_content = f'''package {package}

import android.os.Bundle
import androidx.appcompat.app.AppCompatActivity

class MainActivity : AppCompatActivity() {{
    override fun onCreate(savedInstanceState: Bundle?) {{
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
    }}
}}
'''
    main_kt_path.write_text(main_kt_content, encoding="utf-8")
    print(f"  Created: app/src/main/java/{package_path}/MainActivity.kt")

    return project_dir


def main():
    parser = argparse.ArgumentParser(description="Scaffold Android experiment project")
    parser.add_argument("--output", required=True, help="Output directory")
    parser.add_argument("--package", default="com.example.experiment", help="Package name")
    parser.add_argument("--name", default="Android实验", help="App display name")
    parser.add_argument("--compile-sdk", type=int, default=34, help="compileSdk version")
    parser.add_argument("--min-sdk", type=int, default=24, help="minSdk version")
    parser.add_argument("--agp-version", default="8.2.0", help="Android Gradle Plugin version")
    parser.add_argument("--kotlin-version", default="1.9.20", help="Kotlin plugin version")
    parser.add_argument("--gradle-version", default="8.5", help="Gradle wrapper version")

    args = parser.parse_args()

    print(f"Creating Android project: {args.name}")
    print(f"  Output: {args.output}")
    print(f"  Package: {args.package}")
    print(f"  compileSdk: {args.compile_sdk}, minSdk: {args.min_sdk}")
    print()

    project_dir = scaffold_project(
        output_dir=args.output,
        package=args.package,
        name=args.name,
        compile_sdk=args.compile_sdk,
        min_sdk=args.min_sdk,
        agp_version=args.agp_version,
        kotlin_version=args.kotlin_version,
        gradle_version=args.gradle_version,
    )

    print(f"\nProject created at: {project_dir}")
    print("Next steps:")
    print("  1. Generate Gradle wrapper: gradle wrapper --gradle-version 8.5")
    print("  2. Build: ./gradlew assembleDebug")
    return 0


if __name__ == "__main__":
    main()
