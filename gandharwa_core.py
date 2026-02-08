#!/usr/bin/env python3



import sys







import subprocess







import shlex







import logging







import datetime







import os







import time







import threading







import queue







import random







import re







import shutil







import math







import traceback















# Thread Safety Lock







STATE_LOCK = threading.Lock()















try:







    import serial







    import serial.tools.list_ports







    HAS_SERIAL = True







except ImportError:







    HAS_SERIAL = False















class HardwareBridge:







    def __init__(self, parent_synth, port=None, baud=9600, simulate=False):







        self.synth = parent_synth







        self.port = port







        self.baud = baud







        self.simulate = simulate







        self.running = True







        self.thread = threading.Thread(target=self._run_loop, daemon=True)







        self.serial_conn = None















    def start(self):







        if not self.simulate and not HAS_SERIAL: return







        if not self.simulate:







            if not self.port:







                ports = list(serial.tools.list_ports.comports())







                if ports: self.port = ports[0].device







                else: self.simulate = True







        if not self.simulate:







            try:







                self.serial_conn = serial.Serial(self.port, self.baud, timeout=1)







                print(f"[HARDWARE] Connected to {self.port}", flush=True)







            except: self.simulate = True







        self.thread.start()















    def stop(self):







        self.running = False







        if self.serial_conn: self.serial_conn.close()















    def _run_loop(self):







        while self.running:







            try:







                line = ""







                if self.simulate:







                    time.sleep(2.0)







                    mock = random.choice(['POT_DUR', 'POT_GENRE'])







                    val = random.randint(0, 1023)







                    line = f"{mock}:{val}"







                else:







                    if self.serial_conn and self.serial_conn.in_waiting:







                        line = self.serial_conn.readline().decode('utf-8').strip()







                if line: self._process_data(line)







            except: time.sleep(0.1)















    def _process_data(self, line):







        if ':' not in line: return







        key, val_str = line.split(':', 1)







        try: val = int(val_str)







        except: return







        with STATE_LOCK:







            if key == 'POT_DUR':







                self.synth.bpm = int(60 + (val/1023.0)*80)







            elif key == 'POT_GENRE':







                g = list(self.synth.GENRE_DNA.keys())







                new_genre = g[int((val/1024.0)*len(g))]







                if new_genre != self.synth.current_genre:







                    self.synth.set_genre(new_genre)















