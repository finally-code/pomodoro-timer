"""
极简桌面番茄钟 - Python + Tkinter
专注 25 分钟 / 休息 5 分钟
"""

import tkinter as tk
import time
import threading
import winsound
from tkinter import font as tkfont

# ---- 常量 ----
FOCUS_TIME = 25 * 60   # 25 分钟
BREAK_TIME = 5 * 60    # 5 分钟
WIDTH, HEIGHT = 400, 560
BG = "#1a1a2e"
BG_CARD = "#16213e"
TEXT = "#eaeaea"
TEXT_MUTED = "#8e8e9a"
FOCUS_COLOR = "#ee5a24"
BREAK_COLOR = "#51cf66"
RING_BG = "#2d2d4a"


class PomodoroApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🍅 Pomodoro")
        self.root.geometry(f"{WIDTH}x{HEIGHT}")
        self.root.resizable(False, False)
        self.root.configure(bg=BG)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        # 状态
        self.mode = "focus"      # "focus" | "break"
        self.total_sec = FOCUS_TIME
        self.remaining_sec = FOCUS_TIME
        self.running = False
        self.timer_id = None
        self.pomodoro_count = 0

        # 自定义字体
        self.timer_font = tkfont.Font(family="Segoe UI", size=44, weight="bold")
        self.btn_font = tkfont.Font(family="Segoe UI", size=13, weight="bold")
        self.mode_font = tkfont.Font(family="Segoe UI", size=11)
        self.stats_font = tkfont.Font(family="Segoe UI", size=14, weight="bold")

        self.build_ui()
        self.update_display()
        self.root.mainloop()

    def build_ui(self):
        # 标题
        title = tk.Label(self.root, text="🍅 Pomodoro", font=("Segoe UI", 20, "bold"),
                         fg=TEXT, bg=BG)
        title.pack(pady=(40, 16))

        # 圆形进度画布
        self.canvas_size = 220
        self.canvas = tk.Canvas(self.root, width=self.canvas_size, height=self.canvas_size,
                                bg=BG, highlightthickness=0)
        self.canvas.pack(pady=8)

        # 背景环
        self.canvas.create_oval(16, 16, self.canvas_size - 16, self.canvas_size - 16,
                                outline=RING_BG, width=8)

        # 前景进度弧 (占位)
        self.arc = self.canvas.create_arc(
            16, 16, self.canvas_size - 16, self.canvas_size - 16,
            start=90, extent=360, outline=FOCUS_COLOR, width=8,
            style="arc"
        )

        # 时间文字（Canvas 中央）
        self.timer_text = self.canvas.create_text(
            self.canvas_size // 2, self.canvas_size // 2 - 8,
            text="25:00", fill=TEXT, font=self.timer_font, anchor="center"
        )
        # 模式标签
        self.mode_text = self.canvas.create_text(
            self.canvas_size // 2, self.canvas_size // 2 + 26,
            text="专注时间", fill=TEXT_MUTED, font=self.mode_font, anchor="center"
        )

        # 按钮框架
        btn_frame = tk.Frame(self.root, bg=BG)
        btn_frame.pack(pady=20)

        self.btn_start = tk.Button(btn_frame, text="▶  开始", font=self.btn_font,
                                   bg=FOCUS_COLOR, fg="white", activebackground="#ff7b4a",
                                   activeforeground="white",
                                   relief="flat", borderwidth=0, padx=28, pady=11,
                                   cursor="hand2", command=self.toggle_timer)
        self.btn_start.pack(side="left", padx=8)

        self.btn_reset = tk.Button(btn_frame, text="↺  重置", font=self.btn_font,
                                   bg=BG_CARD, fg=TEXT, activebackground="#3d3d5a",
                                   activeforeground=TEXT,
                                   relief="flat", borderwidth=0, padx=28, pady=11,
                                   cursor="hand2", command=self.reset_timer)
        self.btn_reset.pack(side="left", padx=8)

        # 统计面板
        stats_frame = tk.Frame(self.root, bg=BG_CARD)
        stats_frame.pack(pady=16)

        tk.Label(stats_frame, text="已完成  ", font=self.mode_font,
                 fg=TEXT_MUTED, bg=BG_CARD).pack(side="left", padx=(14, 2))
        self.count_label = tk.Label(stats_frame, text="🍅 × 0", font=self.stats_font,
                                    fg=TEXT, bg=BG_CARD)
        self.count_label.pack(side="left", padx=(0, 14))

    def toggle_timer(self):
        if self.running:
            self.pause()
        else:
            self.start()

    def start(self):
        self.running = True
        self.btn_start.config(text="⏸  暂停", bg="#c4451a")
        self.tick()

    def pause(self):
        self.running = False
        self.btn_start.config(text="▶  开始", bg=FOCUS_COLOR)
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

    def reset_timer(self):
        self.running = False
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.btn_start.config(text="▶  开始", bg=FOCUS_COLOR)
        self.total_sec = FOCUS_TIME if self.mode == "focus" else BREAK_TIME
        self.remaining_sec = self.total_sec
        self.update_display()

    def tick(self):
        if not self.running:
            return

        if self.remaining_sec > 0:
            self.remaining_sec -= 1
            self.update_display()
            self.timer_id = self.root.after(1000, self.tick)
        else:
            self.complete()

    def complete(self):
        self.running = False
        self.btn_start.config(text="▶  开始", bg=FOCUS_COLOR)

        # 播放提示音
        threading.Thread(target=self.play_sound, daemon=True).start()

        if self.mode == "focus":
            self.pomodoro_count += 1
            self.count_label.config(text=f"🍅 × {self.pomodoro_count}")
            self.mode = "break"
            self.total_sec = BREAK_TIME
            self.remaining_sec = BREAK_TIME
            self.canvas.itemconfig(self.arc, outline=BREAK_COLOR)
            self.canvas.itemconfig(self.mode_text, text="休息时间")
        else:
            self.mode = "focus"
            self.total_sec = FOCUS_TIME
            self.remaining_sec = FOCUS_TIME
            self.canvas.itemconfig(self.arc, outline=FOCUS_COLOR)
            self.canvas.itemconfig(self.mode_text, text="专注时间")

        self.update_display()

    def update_display(self):
        mins = self.remaining_sec // 60
        secs = self.remaining_sec % 60
        time_str = f"{mins:02d}:{secs:02d}"
        self.canvas.itemconfig(self.timer_text, text=time_str)

        # 更新弧线进度
        progress = self.remaining_sec / self.total_sec
        extent = 360 * progress
        self.canvas.itemconfig(self.arc, extent=extent)

    def play_sound(self):
        """Windows 系统提示音"""
        for _ in range(3):
            winsound.Beep(880, 180)   # A5, 180ms
            time.sleep(0.07)

    def on_close(self):
        self.running = False
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
        self.root.destroy()


if __name__ == "__main__":
    PomodoroApp()