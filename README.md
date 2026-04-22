# 答辩计时器 / Defense Timer

[English](#english) | [中文](#中文)

---

## English

A clean, minimal timer designed for academic thesis defenses. Supports mobile remote control via Ably — no installation required, works entirely in the browser.

### Features

- Two-phase countdown: Presentation (default 7 min) + Q&A (default 8 min)
- Overtime tracking with blinking display after time's up
- Color warnings: orange at 30% remaining, red at last 1 minute
- Audible beep when time runs out
- **Mobile remote control** via Ably cloud sync — works across different networks, no same-WiFi required
- Fully responsive — scales to any window size
- Windows always-on-top support via AutoHotkey script

### Live Demo

- **Timer display**: `https://onlyPineappleSnow.github.io/defense-timer/`
- **Mobile remote**: `https://onlyPineappleSnow.github.io/defense-timer/remote.html`

Open both pages at the same time — control from your phone, display on the big screen.

### Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `Space` | Start / Pause |
| `Enter` | Next phase (resets when in Q&A phase) |
| `R` | Reset |

### Files

| File | Description |
|------|-------------|
| `index.html` | Main timer display page |
| `remote.html` | Mobile remote control page |
| `timer_server.py` | Local server for LAN-only usage (optional) |
| `置顶计时器.ahk` | Windows always-on-top script (requires AutoHotkey v2) |

### Windows Always-on-Top Setup

To keep the timer visible over a fullscreen PowerPoint:
1. Install [AutoHotkey v2](https://www.autohotkey.com)
2. Open the timer in Edge using `--app` mode for a borderless window
3. Run `置顶计时器.ahk` — it pins the window to the corner automatically

| Shortcut | Action |
|----------|--------|
| `Ctrl+Alt+T` | Re-pin to corner |
| `Ctrl+Alt+H` | Hide / Show |
| `Ctrl+Alt+Q` | Quit script |

---

## 中文

专为学术答辩设计的计时器，支持手机遥控，无需安装任何软件，直接用浏览器打开即可。

### 功能

- 两阶段倒计时：汇报阶段（默认 7 分钟）+ 问答阶段（默认 8 分钟）
- 超时后继续计+时并闪烁提示
- 颜色预警：剩余 30% 变橙色，最后 1 分钟变红色
- 到时蜂鸣提示
- **手机遥控**：通过 Ably 云端同步，不需要在同一 WiFi
- 完全自适应窗口大小
- 支持 Windows 置顶，可叠加在 PPT 全屏上方显示

### 在线使用

- **计时器展示页**：`https://onlyPineappleSnow.github.io/defense-timer/`
- **手机遥控页**：`https://onlyPineappleSnow.github.io/defense-timer/remote.html`

两个页面同时打开，手机控制，大屏显示。

### 快捷键

| 键 | 功能 |
|----|------|
| `空格` | 开始 / 暂停 |
| `Enter` | 下一阶段（问答阶段按 Enter 重置） |
| `R` | 重置 |

### 文件说明

| 文件 | 说明 |
|------|------|
| `index.html` | 计时器主页面 |
| `remote.html` | 手机遥控页面 |
| `timer_server.py` | 本地服务器（局域网备用方案） |
| `置顶计时器.ahk` | Windows 置顶脚本（需安装 AutoHotkey v2） |

### Windows 置顶使用方法

让计时器悬浮在 PPT 全屏上方：
1. 安装 [AutoHotkey v2](https://www.autohotkey.com)
2. 用 Edge `--app` 模式打开计时器页面（无边框独立窗口）
3. 双击运行 `置顶计时器.ahk`，自动置顶并定位到右下角

| 快捷键 | 功能 |
|--------|------|
| `Ctrl+Alt+T` | 重新置顶并定位 |
| `Ctrl+Alt+H` | 隐藏 / 显示 |
| `Ctrl+Alt+Q` | 退出脚本 |
