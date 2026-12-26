import streamlit as st
import config as cg
from sound_engine.sound_generator import NoisePlayer
from utils.preset_manager import load, save, delete

st.set_page_config(page_title=cg.title, layout="centered")

if "player" not in st.session_state:
    st.session_state.player = NoisePlayer()
if "playing" not in st.session_state:
    st.session_state.playing = False

player = st.session_state.player

st.warning("Closing the browser tab does not stop audio. Click Stop (or stop the server) to silence it.")

c1, c2, c3 = st.columns(3)
white = c1.slider("White", 0.0, 1.0, cg.white_weight, 0.01)
pink = c2.slider("Pink", 0.0, 1.0, cg.pink_weight, 0.01)
brown = c3.slider("Brown", 0.0, 1.0, cg.brown_weight, 0.01)

player.set_blend(white, pink, brown)

volume = st.slider("Volume", 0.0, 0.5, min(cg.volume, 0.5), 0.01)
player.set_volume(volume)

timer_min = st.slider("Timer (min)", 0, 60, 0, 1)
player.set_timer(timer_min * 60 if timer_min > 0 else None)

colp, cols = st.columns(2)
if colp.button("Play"):
    player.play()
    st.session_state.playing = True
if cols.button("Stop"):
    player.stop()
    st.session_state.playing = False

st.divider()
st.subheader("Presets")
presets = load()
names = list(presets.keys()) or [cg.no_preset_saved]
selected = st.selectbox("Preset", names)
if selected != cg.no_preset_saved and selected in presets:
    data = presets[selected]
    if st.button("Load preset"):
        player.set_blend(data["white"], data["pink"], data["brown"])
        player.set_volume(data["volume"])
        player.set_timer(data["timer"] * 60 if data["timer"] > 0 else None)
        st.success("Loaded")

pname = st.text_input("Preset name")
if st.button("Save preset"):
    data = {"white": white, "pink": pink, "brown": brown, "volume": volume, "timer": timer_min}
    ok, msg = save(pname, data)
    (st.success if ok else st.error)(msg)

if selected != cg.no_preset_saved:
    if st.button("Delete preset"):
        ok, msg = delete(selected)
        (st.success if ok else st.error)(msg)