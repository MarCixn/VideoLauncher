#!/usr/bin/env python3
"""
Audio Equalizer Control for Video Launcher
Controls system-wide audio equalizer via EqualizerAPO.
Receives commands from Android device via UDP.

Requirements:
    - EqualizerAPO installed (https://sourceforge.net/projects/equalizerapo/)
    - Run EqualizerAPO Configurator and enable for your audio device

Usage:
    python audio_eq.py
    pythonw audio_eq.py  (hidden, no console window)
"""

import socket
import json
import os
import sys
import time
import threading

# Configuration
EQ_PORT = 5559  # UDP port for equalizer commands
EQ_APO_CONFIG_PATH = r"C:\Program Files\EqualizerAPO\config"
EQ_CONFIG_FILE = "videolauncher_eq.txt"

# 5-band equalizer frequencies (Hz)
EQ_BANDS = {
    'bass': 60,       # Sub-bass/Bass (niskie basy)
    'low_mid': 250,   # Low-mid (niskie srednie)
    'mid': 1000,      # Mid (srednie)
    'high_mid': 4000, # High-mid (wysokie srednie)
    'treble': 12000   # Treble (wysokie)
}

# Band labels for display
BAND_LABELS = ['Bass', 'Low-Mid', 'Mid', 'High-Mid', 'Treble']

# Current EQ state (gains in dB, range -12 to +12)
eq_state = {
    'bass': 0,
    'low_mid': 0,
    'mid': 0,
    'high_mid': 0,
    'treble': 0,
    'preamp': 0,  # Master preamp to prevent clipping
    'enabled': True
}

