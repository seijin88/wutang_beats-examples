#!/usr/bin/env python3
"""
Wu-Tang Clan Style 90s Boom Bap Beat Generator
Inspired by RZA's gritty, raw production style
"""

import sys
sys.path.insert(0, '/workspace/tools/python-packages')

import numpy as np
from scipy.io import wavfile
from scipy import signal

# Constants
SAMPLE_RATE = 44100
BPM = 90  # Classic boom bap tempo
BEAT_DURATION = 60.0 / BPM  # Duration of one beat in seconds
BARS = 32  # Number of bars (128 beats total) - full track length
TOTAL_BEATS = BARS * 4
TOTAL_DURATION = TOTAL_BEATS * BEAT_DURATION

def add_noise(sound, amount=0.02):
    """Add vinyl-like noise/grit"""
    noise = np.random.randn(len(sound)) * amount
    return sound + noise

def lowpass_filter(sound, cutoff=4000):
    """Apply lowpass filter for that dusty sound"""
    nyq = SAMPLE_RATE / 2
    normalized_cutoff = cutoff / nyq
    b, a = signal.butter(4, normalized_cutoff, btype='low')
    return signal.filtfilt(b, a, sound)

def bitcrush(sound, bits=12):
    """Reduce bit depth for gritty texture"""
    step = 2 ** (16 - bits)
    return np.round(sound * 32768 / step) * step / 32768

def generate_kick(duration=0.15):
    """Generate a deep, punchy kick drum"""
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration))
    
    # Pitch envelope - starts high, drops quickly
    freq_start = 150
    freq_end = 40
    freq = freq_start * np.exp(-t * 30) + freq_end
    
    # Generate the kick body
    phase = np.cumsum(freq) * 2 * np.pi / SAMPLE_RATE
    kick = np.sin(phase)
    
    # Add some harmonics for punch
    kick += 0.3 * np.sin(phase * 2)
    
    # Amplitude envelope
    envelope = np.exp(-t * 15)
    kick = kick * envelope
    
    # Add click/transient
    click_duration = 0.005
    click_samples = int(SAMPLE_RATE * click_duration)
    click = np.random.randn(click_samples) * np.exp(-np.linspace(0, 1, click_samples) * 20) * 0.3
    kick[:click_samples] += click
    
    # Add some dirt
    kick = bitcrush(kick, 10)
    
    return kick * 0.9

def generate_snare(duration=0.2):
    """Generate a crisp, snappy snare with some grit"""
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration))
    
    # Body - tuned oscillator
    body_freq = 180
    body = np.sin(2 * np.pi * body_freq * t) * np.exp(-t * 20)
    
    # Add some tone variation
    body += 0.4 * np.sin(2 * np.pi * 250 * t) * np.exp(-t * 25)
    
    # Noise for snares
    noise = np.random.randn(len(t))
    noise_envelope = np.exp(-t * 15)
    noise = noise * noise_envelope
    
    # Highpass the noise a bit
    b, a = signal.butter(2, 2000 / (SAMPLE_RATE / 2), btype='high')
    noise = signal.filtfilt(b, a, noise)
    
    # Mix body and noise
    snare = body * 0.5 + noise * 0.6
    
    # Add grit
    snare = bitcrush(snare, 11)
    
    return snare * 0.8

def generate_hihat(duration=0.08, open_hat=False):
    """Generate hi-hat - closed or open"""
    if open_hat:
        duration = 0.25
    
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration))
    
    # Metallic noise
    noise = np.random.randn(len(t))
    
    # Multiple bandpass filters for metallic character
    freqs = [6000, 8000, 10000, 12000]
    hat = np.zeros_like(noise)
    for freq in freqs:
        b, a = signal.butter(2, [freq * 0.9 / (SAMPLE_RATE / 2), min(freq * 1.1 / (SAMPLE_RATE / 2), 0.99)], btype='band')
        hat += signal.filtfilt(b, a, noise) * 0.3
    
    # Envelope
    if open_hat:
        envelope = np.exp(-t * 8)
    else:
        envelope = np.exp(-t * 40)
    
    hat = hat * envelope
    
    return hat * 0.35