class GandharwaSynth:







    """







    Gandharwa v17.0: Studio Quality







    Features: Sidechain, Arpeggio, Cinematic FX, Humanization, Mastering







    """







    CHROMATIC_SCALE = [261.63, 277.18, 293.66, 311.13, 329.63, 349.23, 369.99, 392.00, 415.30, 440.00, 466.16, 493.88]







   







    SCALES_BASE = {







        'pelog':   {'Ji': 262, 'Ro': 285, 'Lu': 310, 'Pat': 340, 'Ma': 395, 'Nem': 430, 'Pi': 470},







        'slendro': {'Ji': 262, 'Ro': 300, 'Lu': 345, 'Ma': 395, 'Nem': 455},







        'drone_low': {'Gong': 65, 'Bass': 130}







    }







   







    GENRE_DNA = {







        'Pop-Ethnic':   {'bpm': 100, 'inst': 'Sine', 'scale': 'pelog'},







        'Lo-fi-Ethnic': {'bpm': 110, 'inst': 'Pluck', 'scale': 'slendro'},







        'Cinematic':    {'bpm': 70,  'inst': 'Sine', 'scale': 'pelog'}







    }















    MOTIF_LIBRARY = {







        'Sekaten': ['Ji', 'Ro', 'Lu', '.', 'Ji', 'Ro', 'Lu', '.'],







        'Suling': ['Lu', 'Ma', 'Nem', 'Ma', 'Lu', '.', 'Ro', 'Ji'],







        'Munggang': ['Ji', '.', 'Ji', '.', 'Ro', '.', 'Lu', '.'],







        'Mataraman': ['Nem', 'Pi', 'Nem', 'Ma', 'Lu', 'Ro', 'Ji', 'Ro'],







        'Manyura': ['Ji', 'Ro', 'Ji', 'Nem', 'Ji', 'Ro', 'Lu', 'Ma'],







        'Sembilan': ['Lu', 'Ro', 'Ji', '.', 'Nem', 'Ma', 'Lu', 'Ro'],







        'Galong': ['Ji', 'Ji', 'Ro', 'Ro', 'Lu', 'Ma', 'Nem', '.'],







        'Kidung': ['Nem', 'Ma', 'Lu', 'Ro', 'Ji', 'Nem', 'Pi', 'Nem'],







        'River': ['Ji', 'Ro', 'Lu', 'Ma', 'Lu', 'Ro', 'Ji', '.'],







        'Mountain': ['Gong', '.', 'Ji', '.', 'Ro', '.', 'Lu', '.']







    }















    MARKOV_TRANSITIONS = {







        'Ji': ['Ro']*5 + ['Lu']*2 + ['Nem']*1 + ['Ji']*2,







        'Ro': ['Lu']*5 + ['Ji']*2 + ['Ma']*1 + ['Ro']*2,







        'Lu': ['Ma']*5 + ['Pat']*2 + ['Ro']*1 + ['Lu']*2,







        'Pat': ['Ma']*4 + ['Lu']*4 + ['Nem']*2,







        'Ma': ['Nem']*5 + ['Lu']*2 + ['Pi']*1 + ['Ma']*2,







        'Nem': ['Pi']*5 + ['Ma']*2 + ['Ji']*1 + ['Nem']*2,







        'Pi': ['Nem']*5 + ['Ji']*2 + ['Pi']*3,







        '.': ['Ji','Ro','Lu','Ma','Nem']







    }















    def __init__(self, dry_run=False, sim_hardware=False):







        self.dry_run = dry_run







        self.current_genre = 'Pop-Ethnic'







        self.bpm = 100







        self.jamming = False







        self.jam_stop_event = threading.Event()







        self.active_motif = "Ready"







        self.next_quantized_motif = None







        self.last_mix_levels = {'Mel': 0, 'Drn': 0, 'Beat': 0, 'Pad': 0}







        self.tmp_dir = f"gandharwa_tmp_{os.getpid()}"







        if not os.path.exists(self.tmp_dir): os.makedirs(self.tmp_dir)







       







        # Audio Check







        sox = self._find_sox_binary()







        print(f"[INIT] Audio Engine Check: {sox}", flush=True)















        self.hw_bridge = HardwareBridge(self, simulate=sim_hardware)







       







        # Hybrid Sample Check







        script_dir = os.path.dirname(os.path.abspath(__file__))







        self.sample_path = os.path.join(script_dir, "samples", "gong.wav")







        if os.path.exists(self.sample_path):







            print(f"[HYBRID] Found Sample: {self.sample_path}", flush=True)







        else:







            self.sample_path = None















        self.cycle_count = 0







        self.intensity = 0.5







        self.current_section = "Intro"







        self.narrative_mood = "Normal"















    def _find_sox_binary(self):







        script_dir = os.path.dirname(os.path.abspath(__file__))







        local_dir = os.path.join(script_dir, "sox_install", "sox-14.4.2")







       







        if os.path.isdir(local_dir):







            if local_dir not in os.environ["PATH"]:







                os.environ["PATH"] = local_dir + os.pathsep + os.environ["PATH"]







                print(f"[INIT] Added {local_dir} to PATH", flush=True)







            return "sox"







        return "sox" # Fallback















    def set_genre(self, g, narrative=None):







        with STATE_LOCK:







            if g in self.GENRE_DNA:







                self.current_genre = g







                self.bpm = self.GENRE_DNA[g]['bpm']







                self.narrative_mood = "Normal"







               







                if narrative == "forest":







                    self.narrative_mood = "Forest"







                    self.bpm = int(self.bpm * 0.9)







                elif narrative == "ocean":







                    self.narrative_mood = "Ocean"







                    self.bpm = 60







               







                print(f"[GENRE] Switched to {g} ({self.narrative_mood})", flush=True)















    def get_anchored_frequency(self, note_freq, genre_data):







        if genre_data['bpm'] > 100:







            nearest = min(self.CHROMATIC_SCALE, key=lambda x: abs(x - note_freq))







            if abs(nearest - note_freq) < 15.0: return nearest







        return note_freq















    def _get_markov_note(self, current_note):







        if current_note in self.MARKOV_TRANSITIONS:







            return random.choice(self.MARKOV_TRANSITIONS[current_note])







        return 'Ji'















    def _text_to_motif(self, text):







        words = text.split()







        motif = []







        notes = ['Ji', 'Ro', 'Lu', 'Ma', 'Nem', 'Pi']







        for i in range(8):







            if i < len(words):







                idx = len(words[i]) % len(notes)







                motif.append(notes[idx])







            else:







                motif.append('.')







        return motif















    def _euclid_pattern(self, k, n):







        pattern = ['.'] * n







        if k == 0: return pattern







        step = n / k







        for i in range(k):







            idx = int(round(i * step))







            if idx < n: pattern[idx] = 'x'







        return pattern















    def _render_layer(self, layer_inputs, output_filename, duration):







        sox = self._find_sox_binary()







       







        # v14.13 SAFETY







        if not layer_inputs:







            cmd = f'"{sox}" -n -r 44100 -c 2 "{output_filename}" trim 0.0 {duration:.4f}'







            subprocess.run(cmd, shell=True, stderr=subprocess.DEVNULL)







            return















        input_str = " ".join(layer_inputs)







        cmd = f'"{sox}" -m {input_str} "{output_filename}"'







       







        try:







             res = subprocess.run(cmd, shell=True, stderr=subprocess.PIPE, text=True)







             if res.returncode != 0:







                 pass







        except Exception:







             pass















    def _render_bar(self, bar_idx, output_file):







        sox = "sox"







       







        with STATE_LOCK:







            dna = self.GENRE_DNA[self.current_genre]







            bpm = self.bpm







            # Narrative State







            self.cycle_count += 1







            c = self.cycle_count







            if c <= 3:







                self.current_section = "Intro"







                self.intensity = 0.4







            elif c <= 11:







                self.current_section = "Main Jam"







                self.intensity = 0.9







            else:







                self.current_section = "Outro"







                self.intensity = 0.5







           







            # Motif







            if self.next_quantized_motif:







                 motif = self.next_quantized_motif







                 self.next_quantized_motif = None







            else:







                 k = random.choice(list(self.MOTIF_LIBRARY.keys()))







                 motif = self.MOTIF_LIBRARY[k]















        beat_dur = 60.0 / max(40, bpm)







        bar_dur = beat_dur * 8







       







        # v17.0: Sidechain Pumping Frequency







        sidechain_freq = bpm / 60.0







       







        # --- LAYER 1: MELODY (Cinematic FX + Human Velocity) ---







        mel_inputs = []







        # --- LAYER 4: PAD (Sidechain) ---







        pad_inputs = []







        # --- v17.0 LAYER 5: ARPEGGIO (Kotekan) ---







        arp_inputs = []















        for i, note in enumerate(motif):







            if note == '.': continue







           







            # v17.0 Human Jitter (Micro-timing)







            jitter = random.uniform(0, 0.005)







            start_t = (i * beat_dur) + jitter







           







            dur = beat_dur * 0.95







            freq_base = self.SCALES_BASE['pelog'].get(note, 262)















            # v17.0 Intelligent Human Velocity (Gaussian)







            h_vol = random.gauss(0.45, 0.05)







            h_vol = max(0.1, min(0.9, h_vol))







            if i % 4 == 0: h_vol += 0.1







           







            synth_type = 'sine' if 'Sine' in dna['inst'] else 'pluck'







           







            # v17.0 Cinematic FX Chain: Chorus + Echo







            # We must be careful with spaces in FX parameters inside the quoted string.







            # |sox ... vol 0.5 chorus ... echo ...







            fx_chain = "chorus 0.7 0.9 55 0.4 0.25 2 -t echo 0.8 0.7 200 0.3 400 0.2"







           







            cmd = f'"|{sox} -q -n -p synth {dur:.4f} {synth_type} {freq_base:.2f} vol {h_vol:.2f} {fx_chain} delay {start_t:.4f}"'







            mel_inputs.append(cmd)







           







            # v16.0 Harmonic Pad + v17.0 Sidechain







            if random.random() < 0.6:







                pad_freqs = [freq_base, freq_base * 1.25, freq_base * 1.5]







                for p_f in pad_freqs:







                    # Sidechain: tremolo {freq} 40







                    p_cmd = f'"|{sox} -q -n -p synth {dur:.4f} sine {p_f:.2f} vol 0.05 fade 0.1 {dur:.4f} 0.1 tremolo {sidechain_freq:.2f} 40 delay {start_t:.4f}"'







                    pad_inputs.append(p_cmd)







           







            # v17.0 Melodic Interlocking (Arpeggio/Kotekan)







            # Trigger if High Intensity







            if self.intensity > 0.7 and dur > 0.2:







                arp_t = start_t + (beat_dur / 2)







                arp_freq = freq_base * 2







                if arp_freq < 1000:







                    arp_cmd = f'"|{sox} -q -n -p synth {beat_dur/2:.4f} pluck {arp_freq:.2f} vol 0.15 fade 0 0.1 0.1 delay {arp_t:.4f}"'







                    arp_inputs.append(arp_cmd)















        # --- LAYER 2: DRONE (Ombak + Sidechain) ---







        drn_inputs = []







        base_freq = 65







        ombak_freqs = [base_freq, base_freq + 1.5, base_freq - 1.5]







        for f in ombak_freqs:







            drn_inputs.append(f'"|{sox} -q -n -p synth {bar_dur:.4f} sine {f} vol 0.15 tremolo {sidechain_freq:.2f} 30 pan -0.7"')







            drn_inputs.append(f'"|{sox} -q -n -p synth {bar_dur:.4f} sine {f} vol 0.15 tremolo {sidechain_freq:.2f} 30 pan 0.7 delay 0.02"')















        # --- DYNAMIC AMBIENCE ---







        amb_inputs = []







        if self.narrative_mood == "Forest":







            amb_inputs.append(f'"|{sox} -q -n -p synth {bar_dur:.4f} whitenoise vol 0.05 lowpass 800 tremolo 0.2 40"')







        elif self.narrative_mood == "Ocean":







            amb_inputs.append(f'"|{sox} -q -n -p synth {bar_dur:.4f} brownnoise vol 0.1 lowpass 300 tremolo 0.1 50"')















        # --- LAYER 3: BEAT (Groove) ---







        beat_inputs = []







        if self.intensity < 0.6: beat_pat = self._euclid_pattern(3, 8)







        else: beat_pat = self._euclid_pattern(5, 8)







           







        for i, hit in enumerate(beat_pat):







            start_t = i * beat_dur







            if hit == 'x':







                 b_freq = 60 if i % 4 == 0 else 120







                 # Kick







                 cmd = f'"|{sox} -q -n -p synth 0.1 sine {b_freq} vol 0.5 delay {start_t:.4f}"'







                 beat_inputs.append(cmd)







            # Tak (Off-beat)







            if i % 2 == 1:







                 tak_cmd = f'"|{sox} -q -n -p synth 0.05 whitenoise vol 0.2 highpass 2000 delay {start_t:.4f}"'







                 beat_inputs.append(tak_cmd)







            # Ghost







            if hit == '.' and random.random() < 0.3:







                 ghost_cmd = f'"|{sox} -q -n -p synth 0.05 sine 100 vol 0.1 delay {start_t:.4f}"'







                 beat_inputs.append(ghost_cmd)















        # Render Layers







        f_mel = os.path.join(self.tmp_dir, f"layer_mel_{bar_idx}.wav")







        f_drn = os.path.join(self.tmp_dir, f"layer_drn_{bar_idx}.wav")







        f_beat = os.path.join(self.tmp_dir, f"layer_beat_{bar_idx}.wav")







        f_pad = os.path.join(self.tmp_dir, f"layer_pad_{bar_idx}.wav")







       







        self._render_layer(mel_inputs + arp_inputs, f_mel, bar_dur)







        self._render_layer(drn_inputs, f_drn, bar_dur)







        self._render_layer(beat_inputs, f_beat, bar_dur)







        self._render_layer(pad_inputs + amb_inputs, f_pad, bar_dur)







       







        # Dashboard Stats (v17.0)







        self.last_mix_levels['Mel'] = len(mel_inputs) + len(arp_inputs)







        self.last_mix_levels['Drn'] = len(drn_inputs)







        self.last_mix_levels['Beat'] = len(beat_inputs)







        self.last_mix_levels['Pad'] = len(pad_inputs) + len(amb_inputs)















        # Final Mix







        mix_inputs = []







        if os.path.exists(f_mel): mix_inputs.append(f_mel)







        if os.path.exists(f_drn): mix_inputs.append(f_drn)







        if os.path.exists(f_beat): mix_inputs.append(f_beat)







        if os.path.exists(f_pad): mix_inputs.append(f_pad)







       







        if mix_inputs:







             # v17.0 Spectral Brilliance: bass +4 treble +5







             input_str = " ".join([f'"{f}"' for f in mix_inputs])







             cmd = f'"{sox}" -m {input_str} "{output_file}" norm -0.1 bass 4 treble 5'







             try:







                 subprocess.run(cmd, shell=True, stderr=subprocess.DEVNULL)







             except Exception as e:







                 print(f"[MIX EXC] {e}", flush=True)















    def _start_jam(self, genre):







        if self.jamming: return







        narrative = None







        if "--forest" in genre:







            narrative = "forest"







            genre = genre.replace("--forest", "").strip()







        elif "--ocean" in genre:







            narrative = "ocean"







            genre = genre.replace("--ocean", "").strip()







           







        self.set_genre(genre, narrative)







        print(f"[LIVE] Gandharwa v17.0 Started. DNA: {genre}", flush=True)







        self.jamming = True; self.jam_stop_event.clear()







        self.cycle_count = 0







        threading.Thread(target=self._jam_worker, daemon=True).start()















    def stop_jam(self):







        self.jamming = False







        self.jam_stop_event.set()







        print("[FINALE] Closing Gong...", flush=True)







        if not self.dry_run:







             sox = self._find_sox_binary()







             # Simple fade out







             subprocess.run([sox, "-n", "-d", "synth", "4", "sine", "65", "fade", "0", "4", "3"], check=False, stderr=subprocess.DEVNULL)















    def _safe_remove(self, path):







        for _ in range(3):







            try:







                if os.path.exists(path): os.remove(path)







                return







            except Exception:







                time.sleep(0.1)















    def _jam_worker(self):







        try:







            print("[WORKER] Narrative Engine Started.", flush=True)







            cycle_idx = 0







            current_wav = os.path.join(self.tmp_dir, f"bar_{cycle_idx}.wav")







           







            self._show_dashboard()







            print(f"[WORKER] Rendering Bar {cycle_idx}...", flush=True)







            self._render_bar(cycle_idx, current_wav)







           







            while self.jamming:







                if not os.path.exists(current_wav):







                    print(f"[ERR] Missing buffer: {current_wav} (Retry...)", flush=True)







                    time.sleep(1)







                    self._render_bar(cycle_idx, current_wav)







                    continue















                proc = self._play_wav_async(current_wav)







               







                cycle_idx += 1







                self.cycle_count = cycle_idx







               







                next_wav = os.path.join(self.tmp_dir, f"bar_{cycle_idx}.wav")







                self._show_dashboard(cycle_idx)







                self._render_bar(cycle_idx, next_wav)







               







                if proc: proc.wait()







               







                self._safe_remove(current_wav)







                current_wav = next_wav







               







        except Exception as e:







            print(f"\n[CRITICAL ERROR]: {e}", flush=True)







            traceback.print_exc()







            self.jamming = False















    def _show_dashboard(self, bar_idx=0):







        # v17.0 Ultimate Dashboard (Groove Meter)







        step = bar_idx % 4







        groove_vis = ["O . . .", ". O . .", ". . O .", ". . . O"][step]







       







        m_len = int(self.last_mix_levels.get('Mel', 0))







        d_len = int(self.last_mix_levels.get('Drn', 0))







        b_len = int(self.last_mix_levels.get('Beat', 0))







        p_len = int(self.last_mix_levels.get('Pad', 0))







       







        mel_bar = "#" * m_len







        drn_bar = "=" * d_len







        beat_bar = "*" * b_len







        pad_bar = "~" * p_len















        print(f"=== GANDHARWA V17.0: STUDIO QUALITY ===", flush=True)







        print(f"[STUDIO ] Genre: {self.current_genre} | BPM: {self.bpm} [{groove_vis}]")







        print(f"[JOURNEY] Section: {self.current_section} | Intensity: {self.intensity}")







        print(f"[VISUAL ] Mel:{mel_bar:<5} Drn:{drn_bar:<5} Beat:{beat_bar:<5} Pad:{pad_bar:<5}", flush=True)







        print("===========================================", flush=True)







        print("gw>> ", end="", flush=True)















    def _play_wav_async(self, f):







        if self.dry_run:







             print(f"[DRY] Playing -> {f}", flush=True); time.sleep(1.0); return None







        sox = self._find_sox_binary()







        cmd = [sox, f, "-d"]







        if os.name=='nt': cmd.insert(2, "-t"); cmd.insert(3, "waveaudio")







        return subprocess.Popen(cmd, stderr=subprocess.DEVNULL)















    def run_repl(self):







        print("Gandharwa v20.1 (Max Volume)", flush=True)







        while True:







            try:







                i = input("gw>> ").strip().split()







                if not i: continue







                cmd = i[0]







                if cmd == 'jam':







                    g = " ".join(i[1:]) if len(i)>1 else 'Pop-Ethnic'







                    g = g.replace("':", "").replace("{", "").strip()







                    self._start_jam(g)







                elif cmd == 'lyric':







                    text = " ".join(i[1:])







                    print(f"[USER] Parsing Lyric: '{text}'...", flush=True)







                    generated_motif = self._text_to_motif(text)







                    with STATE_LOCK:







                        self.next_quantized_motif = generated_motif







                    print(f"[AI] Pattern Queued for Next Bar: {generated_motif}", flush=True)







                elif cmd == 'stop': self.stop_jam()







                elif cmd == 'quit':







                    self.stop_jam()







                    try: shutil.rmtree(self.tmp_dir)







                    except: pass







                    sys.exit(0)







            except Exception as e: print(f"ERR: {e}", flush=True)















if __name__ == '__main__':







    app = GandharwaSynth(dry_run='--dry-run' in sys.argv, sim_hardware='--sim-hardware' in sys.argv)



    app.run_repl()