# Presets - ustawienia dla roznych gatunkow i stylow
PRESETS = {
    # Podstawowe
    'flat': {'bass': 0, 'low_mid': 0, 'mid': 0, 'high_mid': 0, 'treble': 0, 'preamp': 0},

    # Bas
    'bass_boost': {'bass': 8, 'low_mid': 4, 'mid': 0, 'high_mid': 0, 'treble': 0, 'preamp': -4},
    'sub_bass': {'bass': 10, 'low_mid': 5, 'mid': -2, 'high_mid': 0, 'treble': 2, 'preamp': -5},
    'mega_bass': {'bass': 12, 'low_mid': 6, 'mid': 0, 'high_mid': 2, 'treble': 3, 'preamp': -6},

    # Wysokie tony
    'treble_boost': {'bass': 0, 'low_mid': 0, 'mid': 0, 'high_mid': 4, 'treble': 8, 'preamp': -4},
    'bright': {'bass': -2, 'low_mid': 0, 'mid': 2, 'high_mid': 5, 'treble': 6, 'preamp': -3},

    # Ksztalty EQ
    'v_shape': {'bass': 6, 'low_mid': 3, 'mid': -2, 'high_mid': 3, 'treble': 6, 'preamp': -3},
    'u_shape': {'bass': 5, 'low_mid': 1, 'mid': -3, 'high_mid': 1, 'treble': 5, 'preamp': -3},

    # Samochodowe
    'car_audio': {'bass': 5, 'low_mid': 3, 'mid': 0, 'high_mid': 2, 'treble': 4, 'preamp': -3},
    'car_bass': {'bass': 8, 'low_mid': 4, 'mid': 0, 'high_mid': 1, 'treble': 2, 'preamp': -4},
    'subwoofer': {'bass': 12, 'low_mid': 4, 'mid': -2, 'high_mid': 0, 'treble': 0, 'preamp': -6},

    # Gatunki muzyczne
    'rock': {'bass': 5, 'low_mid': 3, 'mid': -1, 'high_mid': 3, 'treble': 5, 'preamp': -3},
    'metal': {'bass': 4, 'low_mid': 2, 'mid': -2, 'high_mid': 4, 'treble': 6, 'preamp': -3},
    'pop': {'bass': 2, 'low_mid': 3, 'mid': 4, 'high_mid': 3, 'treble': 2, 'preamp': -2},
    'hip_hop': {'bass': 7, 'low_mid': 4, 'mid': 0, 'high_mid': 2, 'treble': 3, 'preamp': -4},
    'rap': {'bass': 8, 'low_mid': 4, 'mid': -1, 'high_mid': 2, 'treble': 4, 'preamp': -4},
    'rnb': {'bass': 6, 'low_mid': 4, 'mid': 2, 'high_mid': 2, 'treble': 3, 'preamp': -3},
    'jazz': {'bass': 3, 'low_mid': 2, 'mid': 2, 'high_mid': 3, 'treble': 4, 'preamp': -2},
    'classical': {'bass': 2, 'low_mid': 1, 'mid': 0, 'high_mid': 2, 'treble': 3, 'preamp': -2},
    'electronic': {'bass': 6, 'low_mid': 4, 'mid': 0, 'high_mid': 3, 'treble': 5, 'preamp': -3},
    'edm': {'bass': 7, 'low_mid': 5, 'mid': -1, 'high_mid': 4, 'treble': 6, 'preamp': -4},
    'techno': {'bass': 6, 'low_mid': 4, 'mid': 0, 'high_mid': 3, 'treble': 4, 'preamp': -3},
    'house': {'bass': 5, 'low_mid': 4, 'mid': 1, 'high_mid': 2, 'treble': 3, 'preamp': -3},
    'reggae': {'bass': 6, 'low_mid': 3, 'mid': -1, 'high_mid': 1, 'treble': 3, 'preamp': -3},
    'country': {'bass': 3, 'low_mid': 2, 'mid': 2, 'high_mid': 3, 'treble': 4, 'preamp': -2},
    'blues': {'bass': 4, 'low_mid': 2, 'mid': 2, 'high_mid': 2, 'treble': 3, 'preamp': -2},
    'latin': {'bass': 4, 'low_mid': 3, 'mid': 1, 'high_mid': 3, 'treble': 4, 'preamp': -2},
    'dance': {'bass': 6, 'low_mid': 4, 'mid': 0, 'high_mid': 3, 'treble': 5, 'preamp': -3},
    'disco': {'bass': 5, 'low_mid': 4, 'mid': 2, 'high_mid': 3, 'treble': 4, 'preamp': -3},

    # Specjalne
    'vocal': {'bass': -2, 'low_mid': 1, 'mid': 5, 'high_mid': 4, 'treble': 2, 'preamp': -3},
    'speech': {'bass': -3, 'low_mid': 0, 'mid': 4, 'high_mid': 3, 'treble': 1, 'preamp': -2},
    'podcast': {'bass': -2, 'low_mid': 0, 'mid': 3, 'high_mid': 2, 'treble': 1, 'preamp': -2},
    'movie': {'bass': 5, 'low_mid': 2, 'mid': 2, 'high_mid': 3, 'treble': 4, 'preamp': -3},
    'gaming': {'bass': 4, 'low_mid': 2, 'mid': 1, 'high_mid': 4, 'treble': 5, 'preamp': -3},
    'loudness': {'bass': 6, 'low_mid': 3, 'mid': 0, 'high_mid': 2, 'treble': 5, 'preamp': -3},
    'night': {'bass': 3, 'low_mid': 1, 'mid': 0, 'high_mid': -1, 'treble': -2, 'preamp': -2},
}


def get_eq_config_path():
    """Get path to EqualizerAPO config file."""
    return os.path.join(EQ_APO_CONFIG_PATH, EQ_CONFIG_FILE)