def generate_piano_note(freq, duration=0.3, velocity=0.7, chaos=True):
    """Generate a dark, detuned piano-like sound - CHAOS MODE"""
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration))
    
    # Aggressive detune for chaotic feel
    detune = 1.015 if chaos else 1.003
    detune2 = 0.985  # Second detune for thick dissonance
    
    # Multiple harmonics with chaos
    note = np.sin(2 * np.pi * freq * t)
    note += 0.5 * np.sin(2 * np.pi * freq * 2 * t)  # 2nd harmonic
    note += 0.35 * np.sin(2 * np.pi * freq * 3 * t)  # 3rd harmonic
    note += 0.45 * np.sin(2 * np.pi * freq * detune * t)  # Detuned sharp
    note += 0.4 * np.sin(2 * np.pi * freq * detune2 * t)  # Detuned flat
    
    # Add inharmonic chaos - weird frequencies
    if chaos:
        note += 0.2 * np.sin(2 * np.pi * freq * 1.414 * t)  # Sqrt(2) dissonance
        note += 0.15 * np.sin(2 * np.pi * freq * 2.618 * t)  # Golden ratio
        note += 0.1 * np.sin(2 * np.pi * freq * 0.707 * t)  # Sub chaos
    
    # SHARP stabby envelope
    attack = 0.002 if chaos else 0.01
    decay = 0.04
    sustain = 0.15
    
    envelope = np.ones_like(t)
    attack_samples = max(int(SAMPLE_RATE * attack), 1)
    decay_samples = int(SAMPLE_RATE * decay)
    
    envelope[:attack_samples] = np.linspace(0, 1, attack_samples)
    if attack_samples + decay_samples < len(envelope):
        envelope[attack_samples:attack_samples + decay_samples] = np.linspace(1, sustain, decay_samples)
        envelope[attack_samples + decay_samples:] = sustain * np.exp(-np.linspace(0, 6, len(envelope) - attack_samples - decay_samples))
    
    note = note * envelope * velocity
    
    # Harsher filter for raw chaos
    note = lowpass_filter(note, 5500 if chaos else 3000)
    
    # Heavy bitcrush for maximum grit
    note = bitcrush(note, 7 if chaos else 12)
    
    # Pitch wobble for unstable chaos
    if chaos and len(t) > 100:
        wobble_freq = np.random.uniform(4, 15)
        wobble = np.sin(np.linspace(0, wobble_freq * np.pi, len(t))) * 0.035
        indices = np.clip((np.arange(len(t)) * (1 + wobble)).astype(int), 0, len(t) - 1)
        note = note[indices]
    
    return note * 0.55

def generate_bass_note(freq, duration=0.25):
    """Generate a deep, sub-heavy bass note"""
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration))
    
    # Sub bass
    bass = np.sin(2 * np.pi * freq * t)
    
    # Add some harmonics for presence
    bass += 0.3 * np.sin(2 * np.pi * freq * 2 * t)
    bass += 0.1 * np.sin(2 * np.pi * freq * 3 * t)
    
    # Envelope
    envelope = np.exp(-t * 4)
    envelope[:int(SAMPLE_RATE * 0.01)] = np.linspace(0, 1, int(SAMPLE_RATE * 0.01))
    
    bass = bass * envelope
    bass = lowpass_filter(bass, 200)
    
    return bass * 0.6

def note_to_freq(note):
    """Convert MIDI note number to frequency"""
    return 440 * (2 ** ((note - 69) / 12))

def place_sound(output, sound, position_samples):
    """Place a sound at a specific sample position in the output"""
    end_pos = min(position_samples + len(sound), len(output))
    actual_length = end_pos - position_samples
    output[position_samples:end_pos] += sound[:actual_length]

