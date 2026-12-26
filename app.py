import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
from config import *
from sound_engine.sound_generator import NoisePlayer
from utils.preset_manager import load, save, delete
from utils.ux_controls import make_divider, make_section_label, make_slider

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np
import threading as td


class Dashboard(ctk.CTk):

    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode(appearance_mode)
        self.title(title)
        self.geometry(dimension)
        self.configure(fg_color=BG)
        self.resizable(False, False)

        self.player = NoisePlayer()
        self._sliders = {}
        self._slider_frames = {}

        self.preset_frame = None
        self.dropdown = None

        self.play_btn = None
        self.timer_label = None
        self.timer_seconds = 0
        self.timer_job = None

        self.canvas = None
        self.line = None
        self.fig = None
        self.ax = None

        self._build()
        # stop audio when the window is closed
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        # keyboard shortcut: Ctrl+Space to toggle play/stop
        self.bind_all("<Control-space>", lambda e: self._on_play_toggle())

    def _build(self):
        ctk.CTkLabel(
            self, text=title, font=FONT_BOLD, text_color=TEXT
        ).pack(pady=(16, 4))

        make_divider(self)

        self._create_noise_section()

        make_divider(self)

        self._build_preset_section()

        self.play_btn = ctk.CTkButton(
            self,
            text=play + "  (Ctrl+Space)",
            width=180,
            height=40,
            fg_color=SURFACE,
            hover_color=ACCENT,
            text_color=TEXT,
            corner_radius=6,
            font=FONT_BOLD,
            command=self._on_play_toggle,
        )
        self.play_btn.pack(pady=12)

        self._build_visualiser()

        self.timer_label = ctk.CTkLabel(
            self,
            text="",
            font=FONT_SM,
            text_color=TEXT_DIM,
        )
        self.timer_label.pack()

        ctk.CTkLabel(
            self,
            text="Closing this window stops the audio.",
            font=FONT_SM,
            text_color=TEXT_DIM
        ).pack(pady=(8, 12))

    def _build_preset_section(self):
        self.preset_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.preset_frame.pack(pady=10)

        presets = load()
        names = list(presets.keys()) or [no_preset_saved]
        self.dropdown = ctk.CTkOptionMenu(
            self.preset_frame,
            values=names,
            command=self._on_preset_selected,
            width=200,
            fg_color=SURFACE,
            button_color=ACCENT,
            button_hover_color=RED,
            text_color=TEXT
        )
        self.dropdown.pack(side="left", padx=6)

        ctk.CTkButton(
            self.preset_frame, text=preset_saved, command=self._save_preset,
            fg_color=SURFACE, hover_color=ACCENT, text_color=TEXT, width=120
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            self.preset_frame, text=preset_delete, command=self._delete_preset,
            fg_color=RED, hover_color="#A00000", text_color="white", width=120
        ).pack(side="left", padx=6)

    def _create_noise_section(self):
        make_section_label(self, blend)

        for label, initial in [
            (white, white_weight),
            (pink, pink_weight),
            (brown, brown_weight)
        ]:
            frame, slider = make_slider(
                self, label, 0, 1, initial,
                on_change=lambda v, l=label: self._on_blend_change(l, v)
            )
            frame.pack(pady=2)
            self._sliders[label] = slider
            self._slider_frames[label] = frame

        make_divider(self)
        make_section_label(self, volume_tx)
        frame, slider = make_slider(
            self, "vol", 0, 100, int(volume * 200),
            on_change=self.on_volume,
            integer=True,
            unit="",
        )
        frame.pack(pady=2)
        self._sliders["volume"] = slider
        self._slider_frames["volume"] = frame

        make_divider(self)
        make_section_label(self, "timer")
        frame, slider = make_slider(
            self, "min", 0, 60, 0,
            on_change=self._on_timer_change,
            unit=" min",
            integer=True
        )
        frame.pack(pady=2)
        self._sliders["timer"] = slider
        self._slider_frames["timer"] = frame

        ctk.CTkLabel(
            self,
            text="Timer 0 = no timer (plays until Stop). Moving the timer back to 0 mid-countdown cancels the countdown but audio keeps playing.",
            font=FONT_SM,
            text_color=TEXT_DIM,
        ).pack(pady=(0, 4))

    def _build_visualiser(self):
        self.fig = Figure(figsize=(6, 2), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.line, = self.ax.plot([], [], lw=1, color=ACCENT)
        self.ax.set_xlim(0, samplerate / 2)
        self.ax.set_ylim(-100, 0)
        self.ax.set_xlabel("Frequency (Hz)", fontsize=9, color=TEXT)
        self.ax.set_ylabel("Magnitude (dB)", fontsize=9, color=TEXT)
        self.ax.tick_params(colors=TEXT, labelsize=8)
        self.ax.grid(True, alpha=0.3, color=DIVIDER)
        self.fig.patch.set_facecolor(BG)
        self.ax.set_facecolor(BG)

        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(pady=(0, 8), fill="x", padx=20)

        self._update_visualiser()

    def _update_visualiser(self):
        if self.canvas is None or self.line is None:
            return
        with self.player._buffer_lock:
            buf = self.player._latest_buffer.copy()
        fft = np.abs(np.fft.rfft(buf))
        freqs = np.fft.rfftfreq(len(buf), 1 / samplerate)
        magnitude = 20 * np.log10(fft + 1e-10)
        self.line.set_data(freqs, magnitude)
        self.canvas.draw_idle()
        self.after(50, self._update_visualiser)

    def _on_blend_change(self, changed_label, value):
        white_v = self._sliders["white"].get()
        pink_v = self._sliders["pink"].get()
        brown_v = self._sliders["brown"].get()
        self.player.set_blend(white_v, pink_v, brown_v)

    def on_volume(self, value):
        self.player.set_volume(value / 200)

    def _on_timer_change(self, minutes):
        self.timer_seconds = int(minutes) * 60 if minutes > 0 else 0
        self.player.set_timer(self.timer_seconds if self.timer_seconds > 0 else None)
        if self.timer_seconds == 0:
            self._cancel_countdown()
            self.timer_label.configure(text="")

    def _on_play_toggle(self):
        if self._is_playing():
            self._on_stop()
        else:
            self._on_play()

    def _is_playing(self):
        return self.play_btn.cget("text").startswith(stop)

    def _on_play(self):
        self.player.play()
        self._update_play_button(True)
        if self.timer_seconds > 0:
            self._start_countdown()

    def _on_stop(self):
        self.player.stop()
        self._cancel_countdown()
        self._update_play_button(False)
        self.timer_label.configure(text="")

    def _start_countdown(self):
        self._cancel_countdown()
        self._tick()

    def _tick(self):
        if self.timer_seconds <= 0:
            self._cancel_countdown()
            self.timer_label.configure(text="00:00")
            self._sliders["timer"].set(0)
            self._slider_frames["timer"].val_label.configure(text="0 min")
            self.player.stop()
            self._update_play_button(False)
            return
        mins, secs = divmod(self.timer_seconds, 60)
        self.timer_label.configure(text=f"{mins:02d}:{secs:02d}")
        minutes_left = max(0, self.timer_seconds // 60)
        self._sliders["timer"].set(minutes_left)
        self._slider_frames["timer"].val_label.configure(text=f"{minutes_left} min")
        self.timer_seconds -= 1
        self.timer_job = self.after(1000, self._tick)

    def _cancel_countdown(self):
        if self.timer_job is not None:
            self.after_cancel(self.timer_job)
            self.timer_job = None

    def _update_play_button(self, playing):
        suffix = "  (Ctrl+Space)"
        if playing:
            self.play_btn.configure(
                text=stop + suffix,
                fg_color=RED,
                hover_color="#8B0000",
                text_color=TEXT,
            )
        else:
            self.play_btn.configure(
                text=play + suffix,
                fg_color=SURFACE,
                hover_color=ACCENT,
                text_color=TEXT,
            )

    def _on_preset_selected(self, name):
        if name == no_preset_saved:
            return None
        presets = load()
        if name not in presets:
            return None
        data = presets[name]
        self._sliders[white].set(data[white])
        self._sliders[pink].set(data[pink])
        self._sliders[brown].set(data[brown])
        self._sliders["volume"].set(data["volume"])
        self._sliders["timer"].set(data["timer"])
        self._slider_frames[white].val_label.configure(text=f"{data[white]:.2f}")
        self._slider_frames[pink].val_label.configure(text=f"{data[pink]:.2f}")
        self._slider_frames[brown].val_label.configure(text=f"{data[brown]:.2f}")
        self._slider_frames["volume"].val_label.configure(text=f"{data['volume']:.2f}")
        self._slider_frames["timer"].val_label.configure(text=f"{int(data['timer'])} min")
        self.player.set_blend(data[white], data[pink], data[brown])
        self.player.set_volume(data[volume_tx] / 200)
        self.player.set_timer(data[timer_tx] * 60 if data[timer_tx] > 0 else None)
        self.timer_seconds = data["timer"] * 60 if data["timer"] > 0 else 0
        return None

    def _save_preset(self):
        dialog = ctk.CTkInputDialog(text="Name your preset:", title="Save Preset")
        name = dialog.get_input()
        if not name:
            return
        data = {
            "white": self._sliders["white"].get(),
            "pink": self._sliders["pink"].get(),
            "brown": self._sliders["brown"].get(),
            "volume": self._sliders["volume"].get(),
            "timer": self._sliders["timer"].get()
        }
        success, msg = save(name, data)
        messagebox.showinfo("Preset", msg)
        if success:
            presets = load()
            self.dropdown.configure(values=list(presets.keys()))
            self.dropdown.set(name)

    def _delete_preset(self):
        name = self.dropdown.get()
        if name == no_preset_saved:
            return
        success, msg = delete(name)
        messagebox.showinfo("Preset", msg)
        if success:
            presets = load()
            names = list(presets.keys()) or [no_preset_saved]
            self.dropdown.configure(values=names)
            self.dropdown.set(names[0])

    def _on_close(self):
        self.player.stop()
        self.destroy()

    def mainloop(self):
        super().mainloop()


def main():
    app = Dashboard()
    app.mainloop()


if __name__ == "__main__":
    main()