def write_eq_config():
    """Write current EQ state to EqualizerAPO config file."""
    global eq_state

    config_path = get_eq_config_path()

    try:
        lines = []

        # Preamp to prevent clipping when boosting
        lines.append(f"Preamp: {eq_state['preamp']} dB")
        lines.append("")

        if eq_state['enabled']:
            # Write each band as a peaking filter
            # Format: Filter N: ON PK Fc FREQ Hz Gain GAIN dB Q 1.4
            for i, (band, freq) in enumerate(EQ_BANDS.items(), 1):
                gain = eq_state[band]
                lines.append(f"Filter {i}: ON PK Fc {freq} Hz Gain {gain} dB Q 1.4")
        else:
            # All filters off
            for i, (band, freq) in enumerate(EQ_BANDS.items(), 1):
                lines.append(f"Filter {i}: OFF PK Fc {freq} Hz Gain 0 dB Q 1.4")

        # Write to file
        with open(config_path, 'w') as f:
            f.write('\n'.join(lines))

        print(f"EQ config written: {config_path}")
        return True

    except PermissionError:
        print(f"ERROR: Permission denied writing to {config_path}")
        print("Run as administrator or check EqualizerAPO installation")
        return False
    except Exception as e:
        print(f"ERROR writing EQ config: {e}")
        return False


def setup_main_config():
    """Setup main EqualizerAPO config to include our file."""
    main_config = os.path.join(EQ_APO_CONFIG_PATH, "config.txt")
    include_line = f"Include: {EQ_CONFIG_FILE}"

    try:
        # Check if our include already exists
        if os.path.exists(main_config):
            with open(main_config, 'r') as f:
                content = f.read()
                if include_line in content:
                    print("Main config already includes our EQ file")
                    return True

        # Append our include to main config
        with open(main_config, 'a') as f:
            f.write(f"\n# VideoLauncher Equalizer\n{include_line}\n")

        print(f"Added include to main config: {main_config}")
        return True

    except PermissionError:
        print(f"ERROR: Permission denied modifying {main_config}")
        print("Run as administrator to setup EqualizerAPO integration")
        return False
    except Exception as e:
        print(f"ERROR setting up main config: {e}")
        return False


def handle_command(data, addr):
    """Handle incoming EQ command."""
    global eq_state

    try:
        cmd = json.loads(data)
        action = cmd.get('action', '')

        print(f"Command from {addr}: {action}")

        if action == 'set_band':
            # Set single band: {action: 'set_band', band: 'bass', value: 5}
            band = cmd.get('band', '')
            value = cmd.get('value', 0)

            if band in eq_state and band != 'enabled' and band != 'preamp':
                # Clamp value to -12 to +12 dB
                value = max(-12, min(12, int(value)))
                eq_state[band] = value

                # Auto-adjust preamp to prevent clipping
                max_gain = max(eq_state[b] for b in EQ_BANDS.keys())
                if max_gain > 0:
                    eq_state['preamp'] = -max_gain // 2
                else:
                    eq_state['preamp'] = 0

                write_eq_config()
                return {'status': 'ok', 'band': band, 'value': value, 'eq': eq_state}
            else:
                return {'status': 'error', 'message': f'Invalid band: {band}'}

        elif action == 'set_all':
            # Set all bands: {action: 'set_all', values: {bass: 5, low_mid: 3, ...}}
            values = cmd.get('values', {})
            for band, value in values.items():
                if band in eq_state and band != 'enabled' and band != 'preamp':
                    eq_state[band] = max(-12, min(12, int(value)))

            # Auto-adjust preamp
            max_gain = max(eq_state[b] for b in EQ_BANDS.keys())
            if max_gain > 0:
                eq_state['preamp'] = -max_gain // 2
            else:
                eq_state['preamp'] = 0

            write_eq_config()
            return {'status': 'ok', 'eq': eq_state}

        elif action == 'preset':
            # Apply preset: {action: 'preset', name: 'bass_boost'}
            name = cmd.get('name', 'flat')
            if name in PRESETS:
                preset = PRESETS[name]
                for band, value in preset.items():
                    eq_state[band] = value
                write_eq_config()
                return {'status': 'ok', 'preset': name, 'eq': eq_state}
            else:
                return {'status': 'error', 'message': f'Unknown preset: {name}', 'available': list(PRESETS.keys())}

        elif action == 'enable':
            eq_state['enabled'] = True
            write_eq_config()
            return {'status': 'ok', 'enabled': True}

        elif action == 'disable':
            eq_state['enabled'] = False
            write_eq_config()
            return {'status': 'ok', 'enabled': False}

        elif action == 'toggle':
            eq_state['enabled'] = not eq_state['enabled']
            write_eq_config()
            return {'status': 'ok', 'enabled': eq_state['enabled']}

        elif action == 'get_state':
            return {
                'status': 'ok',
                'eq': eq_state,
                'bands': list(EQ_BANDS.keys()),
                'labels': BAND_LABELS,
                'frequencies': list(EQ_BANDS.values()),
                'presets': list(PRESETS.keys())
            }

        elif action == 'reset':
            # Reset to flat
            for band in EQ_BANDS.keys():
                eq_state[band] = 0
            eq_state['preamp'] = 0
            eq_state['enabled'] = True
            write_eq_config()
            return {'status': 'ok', 'eq': eq_state}

        else:
            return {'status': 'error', 'message': f'Unknown action: {action}'}

    except json.JSONDecodeError:
        return {'status': 'error', 'message': 'Invalid JSON'}
    except Exception as e:
        return {'status': 'error', 'message': str(e)}


