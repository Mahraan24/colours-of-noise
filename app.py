import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
from config import *
from sound_engine.sound_generator import NoisePlayer
from utils.preset_manager import load, save, delete
from utils.ux_controls import make_divider, make_section_label, make_slider, make_play_button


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

        self._build()
        # stop audio when the window is closed
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build(self):
        ctk.CTkLabel(
            self, text=title, font=FONT_BOLD, text_color=TEXT
        ).pack(pady=(16, 4))

        make_divider(self)

        self._create_noise_section()

        make_divider(self)

        self._build_preset_section()

        make_play_button(self, self._on_play, self._on_stop).pack(pady=12)

        # close warning label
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
            self, "vol", 0, 0.5, min(volume, 0.5),
            on_change=self.on_volume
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

    def _on_blend_change(self, changed_label, value):
        white_v = self._sliders["white"].get()
        pink_v = self._sliders["pink"].get()
        brown_v = self._sliders["brown"].get()
        self.player.set_blend(white_v, pink_v, brown_v)

    def on_volume(self, value):
        self.player.set_volume(value)

    def _on_timer_change(self, minutes):
        self.player.set_timer(int(minutes) * 60 if minutes > 0 else None)

    def _on_play(self):
        self.player.play()

    def _on_stop(self):
        self.player.stop()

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
        self.player.set_volume(data[volume_tx])
        self.player.set_timer(data[timer_tx] * 60 if data[timer_tx] > 0 else None)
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