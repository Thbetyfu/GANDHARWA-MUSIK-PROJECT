
# Gandharwa Musical Configuration
# Extracted from gandharwa_core.py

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
