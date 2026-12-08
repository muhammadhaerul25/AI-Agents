"""
SSEAYP 2027 — Polewali Mandar Cultural Profile Video Reference Builder
Generates an exact, 100% Cue-Sheet-faithful audio & video reference from IMG_3894_Raw.MOV
so editors can listen, inspect, and duplicate every track, timing, fade, and level 1:1 in CapCut / Premiere / DaVinci.

Outputs written to 03_Video_Audio_Profile/Footage/Exports/Audio_Reference_Master/:
  1. SSEAYP_2027_Polewali_Mandar_Clean_Master.mp4      — Lossless video + exact 4-track mastered mix (-15 LUFS, <= -1.2 dBTP)
  2. SSEAYP_2027_Polewali_Mandar_Editor_Guide_HUD.mp4  — Same master + live per-row 4-track HUD overlay (files, dB, CapCut %, fades)
  3. stems/Track_A1_Original_and_Rebana.wav            — Synchronized Track A1 stem (00:00.00 - 01:48.43)
  4. stems/Track_A2_Music_BGM.wav                      — Synchronized Track A2 stem
  5. stems/Track_A3_Ambience_Ocean_Wind.wav            — Synchronized Track A3 stem
  6. stems/Track_A4_SFX_Impacts_Transitions.wav        — Synchronized Track A4 stem
  7. stems/Master_Mix_48kHz.wav                        — Full mastered stereo mix WAV
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FFMPEG = r"C:\Users\polma\AppData\Local\CapCut\Apps\9.3.0.3970\ffmpeg.exe"
REPO_ROOT = Path(__file__).resolve().parents[2]
PROFILE_DIR = REPO_ROOT / "03_Video_Audio_Profile"
ASSETS_DIR = PROFILE_DIR / "SSEAYP_2027_Audio_Assets"
RAW_VIDEO = PROFILE_DIR / "Footage" / "Raw" / "IMG_3894_Raw.MOV"
OUT_DIR = PROFILE_DIR / "Footage" / "Exports" / "Audio_Reference_Master"
STEMS_DIR = OUT_DIR / "stems"
FONTS_DIR = REPO_ROOT / "02_Guardians_of_Nusantara" / "shared" / "fonts"

TOTAL_DUR = 108.43  # Exact duration of IMG_3894_Raw.MOV (01:48.43)
SR = 48000


def run_ff(args: list[str], desc: str = "") -> subprocess.CompletedProcess:
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "warning", *args]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg failed ({desc}):\n{res.stderr}")
    return res


def asset(rel: str) -> str:
    p = ASSETS_DIR / rel
    if not p.exists():
        raise FileNotFoundError(f"Missing audio asset: {p}")
    return str(p)


def build_stem(clips: list[dict], out_wav: Path, stem_name: str):
    """
    Mix a list of timeline clips into one 48kHz stereo WAV of exact duration TOTAL_DUR.
    Each clip dict supports:
      src: path to audio/video file
      start: timeline placement in seconds
      ss: source trim start in seconds (default 0.0)
      dur: clip duration in seconds (optional; if None uses full source)
      vol_db: gain in dB (float or None)
      vol_expr: custom ffmpeg volume expression string (overrides vol_db)
      fade_in: seconds (default 0.0)
      fade_out: seconds (default 0.0)
      extra_af: extra ffmpeg audio filter chain placed before volume/fades
      loop_xfade: if True, loops clip twice with 0.2s acrossfade before trimming to dur
    """
    inputs: list[str] = []
    chains: list[str] = []
    labels: list[str] = []

    # Silent base bed guarantees exact TOTAL_DUR output length
    chains.append(f"anullsrc=channel_layout=stereo:sample_rate={SR},atrim=0:{TOTAL_DUR:.3f}[base]")
    labels.append("[base]")

    idx = 0
    for c_i, c in enumerate(clips):
        if c.get("loop_xfade"):
            # Two inputs of the same clip crossfaded by 0.2s for seamless Rebana loop (14.6s -> 29.0s)
            inputs += ["-i", c["src"], "-i", c["src"]]
            i1, i2 = idx, idx + 1
            idx += 2
            seg_lbl = f"c{c_i}"
            f_steps = [
                f"[{i1}:a]aresample={SR},aformat=sample_fmts=fltp:channel_layouts=stereo[{seg_lbl}a]",
                f"[{i2}:a]aresample={SR},aformat=sample_fmts=fltp:channel_layouts=stereo[{seg_lbl}b]",
                f"[{seg_lbl}a][{seg_lbl}b]acrossfade=d=0.20:c1=tri:c2=tri[{seg_lbl}raw]",
            ]
            src_tag = f"[{seg_lbl}raw]"
        else:
            inputs += ["-i", c["src"]]
            in_i = idx
            idx += 1
            seg_lbl = f"c{c_i}"
            f_steps = []
            src_tag = f"[{in_i}:a]"

        af: list[str] = [f"aresample={SR}", "aformat=sample_fmts=fltp:channel_layouts=stereo"]
        ss = c.get("ss", 0.0)
        dur = c.get("dur")
        if dur is not None:
            af.append(f"atrim=start={ss:.3f}:duration={dur:.3f}")
        elif ss > 0:
            af.append(f"atrim=start={ss:.3f}")
        af.append("asetpts=PTS-STARTPTS")

        if c.get("extra_af"):
            af.append(c["extra_af"])

        if c.get("vol_expr"):
            af.append(f"volume='{c['vol_expr']}':eval=frame")
        elif c.get("vol_db") is not None:
            af.append(f"volume={c['vol_db']:.2f}dB")

        fin = c.get("fade_in", 0.0)
        fout = c.get("fade_out", 0.0)
        if fin > 0:
            af.append(f"afade=t=in:st=0:d={fin:.3f}:curve=qsin")
        if fout > 0 and dur is not None:
            st_out = max(0.0, dur - fout)
            af.append(f"afade=t=out:st={st_out:.3f}:d={fout:.3f}:curve=qsin")

        delay_ms = int(round(c["start"] * 1000.0))
        if delay_ms > 0:
            af.append(f"adelay={delay_ms}|{delay_ms}")

        # Clamp strictly within TOTAL_DUR
        af.append(f"atrim=0:{TOTAL_DUR:.3f}")

        f_steps.append(f"{src_tag}{','.join(af)}[{seg_lbl}]")
        chains.extend(f_steps)
        labels.append(f"[{seg_lbl}]")

    mix_in = "".join(labels)
    chains.append(
        f"{mix_in}amix=inputs={len(labels)}:duration=first:dropout_transition=0:normalize=0,"
        f"atrim=0:{TOTAL_DUR:.3f},aresample={SR}[out]"
    )
    fc = ";".join(chains)

    run_ff(
        [*inputs, "-filter_complex", fc, "-map", "[out]", "-c:a", "pcm_s16le", "-ar", str(SR), "-ac", "2", str(out_wav)],
        desc=f"build stem {stem_name}",
    )
    print(f"Built stem: {out_wav.name}")


def build_all_audio_stems_and_master():
    STEMS_DIR.mkdir(parents=True, exist_ok=True)
    raw_str = str(RAW_VIDEO)

    # =========================================================================
    # TRACK A1 — Original Footage Audio & Focal Mandar Performance (Rebana/Vocal)
    # =========================================================================
    track_a1 = [
        # Row 1 (00:00-00:04.2): Original Garuda 50 Intro from IMG_3894_Raw.MOV (0 dB)
        {"src": raw_str, "start": 0.0, "ss": 0.0, "dur": 4.2, "vol_db": 0.0, "fade_out": 0.15},
        # Rows 7-12 (00:17.0-00:40.8): Rebana Parrawana looped cleanly w/ 0.2s crossfade (-14 dB)
        {
            "src": asset("02_Mandar_Traditional_Music/Rebana_Mandar/MUSIC_Cultural_Mandar_Rebana_Parrawana_Dokumenter.wav"),
            "start": 17.0,
            "ss": 0.0,
            "dur": 23.8,
            "loop_xfade": True,
            "vol_db": -14.0,
            "fade_in": 0.8,
            "fade_out": 2.3,
        },
        # Row 13 (00:41.0-00:47.6): Original Pakkalinda'daq live vocal directly from IMG_3894_Raw.MOV (+4 dB, BGM muted!)
        {
            "src": raw_str,
            "start": 41.0,
            "ss": 41.0,
            "dur": 6.6,
            "extra_af": "highpass=f=80,afftdn=nr=8:nf=-30,acompressor=threshold=-16dB:ratio=2.2:attack=10:release=120",
            "vol_db": 4.0,
            "fade_in": 0.12,
            "fade_out": 0.15,
        },
        # Row 14 + Row 15 tail (00:47.0-00:55.5): Authentic Mandar Rebana focal point (-9 dB, fades out 00:53-00:55.5)
        {
            "src": asset("02_Mandar_Traditional_Music/Rebana_Mandar/MUSIC_Cultural_Mandar_Rebana_Parrawana_Dokumenter.wav"),
            "start": 47.0,
            "ss": 0.0,
            "dur": 8.5,
            "vol_db": -9.0,
            "fade_in": 0.15,
            "fade_out": 2.5,
        },
        # Row 24b (01:37.6-01:48.43): Original Haerul Closing Dialogue directly from IMG_3894_Raw.MOV (+4.5 dB, HPF 80 Hz + light denoise)
        {
            "src": raw_str,
            "start": 97.6,
            "ss": 97.6,
            "dur": TOTAL_DUR - 97.6,
            "extra_af": "highpass=f=80,afftdn=nr=10:nf=-32,acompressor=threshold=-15dB:ratio=2.5:attack=8:release=120",
            "vol_db": 4.5,
            "fade_in": 0.12,
            "fade_out": 0.18,
        },
    ]

    # =========================================================================
    # TRACK A2 — Main Cinematic Music / BGM & Mandar Kacapi Support
    # =========================================================================
    discover = asset("01_Cinematic_Music/Opening_Atmosphere/MUSIC_Opening_Atmospheric_Discover_Mixkit.mp3")
    kacapi = asset("02_Mandar_Traditional_Music/Sayyang_Pattudu/MUSIC_Cultural_Mandar_Kacapi_Sayyang_Pattudu_Dokumenter.wav")
    classical = asset("01_Cinematic_Music/Cultural_Support/MUSIC_Cultural_Support_Classical_Vibes_4_Mixkit.mp3")
    driving = asset("01_Cinematic_Music/Maritime_Cinematic/MUSIC_Maritime_Cinematic_Driving_Ambition_Mixkit.mp3")
    rebecca = asset("01_Cinematic_Music/Closing_Emotion/MUSIC_Closing_Emotional_Rebecca_On_The_Shore_Mixkit.mp3")

    # Dynamic volume envelope for Driving Ambition Climax segment (01:27.0 -> 01:38.0 = 11.0s local t):
    #   0-2s (01:27-01:29 Build):   -15 dB -> -13 dB (0.178 -> 0.224)
    #   2-5s (01:29-01:32 Climax):  -13 dB (0.224)
    #   5-7s (01:32-01:34 Island):  -16 dB (-3 dB breath dip: 0.158)
    #   7-9.8s (01:34-01:36.8 Lift):-13.5 dB (0.211)
    #   9.8-11s: fade out 1.2s handled by afade
    climax_vol_expr = (
        "if(lt(t,2), 0.178+(0.224-0.178)*(t/2), "
        "if(lt(t,5), 0.224, "
        "if(lt(t,5.4), 0.224-(0.224-0.158)*((t-5)/0.4), "
        "if(lt(t,6.8), 0.158, "
        "if(lt(t,7.2), 0.158+(0.211-0.158)*((t-6.8)/0.4), 0.211)))))"
    )

    # Closing Rebecca envelope (01:37.5 -> 01:48.43 = 10.93s local t):
    #   0-8.7s (01:37.5-01:46.2 under Haerul speech): -23 dB (0.0708)
    #   8.7-10.1s (after '2027' -> +4 dB gentle swell): -23 dB -> -19 dB (0.0708 -> 0.112)
    #   10.1-10.93s: fade out handled by afade
    rebecca_vol_expr = (
        "if(lt(t,8.7), 0.0708, "
        "if(lt(t,10.0), 0.0708+(0.112-0.0708)*((t-8.7)/1.3), 0.112))"
    )

    track_a2 = [
        # Rows 1-6 (00:02.5-00:17.2): Discover (start @ 00:02 of track, Fade In 1.5s, -16 dB, Fade Out 1.7s)
        {"src": discover, "start": 2.5, "ss": 2.0, "dur": 14.7, "vol_db": -16.0, "fade_in": 1.5, "fade_out": 1.7},
        # Rows 7-12 (00:17.0-00:40.8): Kacapi Mandar supporting Rebana (-20 dB)
        {"src": kacapi, "start": 17.0, "ss": 0.0, "dur": 23.8, "vol_db": -20.0, "fade_in": 1.0, "fade_out": 2.3},
        # Rows 15-16 (00:53.0-01:00.0): Resolution Kacapi + Classical Vibes 4
        {"src": kacapi, "start": 53.0, "ss": 24.0, "dur": 7.0, "vol_db": -19.0, "fade_in": 1.0, "fade_out": 3.0},
        {"src": classical, "start": 53.0, "ss": 25.0, "dur": 7.0, "vol_db": -20.0, "fade_in": 1.0, "fade_out": 3.0},
        # Rows 17-19 (01:02.0-01:12.3): Driving Ambition opening pulse (0:00-0:10.3, -16 dB)
        {"src": driving, "start": 62.0, "ss": 0.0, "dur": 10.3, "vol_db": -16.0, "fade_in": 0.25, "fade_out": 0.35},
        # Rows 20-21 (01:12.0-01:22.4): Driving Ambition orchestral build (0:25-0:35.4, -14 dB)
        {"src": driving, "start": 72.0, "ss": 25.0, "dur": 10.4, "vol_db": -14.0, "fade_in": 0.30, "fade_out": 0.45},
        # Row 22 (01:22.0-01:27.4): Emotional Pause — Ducked -22 dB + LPF @ 1.2 kHz!
        {
            "src": driving,
            "start": 82.0,
            "ss": 35.0,
            "dur": 5.4,
            "extra_af": "lowpass=f=1200",
            "vol_db": -22.0,
            "fade_in": 0.40,
            "fade_out": 0.45,
        },
        # Rows 23a-23d (01:27.0-01:38.0): Build -> Climax -> Island Breath (-3 dB) -> Final Lift -> Fade Out 1.2s
        {
            "src": driving,
            "start": 87.0,
            "ss": 40.0,
            "dur": 11.0,
            "vol_expr": climax_vol_expr,
            "fade_in": 0.35,
            "fade_out": 1.2,
        },
        # Rows 24a-24b (01:37.5-01:48.43): Rebecca on the Shore (01:00-01:11, ducked -23 dB under speech, +4 dB rise @ 01:46.2)
        {
            "src": rebecca,
            "start": 97.5,
            "ss": 60.0,
            "dur": TOTAL_DUR - 97.5,
            "vol_expr": rebecca_vol_expr,
            "fade_in": 0.8,
            "fade_out": 0.85,
        },
    ]

    # =========================================================================
    # TRACK A3 — Ambience (Ocean Waves, Wind & Optional Procession Texture)
    # =========================================================================
    wind = asset("03_Sound_Effects/Ocean_and_Wind/SFX_Ambience_Wind_Blowing_Mixkit.wav")
    close_waves = asset("03_Sound_Effects/Ocean_and_Wind/SFX_Ambience_Close_Sea_Waves_Mixkit.wav")
    sea_loop = asset("03_Sound_Effects/Ocean_and_Wind/SFX_Ambience_Sea_Waves_Loop_Mixkit.wav")
    windy_sea = asset("03_Sound_Effects/Ocean_and_Wind/SFX_Ambience_Windy_Sea_Loop_Mixkit.wav")
    procession = asset("02_Mandar_Traditional_Music/Sayyang_Pattudu/MUSIC_Cultural_Mandar_Sayyang_Pattudu_Procession_Dokumenter.wav")

    track_a3 = [
        # Rows 3-4 (00:07-00:12.5): High-altitude drone wind (-28 dB)
        {"src": wind, "start": 7.0, "ss": 0.0, "dur": 5.5, "vol_db": -28.0, "fade_in": 0.5, "fade_out": 0.6},
        # Rows 5-6 (00:12-00:15.2): Subtle coastal waves (-24 dB)
        {"src": close_waves, "start": 12.0, "ss": 0.0, "dur": 3.2, "vol_db": -24.0, "fade_in": 0.8, "fade_out": 1.0},
        # Rows 10-11 (00:29-00:37.5): Subtle authentic Sayyang Pattu'du procession ambience (-25 dB)
        {"src": procession, "start": 29.0, "ss": 0.0, "dur": 8.5, "vol_db": -25.0, "fade_in": 1.0, "fade_out": 1.2},
        # Rows 17-18 (01:02-01:09.5): Open-sea waves (-25 dB)
        {"src": sea_loop, "start": 62.0, "ss": 0.0, "dur": 7.5, "vol_db": -25.0, "fade_in": 0.8, "fade_out": 0.8},
        # Row 19 (01:09-01:12.5): Beach walk Close Sea Waves (-24 dB)
        {"src": close_waves, "start": 69.0, "ss": 4.0, "dur": 3.5, "vol_db": -24.0, "fade_in": 0.5, "fade_out": 0.5},
        # Rows 20-21 (01:12-01:22.4): Windy Sea Loop (-25 dB)
        {"src": windy_sea, "start": 72.0, "ss": 0.0, "dur": 10.4, "vol_db": -25.0, "fade_in": 0.5, "fade_out": 0.5},
        # Row 22 (01:22-01:27.4): Emotional Pause Close Sea Waves (-21 dB) + soft wind (-30 dB)
        {"src": close_waves, "start": 82.0, "ss": 10.0, "dur": 5.4, "vol_db": -21.0, "fade_in": 0.5, "fade_out": 0.5},
        {"src": wind, "start": 82.0, "ss": 10.0, "dur": 5.4, "vol_db": -30.0, "fade_in": 0.5, "fade_out": 0.5},
        # Rows 23a-23b (01:27-01:32.5): Climax Windy Sea Loop (-24 dB)
        {"src": windy_sea, "start": 87.0, "ss": 12.0, "dur": 5.5, "vol_db": -24.0, "fade_in": 0.5, "fade_out": 0.6},
        # Rows 23c-23d (01:32-01:37.8): Gentle Sea Waves Loop (-25 dB)
        {"src": sea_loop, "start": 92.0, "ss": 10.0, "dur": 5.8, "vol_db": -25.0, "fade_in": 0.5, "fade_out": 0.8},
        # Row 24b (01:38-01:48.43): Very gentle shoreline waves under closing dialogue (-30 dB)
        {"src": close_waves, "start": 98.0, "ss": 15.0, "dur": TOTAL_DUR - 98.0, "vol_db": -30.0, "fade_in": 0.8, "fade_out": 1.0},
    ]

    # =========================================================================
    # TRACK A4 — SFX Impacts, Risers & Transitions
    # =========================================================================
    open_impact = asset("03_Sound_Effects/Cinematic_Impacts/SFX_Opening_Cinematic_Impact_Mixkit.mp3")
    fast_whoosh = asset("03_Sound_Effects/Risers_and_Whooshes/SFX_Transition_Fast_Whoosh_Mixkit.wav")
    riser = asset("03_Sound_Effects/Risers_and_Whooshes/SFX_Transition_Trailer_Riser_Mixkit.wav")
    wind_swoosh = asset("03_Sound_Effects/Risers_and_Whooshes/SFX_Transition_Wind_Swoosh_Mixkit.wav")
    orch_swell = asset("03_Sound_Effects/Transitions/SFX_Transition_Epic_Orchestra_Swell_Mixkit.wav")
    maritime_impact = asset("03_Sound_Effects/Cinematic_Impacts/SFX_Maritime_Trailer_Epic_Impact_Mixkit.wav")
    climax_impact = asset("03_Sound_Effects/Cinematic_Impacts/SFX_Climax_Whoosh_Deep_Impact_Mixkit.mp3")

    track_a4 = [
        # Row 1 (00:00.0): Opening impact (-22 dB, layered subtly under Garuda 50 sting)
        {"src": open_impact, "start": 0.0, "ss": 0.0, "dur": 3.5, "vol_db": -22.0, "fade_out": 0.8},
        # Row 3 (00:07.0): Light air whoosh (-24 dB)
        {"src": fast_whoosh, "start": 7.0, "ss": 0.0, "dur": 1.3, "vol_db": -24.0},
        # Row 6 (00:14.43-00:17.0): Documentary-restrained Trailer Riser peaking cleanly @ 00:17 (-18 dB)
        {"src": riser, "start": 14.43, "ss": 0.0, "dur": 2.57, "vol_db": -18.0, "fade_in": 0.3, "fade_out": 0.12},
        # Row 16 (00:57.0-01:02.2): Wind Swoosh @ batik zoom (-16 dB) + Orchestra Swell peaking @ 01:02 (-14 dB)
        {"src": wind_swoosh, "start": 57.0, "ss": 0.0, "dur": 1.45, "vol_db": -16.0},
        {"src": orch_swell, "start": 57.0, "ss": 1.8, "dur": 5.3, "vol_db": -14.5, "fade_in": 0.5, "fade_out": 0.4},
        # Row 17 (01:02.0): Restrained maritime downbeat impact (-18 dB)
        {"src": maritime_impact, "start": 62.0, "ss": 0.0, "dur": 4.2, "vol_db": -18.0, "fade_out": 0.6},
        # Row 20 (01:12.0): Restrained maritime build impact (-18 dB)
        {"src": maritime_impact, "start": 72.0, "ss": 0.0, "dur": 4.2, "vol_db": -18.0, "fade_out": 0.6},
        # Row 23a (01:26.93-01:29.0): Climax Trailer Riser (-16 dB)
        {"src": riser, "start": 86.93, "ss": 0.5, "dur": 2.07, "vol_db": -16.0, "fade_in": 0.2, "fade_out": 0.08},
        # Row 23b (01:29.0): STRONGEST ACCENT — Climax Whoosh Deep Impact (-12 dB)
        {"src": climax_impact, "start": 89.0, "ss": 0.0, "dur": 4.0, "vol_db": -12.0, "fade_out": 0.5},
        # Row 24a (01:37.0): Subtle transition whoosh into closing (-28 dB)
        {"src": fast_whoosh, "start": 97.0, "ss": 0.0, "dur": 1.3, "vol_db": -28.0},
    ]

    p_a1 = STEMS_DIR / "Track_A1_Original_and_Rebana.wav"
    p_a2 = STEMS_DIR / "Track_A2_Music_BGM.wav"
    p_a3 = STEMS_DIR / "Track_A3_Ambience_Ocean_Wind.wav"
    p_a4 = STEMS_DIR / "Track_A4_SFX_Impacts_Transitions.wav"

    build_stem(track_a1, p_a1, "A1")
    build_stem(track_a2, p_a2, "A2")
    build_stem(track_a3, p_a3, "A3")
    build_stem(track_a4, p_a4, "A4")

    # Combine 4 stems into raw sum WAV
    raw_sum = STEMS_DIR / "_tmp_raw_sum.wav"
    run_ff(
        [
            "-i", str(p_a1), "-i", str(p_a2), "-i", str(p_a3), "-i", str(p_a4),
            "-filter_complex",
            f"[0:a][1:a][2:a][3:a]amix=inputs=4:duration=first:dropout_transition=0:normalize=0,"
            f"alimiter=limit=-1.2dB:level=false,atrim=0:{TOTAL_DUR:.3f}[m]",
            "-map", "[m]", "-c:a", "pcm_s16le", "-ar", str(SR), "-ac", "2", str(raw_sum),
        ],
        desc="sum 4 stems",
    )

    # Measure loudness (Pass 1) and apply transparent two-pass loudnorm to -15.0 LUFS / -1.2 dBTP
    p1 = subprocess.run(
        [FFMPEG, "-hide_banner", "-i", str(raw_sum), "-af", "loudnorm=I=-15.0:TP=-1.2:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    jm = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.S)
    master_wav = STEMS_DIR / "Master_Mix_48kHz.wav"
    if jm:
        stats = json.loads(jm.group(0))
        print(f"Pre-master loudness: I={stats['input_i']} LUFS, TP={stats['input_tp']} dBTP, LRA={stats['input_lra']} LU")
        ln = (
            f"loudnorm=I=-15.0:TP=-1.2:LRA=11:linear=true:"
            f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
            f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
            f"offset={stats['target_offset']},alimiter=limit=-1.1dB:level=false"
        )
        run_ff(["-i", str(raw_sum), "-af", ln, "-c:a", "pcm_s16le", "-ar", str(SR), "-ac", "2", str(master_wav)], desc="two-pass loudnorm master")
    else:
        shutil.copy2(raw_sum, master_wav)
    raw_sum.unlink(missing_ok=True)

    # Verify final mastered loudness
    pv = subprocess.run(
        [FFMPEG, "-hide_banner", "-i", str(master_wav), "-af", "loudnorm=I=-15.0:TP=-1.2:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    jmv = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", pv.stderr, re.S)
    if jmv:
        st2 = json.loads(jmv.group(0))
        print(f"FINAL MASTER LOUDNESS: I={st2['input_i']} LUFS | True Peak={st2['input_tp']} dBTP | LRA={st2['input_lra']} LU")

    return master_wav


# =============================================================================
# TIMELINE HUD METADATA (24 Rows / 28 Segments matching Panduan_Urutan_Edit_Audio_Per_Row.md)
# =============================================================================
HUD_ROWS = [
    (0.0, 4.0, "ROW 1  |  SCENE 1", "00:00 – 00:04", "A. OPENING — Garuda 50 Intro",
     "ORIGINAL_Garuda50_Intro (0 dB / 100%)",
     "Discover (src 00:02) Fade In 1.5s @ 00:02.5 (-16 dB / 25%)",
     "—",
     "Opening_Cinematic_Impact @ 00:00.0 (-22 dB / 15%)"),
    (4.0, 7.0, "ROW 2  |  SCENE 2", "00:04 – 00:07", "A. OPENING — Delegate Welcoming Gesture",
     "(Mute original)",
     "Continue: Discover (-16 dB / 25%)",
     "—",
     "—"),
    (7.0, 9.0, "ROW 3  |  SCENE 3", "00:07 – 00:09", "A. OPENING — Drone Patung Selamat Datang Polman",
     "(Mute original)",
     "Continue: Discover (-16 dB / 25%)",
     "Wind_Blowing Fade In 0.5s (-28 dB / 8%)",
     "Fast_Whoosh @ 00:07.0 (-24 dB / 15%)"),
    (9.0, 12.0, "ROW 4  |  SCENE 4", "00:09 – 00:12", "A. OPENING — Drone Polewali Mandar Urban Area",
     "(Mute original)",
     "Continue: Discover (-16 dB / 25%)",
     "Continue: Wind_Blowing (-28 dB / 8%)",
     "—"),
    (12.0, 14.0, "ROW 5  |  SCENE 5", "00:12 – 00:14", "A. OPENING — Drone View of Mandar Waters",
     "(Mute original)",
     "Continue: Discover (-16 dB / 25%)",
     "Close_Sea_Waves Fade In 0.8s (-24 dB / 12%)",
     "—"),
    (14.0, 17.0, "ROW 6  |  SCENE 6", "00:14 – 00:17", "A. OPENING -> B. CULTURAL — Sayyang Pattu'du Statue",
     "(Mute original)",
     "Discover Fade Out 00:15.5–00:17.2",
     "Close_Sea_Waves Fade Out @ 00:15.0",
     "Trailer_Riser 00:14.5–00:17.0 (-18 dB / 20%)"),
    (17.0, 20.0, "ROW 7  |  SCENE 7", "00:17 – 00:20", "B. SAYYANG PATTU'DU — Two Women Walking to Horse",
     "Rebana_Parrawana Fade In 0.8s (-14 dB / 30%)",
     "Kacapi_Sayyang_Pattudu Fade In 1.0s (-20 dB / 18%)",
     "(Ocean ambience off)",
     "—"),
    (20.0, 26.0, "ROW 8  |  SCENE 8", "00:20 – 00:26", "B. SAYYANG PATTU'DU — Participants Mounting Horse",
     "Continue: Rebana_Parrawana (-14 dB / 30%)",
     "Continue: Kacapi_Sayyang_Pattudu (-20 dB / 18%)",
     "—",
     "—"),
    (26.0, 29.0, "ROW 9  |  SCENE 9", "00:26 – 00:29", "B. SAYYANG PATTU'DU — Delegate Walking Toward Statue",
     "Continue: Rebana_Parrawana (-14 dB / 30%)",
     "Continue: Kacapi_Sayyang_Pattudu (-20 dB / 18%)",
     "—",
     "—"),
    (29.0, 33.0, "ROW 10  |  SCENE 10", "00:29 – 00:33", "B. SAYYANG PATTU'DU — Horse with Two Riders",
     "Loop Rebana_Parrawana (0.2s crossfade, -14 dB / 30%)",
     "Continue: Kacapi_Sayyang_Pattudu (-20 dB / 18%)",
     "Sayyang_Pattudu_Procession (-25 dB / 10%)",
     "—"),
    (33.0, 37.0, "ROW 11  |  SCENE 11", "00:33 – 00:37", "B. SAYYANG PATTU'DU — Second Horse Shot",
     "Continue: Rebana_Parrawana (-14 dB / 30%)",
     "Continue: Kacapi_Sayyang_Pattudu (-20 dB / 18%)",
     "Continue: Procession Ambience (-25 dB / 10%)",
     "—"),
    (37.0, 41.0, "ROW 12  |  SCENE 12", "00:37 – 00:41", "B. SAYYANG PATTU'DU — Delegate Around Statue (Clean Out)",
     "Rebana Fade Out 00:38.5–00:40.8 -> CLEAN 00:41",
     "Kacapi Fade Out 00:38.5–00:40.8 -> CLEAN 00:41",
     "Procession Fade Out by 00:37.5",
     "—"),
    (41.0, 47.0, "ROW 13  |  SCENE 13", "00:41 – 00:47", "C. LIVE PERFORMANCE — Pakkalinda'daq Performer",
     "ORIGINAL_Pakkalindadaq LIVE (+4 dB / 130%, HPF 80Hz)",
     "MUTED — ZERO BGM!",
     "MUTED — Preserve Authentic Vocal",
     "—"),
    (47.0, 53.0, "ROW 14  |  SCENE 14", "00:47 – 00:53", "C. LIVE PERFORMANCE — Mandar Rebana Player",
     "Rebana_Parrawana FOCAL (-9 dB / 45%, 6s)",
     "MUTED — NO COMPETING DRUMS!",
     "MUTED",
     "—"),
    (53.0, 57.0, "ROW 15  |  SCENE 15", "00:53 – 00:57", "D. RESOLUTION — Closing Shot of Sayyang Pattu'du",
     "Rebana tail Fade Out 00:53.0–00:55.5",
     "Kacapi (-19 dB / 20%) + Classical_Vibes_4 (-20 dB / 18%)",
     "—",
     "—"),
    (57.0, 62.0, "ROW 16  |  SCENE 16", "00:57 – 01:02", "D. SANDEQ TRANSITION — Batik Motif Zoom -> Real Sandeq",
     "(Mute original)",
     "Kacapi & Classical Fade Out 00:57–01:00",
     "—",
     "Wind_Swoosh @ 00:57 (-16 dB) + Orchestra_Swell 00:57–01:02 (-14.5 dB)"),
    (62.0, 65.0, "ROW 17  |  SCENE 17", "01:02 – 01:05", "E. SANDEQ MARITIME — Drone Boats Preparing to Sail",
     "(Mute original)",
     "Driving_Ambition START @ 00:00 (-16 dB / 25%)",
     "Sea_Waves_Loop Fade In 0.8s (-25 dB / 10%)",
     "Maritime_Trailer_Epic_Impact @ 01:02.0 (-18 dB / 18%)"),
    (65.0, 69.0, "ROW 18  |  SCENE 18", "01:05 – 01:09", "E. SANDEQ MARITIME — Multiple Sandeq Sailing",
     "(Mute original)",
     "Continue: Driving_Ambition (src 00:03–00:07, -16 dB / 25%)",
     "Continue: Sea_Waves_Loop (-25 dB / 10%)",
     "—"),
    (69.0, 72.0, "ROW 19  |  SCENE 19", "01:09 – 01:12", "E. SANDEQ MARITIME — Delegate Walking Along Beach",
     "(Mute original)",
     "Continue: Driving_Ambition (src 00:07–00:10, -16 dB / 25%)",
     "Crossfade -> Close_Sea_Waves (-24 dB / 12%)",
     "—"),
    (72.0, 78.0, "ROW 20  |  SCENE 20", "01:12 – 01:18", "E. SANDEQ MARITIME — Drone Sandeq Maneuvering",
     "(Mute original)",
     "CUT/XFADE Driving_Ambition -> src 00:25 (-14 dB / 30%)",
     "Windy_Sea_Loop (-25 dB / 10%)",
     "Maritime_Trailer_Epic_Impact @ 01:12.0 (-18 dB / 18%)"),
    (78.0, 82.0, "ROW 21  |  SCENE 21", "01:18 – 01:22", "E. SANDEQ MARITIME — Drone Zoom-In Sailing Sandeq",
     "(Mute original)",
     "Continue: Driving_Ambition (src 00:31–00:35, -14 dB / 30%)",
     "Continue: Windy_Sea_Loop (-25 dB / 10%)",
     "—"),
    (82.0, 87.0, "ROW 22  |  SCENE 22", "01:22 – 01:27", "F. EMOTIONAL PAUSE — Delegate Facing the Sea",
     "(Mute original)",
     "DUCK Driving_Ambition -8 dB (-22 dB / 12%) + LPF 1.2 kHz",
     "Close_Sea_Waves (-21 dB / 14%) + Wind (-30 dB)",
     "—"),
    (87.0, 89.0, "ROW 23a  |  SCENE 23", "01:27 – 01:29", "G. CLIMAX BUILD — Zoom-In on Sailing Sandeq",
     "(Mute original)",
     "Release LPF -> Driving_Ambition src 00:40 (-15 dB / 28%)",
     "Windy_Sea_Loop (-24 dB / 12%)",
     "Trailer_Riser 01:27–01:29 (-16 dB / 20%)"),
    (89.0, 92.0, "ROW 23b  |  SCENE 24", "01:29 – 01:32", "G. MAIN CLIMAX — Wide Drone Dozens of Sandeq Sailing",
     "(Mute original)",
     "Driving_Ambition FULL CLIMAX src 00:42 (-13 dB / 32%)",
     "Continue: Windy_Sea_Loop (-24 dB / 12%)",
     "STRONGEST HIT: Climax_Whoosh_Deep_Impact @ 01:29.0 (-12 dB / 28%)"),
    (92.0, 94.0, "ROW 23c  |  SCENE 25", "01:32 – 01:34", "G. CLIMAX BREATH — Island in the Sea",
     "(Mute original)",
     "Brief Dip -3 dB: Driving_Ambition (-16 dB / 24%)",
     "Sea_Waves_Loop (-25 dB / 10%)",
     "—"),
    (94.0, 97.0, "ROW 23d  |  SCENE 26", "01:34 – 01:37", "G. FINAL LIFT — Last Sandeq Sailing Shot",
     "(Mute original)",
     "Lift (-13.5 dB / 30%), Fade Out 1.2s @ 01:36.8–01:38.0",
     "Sea_Waves_Loop Fade Out by 01:37.8",
     "—"),
    (97.0, 98.0, "ROW 24a  |  SCENE 27", "01:37 – 01:38", "H. CLOSING TRANSITION — Preparing Closing Speech",
     "(Prepare closing dialogue)",
     "Rebecca_On_The_Shore (src 01:00) Fade In @ 01:37.5",
     "—",
     "Subtle Fast_Whoosh @ 01:37.0 (-28 dB / 10%)"),
    (98.0, TOTAL_DUR, "ROW 24b  |  SCENE 28", "01:38 – 01:48", "H. CLOSING STATEMENT — Haerul Closing Dialogue",
     "ORIGINAL_Closing_Dialogue (+4.5 dB / 130%, HPF 80Hz + Denoise)",
     "Rebecca (-23 dB / 10%) -> +4 dB Swell @ 01:46.2 -> Fade Out",
     "Close_Sea_Waves (-30 dB / 6%)",
     "—"),
]


def render_hud_card(row: tuple, out_png: Path):
    """Render a sleek 1920x216 translucent Garuda 50 Editor Reference HUD bar (zero clutter over center action)."""
    t0, t1, tag, tc, title, a1, a2, a3, a4 = row
    W, H = 1920, 216
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Frosted Deep Navy translucent glass card (#0C2238 @ 88% alpha) with Anniversary Gold top accent bar
    # NOTE: Pillow ImageDraw on RGBA overwrites alpha directly (replace mode), so every shape/text drawn
    # on top of the card uses alpha >= 224 to prevent punching transparent holes through the glass card.
    d.rounded_rectangle([24, 8, W - 24, H - 14], radius=16, fill=(12, 34, 56, 224), outline=(217, 164, 65, 235), width=2)
    d.rectangle([26, 54, W - 26, 56], fill=(122, 102, 62, 232))

    f_bold = ImageFont.truetype(str(FONTS_DIR / "Montserrat-700.ttf"), 20)
    f_med = ImageFont.truetype(str(FONTS_DIR / "Montserrat-600.ttf"), 18)
    f_lbl = ImageFont.truetype(str(FONTS_DIR / "Montserrat-700.ttf"), 15)
    f_val = ImageFont.truetype(str(FONTS_DIR / "Montserrat-500.ttf"), 16)
    f_val_sm = ImageFont.truetype(str(FONTS_DIR / "Montserrat-500.ttf"), 14)

    # Header bar: Crimson Row Pill + Gold Timecode + White Section Title + Progress bar
    d.rounded_rectangle([40, 16, 286, 46], radius=8, fill=(186, 28, 36, 255), outline=(217, 164, 65, 255), width=1)
    d.text((54, 21), tag, font=f_lbl, fill=(255, 255, 255, 255))
    d.text((304, 19), tc, font=f_bold, fill=(217, 164, 65, 255))
    d.text((466, 20), title, font=f_med, fill=(255, 255, 255, 255))

    # Mini timeline progress bar on top-right
    bar_x1, bar_x2, bar_y = W - 280, W - 44, 28
    d.rounded_rectangle([bar_x1, bar_y, bar_x2, bar_y + 8], radius=4, fill=(40, 68, 96, 232))
    px1 = bar_x1 + int((bar_x2 - bar_x1) * (t0 / TOTAL_DUR))
    px2 = max(px1 + 6, bar_x1 + int((bar_x2 - bar_x1) * (t1 / TOTAL_DUR)))
    d.rounded_rectangle([bar_x1, bar_y, px2, bar_y + 8], radius=4, fill=(217, 164, 65, 240))
    d.rounded_rectangle([px1, bar_y - 2, px2, bar_y + 10], radius=4, fill=(255, 255, 255, 255))

    # 2x2 Grid of 4 Audio Tracks (A1, A2, A3, A4)
    tracks = [
        ("A1  ORIG / FOCAL", a1, (244, 102, 102, 255), 42, 70, 730),
        ("A2  MUSIC / BGM", a2, (242, 192, 82, 255), 42, 134, 730),
        ("A3  AMBIENCE", a3, (112, 202, 240, 255), 980, 70, 710),
        ("A4  SFX / IMPACT", a4, (170, 228, 136, 255), 980, 134, 710),
    ]
    for lbl, val, accent, x0, y0, max_w in tracks:
        is_empty = (val.strip() in ("—", "(Mute original)", "MUTED"))
        pill_bg = (24, 54, 86, 242) if not is_empty else (18, 42, 68, 226)
        pill_col = accent if not is_empty else (130, 152, 174, 238)
        d.rounded_rectangle([x0, y0, x0 + 168, y0 + 28], radius=6, fill=pill_bg, outline=pill_col, width=1)
        d.text((x0 + 10, y0 + 5), lbl, font=f_lbl, fill=pill_col)
        txt_col = (248, 250, 252, 255) if not is_empty else (164, 182, 200, 238)
        use_font = f_val if d.textlength(val, font=f_val) <= max_w else f_val_sm
        y_off = 5 if use_font is f_val else 6
        d.text((x0 + 180, y0 + y_off), val, font=use_font, fill=txt_col)

    img.save(out_png, "PNG")


def pick_h264_encoder() -> list[str]:
    """Test fast hardware H.264 encoder, falling back cleanly if unavailable."""
    for enc, extra in [
        ("h264_nvenc", ["-preset", "p4", "-cq", "20"]),
        ("h264_qsv", ["-global_quality", "21"]),
        ("h264_amf", ["-quality", "balanced", "-qp_i", "20", "-qp_p", "20"]),
        ("h264_mf", ["-b:v", "12M"]),
        ("mpeg4", ["-q:v", "3"]),
    ]:
        test = subprocess.run(
            [FFMPEG, "-y", "-hide_banner", "-f", "lavfi", "-i", "color=c=black:s=320x180:d=0.2", "-c:v", enc, *extra, "-f", "mp4", "-movflags", "frag_keyframe+empty_moov", "-"],
            capture_output=True,
        )
        if test.returncode == 0:
            print(f"Selected video encoder for HUD guide: {enc}")
            return ["-c:v", enc, *extra]
    raise RuntimeError("No working H.264/MPEG4 encoder found in ffmpeg!")


def render_clean_and_hud_videos(master_wav: Path, hud_only: bool = False):
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    clean_mp4 = OUT_DIR / "SSEAYP_2027_Polewali_Mandar_Clean_Master.mp4"
    if not hud_only:
        # 1. CLEAN MASTER VIDEO (lossless video stream copy + AAC 320k mastered 4-track audio)
        run_ff(
            [
                "-i", str(RAW_VIDEO),
                "-i", str(master_wav),
                "-map", "0:v:0",
                "-map", "1:a:0",
                "-c:v", "copy",
                "-c:a", "aac", "-b:a", "320k", "-ar", str(SR),
                "-movflags", "+faststart",
                "-shortest",
                str(clean_mp4),
            ],
            desc="mux Clean Master MP4",
        )
        print("Saved Clean Master Reference:", clean_mp4)

    # 2. EDITOR GUIDE HUD VIDEO (renders 28 timed HUD PNGs -> overlay at bottom of 1920x1080)
    hud_mp4 = OUT_DIR / "SSEAYP_2027_Polewali_Mandar_Editor_Guide_HUD.mp4"
    with tempfile.TemporaryDirectory(prefix="sseayp_hud_") as tmp:
        tmp_dir = Path(tmp)
        concat_lines = []
        for i, row in enumerate(HUD_ROWS):
            png_p = tmp_dir / f"hud_{i:02d}.png"
            render_hud_card(row, png_p)
            dur = max(0.1, row[1] - row[0])
            p_str = str(png_p).replace("\\", "/")
            concat_lines.append(f"file '{p_str}'")
            concat_lines.append(f"duration {dur:.3f}")
        # FFmpeg concat demuxer requires repeating the final file entry
        last_str = str(tmp_dir / f"hud_{len(HUD_ROWS) - 1:02d}.png").replace("\\", "/")
        concat_lines.append(f"file '{last_str}'")

        concat_txt = tmp_dir / "hud_concat.txt"
        concat_txt.write_text("\n".join(concat_lines), encoding="utf-8")

        v_enc = pick_h264_encoder()
        run_ff(
            [
                "-i", str(RAW_VIDEO),
                "-f", "concat", "-safe", "0", "-i", str(concat_txt),
                "-i", str(master_wav),
                "-filter_complex", "[0:v][1:v]overlay=0:H-h:eof_action=pass,format=yuv420p[vout]",
                "-map", "[vout]",
                "-map", "2:a:0",
                *v_enc,
                "-r", "30",
                "-c:a", "aac", "-b:a", "320k", "-ar", str(SR),
                "-movflags", "+faststart",
                "-shortest",
                str(hud_mp4),
            ],
            desc="render Editor Guide HUD MP4",
        )
    print("Saved Editor Guide HUD Reference:", hud_mp4)
    return clean_mp4, hud_mp4


def main():
    hud_only = "--hud-only" in sys.argv
    if hud_only:
        master_wav = STEMS_DIR / "Master_Mix_48kHz.wav"
        if not master_wav.exists():
            raise FileNotFoundError(f"Master mix not found for --hud-only: {master_wav}")
        render_clean_and_hud_videos(master_wav, hud_only=True)
        print("HUD VIDEO RE-RENDER COMPLETE!")
    else:
        master_wav = build_all_audio_stems_and_master()
        render_clean_and_hud_videos(master_wav, hud_only=False)
        print("ALL VIDEO REFERENCES & 4-TRACK STEMS COMPLETE!")


if __name__ == "__main__":
    main()
