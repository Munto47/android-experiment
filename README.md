# android-experiment

Android 应用开发实验的完整工作流技能 —— 从环境检测、项目创建、代码编写、Gradle 构建、模拟器截图到 docx 实验报告生成，一站式自动化。

## 功能概述

- **环境检测**: 自动发现 Java JDK、Android SDK、Gradle、AVD 模拟器
- **项目脚手架**: 一键生成标准 Android 项目（Gradle + Kotlin + AndroidX）
- **实验代码生成**: Activity 生命周期、UI 组件、Intent 通信三大经典实验模块
- **自动构建**: Gradle Wrapper 构建，自动处理版本兼容问题
- **模拟器截图**: ADB 自动化导航 + `screencap` 截图
- **报告生成**: 生成带封面、截图、代码块的格式化 docx 实验报告

## 目录结构

```
android-experiment/
├── SKILL.md                          # Skill 主文件（含 YAML frontmatter）
├── README.md                         # 本文件
├── scripts/
│   ├── env_check.py                  # 环境检测工具
│   ├── create_project.py             # 项目脚手架生成器
│   ├── capture_screenshots.py        # ADB 自动化截图
│   └── generate_report.py            # docx 实验报告生成器
├── references/
│   ├── android-lifecycle.md          # Activity 生命周期参考
│   ├── android-intent.md             # Intent 通信参考
│   ├── android-ui-components.md      # UI 组件参考
│   └── project-structure.md          # 项目结构参考 + 兼容性矩阵
├── assets/
│   └── report_template.py            # 报告模板（可复用类）
└── evals/
    └── evals.json                    # 测试用例
```

## 安装

### 方法一：通过 Claude Code Skill 安装
```bash
# 将 .skill 文件拖入 Claude Code 或执行：
claude install android-experiment.skill
```

### 方法二：手动安装
```bash
# 复制到 Claude Code skills 目录
cp -r android-experiment/ ~/.claude/skills/android-experiment/
```

## 依赖

| 依赖 | 用途 |
|------|------|
| Python 3.8+ | 运行脚本 |
| python-docx | docx 报告生成 |
| Java JDK 17+ | Android 构建 |
| Android SDK | 编译 + 模拟器 |
| Gradle (wrapper) | 项目构建（自动下载） |

## 快速使用

```bash
# 1. 检测环境
python scripts/env_check.py

# 2. 创建项目
python scripts/create_project.py \
  --output ./my-experiment \
  --package com.example.lab03 \
  --name "实验三：组件与通讯" \
  --compile-sdk 36

# 3. 构建项目（生成 wrapper 后）
cd my-experiment
./gradlew assembleDebug

# 4. 截图（模拟器已启动）
python scripts/capture_screenshots.py \
  --package com.example.lab03 \
  --output ./screenshots \
  --config taps_config.json

# 5. 生成报告
python scripts/generate_report.py \
  --title "实验三：组件与通讯" \
  --screenshots-dir ./screenshots \
  --output 实验报告.docx
```

## License

MIT
