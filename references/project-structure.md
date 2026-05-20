# Android Project Structure Reference

Complete file-by-file reference for a standard Android experiment project.

## Directory tree

```
project/
├── build.gradle.kts              # Project-level build script
├── settings.gradle.kts           # Module registration + plugin repos
├── gradle.properties             # JVM args, AndroidX flags
├── gradle/
│   └── wrapper/
│       ├── gradle-wrapper.jar
│       └── gradle-wrapper.properties  # Gradle distribution URL
├── gradlew                       # Unix wrapper script
├── gradlew.bat                   # Windows wrapper script
└── app/
    ├── build.gradle.kts          # Module build script
    ├── proguard-rules.pro        # ProGuard rules (optional)
    └── src/
        └── main/
            ├── AndroidManifest.xml
            ├── java/<package>/
            │   └── *.kt          # Kotlin sources
            └── res/
                ├── layout/       # XML layouts
                ├── values/       # strings, colors, themes
                ├── drawable/     # Images, vectors
                └── mipmap-*/     # Launcher icons
```

## build.gradle.kts (project level)

```kotlin
plugins {
    id("com.android.application") version "8.2.0" apply false
    id("org.jetbrains.kotlin.android") version "1.9.20" apply false
}
```

## settings.gradle.kts

```kotlin
pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}
rootProject.name = "project-name"
include(":app")
```

## gradle.properties

```properties
org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=true
kotlin.code.style=official
android.nonTransitiveRClass=true
```

## app/build.gradle.kts

```kotlin
plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.example.project"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.example.project"
        minSdk = 24
        targetSdk = 36
        versionCode = 1
        versionName = "1.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
}

dependencies {
    implementation("androidx.core:core-ktx:1.12.0")
    implementation("androidx.appcompat:appcompat:1.6.1")
    implementation("com.google.android.material:material:1.10.0")
    implementation("androidx.constraintlayout:constraintlayout:2.1.4")
}
```

## Compatibility matrix

| AGP Version | Gradle Version (min) | Gradle Version (max tested) | Java |
|-------------|---------------------|----------------------------|------|
| 8.2.0       | 8.2                 | 8.9                        | 17+  |
| 8.5.0       | 8.7                 | 8.9                        | 17+  |
| 8.7.0       | 8.9                 | 8.9                        | 17+  |
| 8.9.0       | 8.11.1              | 8.11.1                     | 17+  |

**Default safe choice**: AGP 8.2.0 + Gradle 8.5 + Kotlin 1.9.20 + JDK 17

## Common manifest patterns

```xml
<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <!-- Permissions for implicit intents -->
    <uses-permission android:name="android.permission.INTERNET" />
    <!-- Only add CALL_PHONE if using ACTION_CALL (not ACTION_DIAL) -->
    <uses-permission android:name="android.permission.CALL_PHONE" />

    <application
        android:allowBackup="true"
        android:icon="@android:drawable/sym_def_app_icon"
        android:label="@string/app_name"
        android:theme="@style/Theme.App">

        <!-- Launcher activity: exported=true with intent-filter -->
        <activity
            android:name=".MainActivity"
            android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>

        <!-- Internal activities: no export needed -->
        <activity android:name=".SecondActivity" />
        <activity android:name=".ThirdActivity" />
    </application>
</manifest>
```
