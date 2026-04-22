; ============================================================
;  答辩计时器 — 置顶 + 定位脚本
;  使用方法：
;    1. 先用浏览器打开 defense_timer_corner.html
;    2. 双击运行本脚本（需安装 AutoHotkey v1.x）
;    3. 脚本会自动找到标题含"答辩计时"的浏览器窗口，
;       将它置顶并缩小定位到屏幕右下角
;
;  快捷键（脚本运行期间）：
;    Ctrl+Alt+T  — 重新置顶并定位计时器窗口
;    Ctrl+Alt+H  — 隐藏 / 显示计时器窗口
;    Ctrl+Alt+Q  — 退出本脚本
; ============================================================

#NoEnv
#SingleInstance Force
SetWorkingDir %A_ScriptDir%

; ── 窗口尺寸和位置（可按需修改）──
WinW   := 230    ; 窗口宽度（px）
WinH   := 155    ; 窗口高度（px）
Margin := 16     ; 距屏幕边缘距离（px）
Corner := 4      ; 1=左上  2=右上  3=左下  4=右下

; ── 启动时自动执行一次 ──
GoSub, PinTimer
Return

; ────────────────────────────────
PinTimer:
  WinTitle := "答辩计时"   ; 匹配浏览器标签页标题

  ; 等待窗口出现（最多 10 秒）
  WinWait, %WinTitle%,, 10
  If ErrorLevel {
    MsgBox, 16, 提示, 未找到"答辩计时"窗口。`n请先用浏览器打开 defense_timer_corner.html
    Return
  }

  ; 移除最大化，恢复普通状态
  WinRestore, %WinTitle%

  ; 计算目标位置
  SysGet, SW, 78   ; 屏幕总宽
  SysGet, SH, 79   ; 屏幕总高
  If (Corner = 1) { X := Margin,        Y := Margin }
  If (Corner = 2) { X := SW-WinW-Margin, Y := Margin }
  If (Corner = 3) { X := Margin,        Y := SH-WinH-Margin }
  If (Corner = 4) { X := SW-WinW-Margin, Y := SH-WinH-Margin }

  ; 设置窗口大小和位置
  WinMove, %WinTitle%,, %X%, %Y%, %WinW%, %WinH%

  ; 置顶
  WinSet, AlwaysOnTop, On, %WinTitle%

  TrayTip, 答辩计时器, 已置顶并定位到角落 ✓, 2, 1
Return

; ────────────────────────────────
; 快捷键
^!t::GoSub, PinTimer          ; Ctrl+Alt+T 重新定位
^!h::WinSet, Toggle,, 答辩计时  ; Ctrl+Alt+H 隐藏/显示
^!q::ExitApp                   ; Ctrl+Alt+Q 退出脚本