def main():
    print("🎤 Wu-Tang Clan Style Beat Generator 🎤")
    print("=" * 50)
    print(f"BPM: {BPM}")
    print(f"Duration: {TOTAL_DURATION:.1f} seconds ({BARS} bars)")
    print("Style: Gritty boom bap, dark keys, heavy drums")
    print("=" * 50)
    
    # Create output buffer (stereo)
    total_samples = int(SAMPLE_RATE * TOTAL_DURATION)
    output = np.zeros(total_samples)
    
    # Samples per beat and per 16th note
    samples_per_beat = int(SAMPLE_RATE * BEAT_DURATION)
    samples_per_16th = samples_per_beat // 4
    
    print("\n🥁 Generating drums...")
    
    # Generate drum sounds
    kick = generate_kick()
    snare = generate_snare()
    hihat_closed = generate_hihat(open_hat=False)
    hihat_open = generate_hihat(open_hat=True)
    
    # Classic boom bap drum pattern
    # Kick on 1 and the "and" of 2, and 3
    # Snare on 2 and 4
    # Hi-hats on 8th notes with some variation
    
    # Multiple kick patterns for variation
    kick_patterns = [
        [0, 5, 8, 13],           # Pattern A - standard
        [0, 3, 8, 11, 14],       # Pattern B - syncopated
        [0, 6, 8, 14],           # Pattern C - spacey
        [0, 3, 5, 8, 11, 13],    # Pattern D - busy (for builds)
    ]
    
    for bar in range(BARS):
        bar_start = bar * 4 * samples_per_beat
        section = bar // 8  # 0-3 for 32 bars (4 sections of 8 bars)
        
        # Intro (first 4 bars) - sparse drums
        if bar < 4:
            kick_positions = [0, 8] if bar % 2 == 0 else [0, 5, 8]
            hat_velocity = 0.5
        # Verse sections - full pattern
        elif bar < 16:
            kick_positions = kick_patterns[bar % 2]
            hat_velocity = 1.0
        # Bridge/breakdown (bars 16-19) - half-time feel
        elif bar < 20:
            kick_positions = [0, 8]
            hat_velocity = 0.6
        # Build back up
        elif bar < 24:
            kick_positions = kick_patterns[(bar % 2) + 1]
            hat_velocity = 0.8
        # Final section - full energy
        else:
            kick_positions = kick_patterns[bar % 4]
            hat_velocity = 1.0
        
        for pos in kick_positions:
            sample_pos = bar_start + pos * samples_per_16th
            place_sound(output, kick, sample_pos)
        
        # Snares on 2 and 4 (classic boom bap) - skip some in intro
        if bar >= 2:
            snare_positions = [4, 12]  # Beat 2 and 4 in 16th notes
            # Add extra snare hits in busy sections
            if bar >= 24 and bar % 4 == 3:
                snare_positions = [4, 10, 12, 15]  # Fill at end of phrase
            for pos in snare_positions:
                sample_pos = bar_start + pos * samples_per_16th
                place_sound(output, snare, sample_pos)
        
        # Hi-hats - 8th note pattern with variation
        for i in range(8):  # 8 8th notes per bar
            pos = i * 2  # Convert to 16th note position
            sample_pos = bar_start + pos * samples_per_16th
            
            # Skip some hats in intro
            if bar < 4 and i % 2 == 1:
                continue
            
            # Open hat on some off-beats
            if i in [3, 7] and bar % 2 == 0:
                place_sound(output, hihat_open * hat_velocity, sample_pos)
            else:
                place_sound(output, hihat_closed * hat_velocity, sample_pos)
    
    print("🎹 Generating dark piano melody...")
    
    # CHAOTIC Wu-Tang melody - dissonant, unpredictable, unhinged RZA energy
    # Using chromatic/dissonant notes: tritones, minor 2nds, diminished
    # MIDI notes with chaos: C3=48, Db3=49, D3=50, Eb3=51, E3=52, F#3=54 (tritone), Ab3=56
    
    np.random.seed(42)  # For reproducible chaos
    
    # Chaotic note pools - dissonant and dark
    chaos_notes_low = [36, 37, 42, 43, 48, 49]  # Low register with tritones
    chaos_notes_mid = [48, 49, 51, 54, 55, 56, 58, 61]  # Mid with dissonance
    chaos_notes_high = [60, 61, 63, 66, 67, 68, 70, 73]  # High shrieking notes
    
    # Erratic rhythm positions (in 16th notes) - never predictable
    rhythm_patterns = [
        [0, 3, 7, 11, 15],      # Offbeat chaos
        [1, 4, 9, 13],          # Syncopated madness
        [0, 2, 5, 8, 10, 14],   # Rapid fire
        [3, 6, 11, 15],         # Late hits
        [0, 1, 7, 8, 15],       # Clustered
        [2, 5, 9, 12, 14],      # Scattered
        [0, 4, 6, 10, 13, 15],  # Dense
        [1, 3, 8, 11],          # Sparse but weird
    ]
    
    for bar in range(BARS):
        bar_start = bar * 4 * samples_per_beat
        
        # Randomize intensity per bar
        chaos_level = (bar % 8) / 8 + 0.3  # Cycles between 0.3 and 1.0
        
        # Pick random rhythm pattern
        rhythm = rhythm_patterns[bar % len(rhythm_patterns)]
        
        # Sometimes double up notes for extra chaos
        if bar % 5 == 0:
            rhythm = rhythm + [r + 1 for r in rhythm[:2] if r + 1 < 16]
        
        # Select note pool based on section
        if bar < 4:
            # Intro - sparse dissonant stabs
            note_pool = chaos_notes_low
            rhythm = [0, 7] if bar % 2 == 0 else [3, 11]
            num_notes = 2
        elif bar < 12:
            # Building chaos
            note_pool = chaos_notes_mid
            num_notes = 4 + (bar % 3)
        elif bar < 20:
            # Full chaos - all registers
            note_pool = chaos_notes_low + chaos_notes_mid + chaos_notes_high
            num_notes = 5 + (bar % 4)
        elif bar < 26:
            # Breakdown - high shrieking notes
            note_pool = chaos_notes_high
            num_notes = 3 + (bar % 3)
        else:
            # Climax - maximum chaos all registers
            note_pool = chaos_notes_low + chaos_notes_mid + chaos_notes_high
            num_notes = 6 + (bar % 3)
        
        # Generate chaotic notes for this bar
        for i, pos in enumerate(rhythm[:num_notes]):
            # Random note from pool
            note = np.random.choice(note_pool)
            
            # Chaotic velocity - some loud stabs, some quiet
            velocity = np.random.uniform(0.2, 0.7) * chaos_level
            
            # Sometimes play note clusters (2-3 notes at once)
            if np.random.random() < 0.3 and bar >= 8:
                # Dissonant cluster - add a minor 2nd or tritone
                cluster_interval = np.random.choice([1, 6, 11])  # m2, tritone, M7
                note2 = note + cluster_interval
                
                sample_pos = bar_start + pos * samples_per_16th
                freq1 = note_to_freq(note)
                freq2 = note_to_freq(note2)
                
                # Shorter, more staccato notes for chaos
                duration = np.random.uniform(0.1, 0.25)
                
                piano1 = generate_piano_note(freq1, duration, velocity)
                piano2 = generate_piano_note(freq2, duration, velocity * 0.7)
                place_sound(output, piano1, sample_pos)
                place_sound(output, piano2, sample_pos)
            else:
                sample_pos = bar_start + pos * samples_per_16th
                freq = note_to_freq(note)
                
                # Varying note lengths - some stabby, some sustained
                duration = np.random.uniform(0.08, 0.3)
                
                piano_note = generate_piano_note(freq, duration, velocity)
                place_sound(output, piano_note, sample_pos)
        
        # Add occasional wild high pitch stab
        if bar >= 8 and np.random.random() < 0.4:
            wild_pos = np.random.choice([5, 9, 13])
            wild_note = np.random.choice([72, 75, 78, 80])  # Very high
            sample_pos = bar_start + wild_pos * samples_per_16th
            freq = note_to_freq(wild_note)
            wild_stab = generate_piano_note(freq, 0.08, 0.5)
            place_sound(output, wild_stab, sample_pos)
    
    print("🔊 Generating bass line...")
    
    # Deep bass following the root notes - different patterns per section
    bass_pattern_A = [36, 36, 39, 36, 36, 36, 43, 36]  # C2, C2, Eb2, C2, C2, C2, G2, C2
    bass_pattern_B = [36, 39, 41, 43, 36, 39, 43, 41]  # More movement for bridge
    bass_pattern_C = [36, 36, 43, 41, 39, 36, 43, 36]  # Climax pattern
    
    for bar in range(BARS):
        bar_start = bar * 4 * samples_per_beat
        
        # Select bass pattern and positions based on section
        if bar < 4:
            # Intro - minimal bass
            if bar % 2 == 0:
                bass_note = 36
                bass_positions = [0]
            else:
                continue
        elif bar < 16:
            bass_note = bass_pattern_A[bar % len(bass_pattern_A)]
            bass_positions = [0, 8]
        elif bar < 24:
            bass_note = bass_pattern_B[bar % len(bass_pattern_B)]
            bass_positions = [0, 6, 10]  # More rhythmic
        else:
            bass_note = bass_pattern_C[bar % len(bass_pattern_C)]
            bass_positions = [0, 8, 12]  # Driving feel
        
        for pos in bass_positions:
            sample_pos = bar_start + pos * samples_per_16th
            freq = note_to_freq(bass_note)
            bass = generate_bass_note(freq, 0.3)
            place_sound(output, bass, sample_pos)
    
    print("🎛️ Applying Wu-Tang grit and mixing...")
    
    # Add overall vinyl noise/texture
    vinyl_noise = np.random.randn(len(output)) * 0.015
    # Lowpass the noise for that warm vinyl feel
    vinyl_noise = lowpass_filter(vinyl_noise, 2000)
    output += vinyl_noise
    
    # Apply slight compression (simple limiting)
    output = np.tanh(output * 1.5) / 1.5
    
    # Final lowpass for that dusty, lo-fi feel
    output = lowpass_filter(output, 12000)
    
    # Normalize
    max_val = np.max(np.abs(output))
    if max_val > 0:
        output = output / max_val * 0.9
    
    # Convert to 16-bit integer
    output_int = (output * 32767).astype(np.int16)
    
    # Save to WAV file
    output_path = "wutang_beat.wav"
    wavfile.write(output_path, SAMPLE_RATE, output_int)
    
    print(f"\n✅ Beat saved to: {output_path}")
    print(f"📊 File size: {len(output_int) * 2 / 1024:.1f} KB")
    print(f"⏱️ Duration: {TOTAL_DURATION:.1f} seconds")
    print("\n🐝 WU-TANG! 🐝")
    print("Cash Rules Everything Around Me - C.R.E.A.M.")

if __name__ == "__main__":
    main()
