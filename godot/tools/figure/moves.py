#!/usr/bin/env python3
"""moves.py — what people's hands and backs did while they drank, read a phone, drew on a board, talked: whole moves for HandPlay (draft 1, 2027-01-02).

Andy: "Still robotic, not very fluid." A hand sent along a curve that was worked out sets off like every other and stops dead.
So a move is taken from somebody who really made it (the CMU recordings, as in takes.py), and only bent so far that the hand
comes down on our glass and not on theirs. HandPlay.gd, follow(); the times in there are seconds of the recording.

  python3 godot/tools/figure/moves.py CMU_FOLDER godot/assets/3d/motion      -> moves.json, moves.bin (as takes.json, takes.bin)
"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import takes
# name: recording, from, to. 80_27 sets a glass down, drinks; 80_28 drinks twice; 79_80 reads and taps a palm pilot; 80_14 teaches at a board; 19_08 and 86_15 talk
MOVES = {'glass': ('80_27', 0.0, 9.0), 'cup': ('80_28', 0.0, 10.2), 'device': ('79_80', 0.0, 8.2), 'board': ('80_14', 0.0, 14.4), 'coffee': ('79_41', 0.0, 9.1), 'chat': ('19_08', 1.0, 17.3), 'seated': ('86_15', 14.0, 52.0)}


def main():
    folder, out = sys.argv[1:3]; J = {'takes': {}}; raw = b''
    for name, (rec, a, b) in MOVES.items():
        takes.CALM[name] = (2, 1.0); o, q, m, k, on, dt = takes.take(folder, rec, a, b, 'once', name); n = o['n']
        row = np.concatenate([(q * 32767).reshape(n, -1), m * 8192, k.reshape(n, -1) * 8192, on * 1.0], 1).round().clip(-32767, 32767).astype('<i2'); o['at'] = len(raw) // 2; o['wide'] = row.shape[1]; raw += row.tobytes(); J['takes'][name] = o; print(name, rec, n / takes.FPS, 's')
    json.dump(J, open(os.path.join(out, 'moves.json'), 'w')); open(os.path.join(out, 'moves.bin'), 'wb').write(raw); print(len(raw), 'bytes')


if __name__ == '__main__':
    main()