def eq_server():
    """Run UDP server for EQ commands."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(('0.0.0.0', EQ_PORT))

    print(f"EQ server listening on UDP port {EQ_PORT}")

    while True:
        try:
            data, addr = sock.recvfrom(4096)
            response = handle_command(data.decode('utf-8'), addr)
            sock.sendto(json.dumps(response).encode(), addr)
        except Exception as e:
            print(f"Server error: {e}")


def get_local_ip():
    """Get local IP address."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except:
        return "127.0.0.1"


def check_equalizer_apo():
    """Check if EqualizerAPO is installed."""
    if not os.path.exists(EQ_APO_CONFIG_PATH):
        print("=" * 50)
        print("ERROR: EqualizerAPO not found!")
        print("")
        print("Please install EqualizerAPO from:")
        print("https://sourceforge.net/projects/equalizerapo/")
        print("")
        print("After installation:")
        print("1. Run 'Configurator' from Start Menu")
        print("2. Select your audio device (speakers/headphones)")
        print("3. Click 'OK' and restart your computer")
        print("=" * 50)
        return False
    return True


def main():
    """Main entry point."""
    # Handle hidden mode (pythonw.exe)
    hidden = sys.executable.endswith('pythonw.exe')
    if hidden:
        sys.stdout = open(os.devnull, 'w')
        sys.stderr = open(os.devnull, 'w')

    # Check EqualizerAPO installation
    if not check_equalizer_apo():
        if not hidden:
            input("Press Enter to exit...")
        return

    local_ip = get_local_ip()

    if not hidden:
        print("=" * 50)
        print("VideoLauncher Audio Equalizer")
        print("=" * 50)
        print(f"Local IP: {local_ip}")
        print(f"UDP Port: {EQ_PORT}")
        print(f"Config: {get_eq_config_path()}")
        print("")
        print("5-Band Equalizer:")
        for i, (band, freq) in enumerate(EQ_BANDS.items()):
            print(f"  {BAND_LABELS[i]:10} - {freq:5} Hz")
        print("")
        print(f"Presets: {', '.join(PRESETS.keys())}")
        print("-" * 50)

    # Setup main config to include our file
    setup_main_config()

    # Write initial EQ config
    write_eq_config()

    if not hidden:
        print("EQ server started. Waiting for commands...")
        print("Press Ctrl+C to stop")

    # Run server
    try:
        eq_server()
    except KeyboardInterrupt:
        print("\nStopping EQ server...")


if __name__ == '__main__':
    main()
