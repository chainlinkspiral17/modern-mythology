"""running.py: the long steps Hero Studio starts. It says that one is still at work, gives it a time limit, and ends it whole.

DRAFT 1 (2026-12-24). Andy: "kwik stop hung up building the set, too, never started Godot, tool frozen." Blender was at work
all along, for minutes, and nothing on the page said so; and STOP ended the tool but left Blender running behind it.
Standard library only: Hero Studio itself reads this file.
"""
import os, queue, signal, subprocess, threading, time


def family(pid):
    """a program and everything it started, the oldest first (Linux; elsewhere only itself)"""
    kids = {}
    for d in os.listdir('/proc') if os.path.isdir('/proc') else []:
        if not d.isdigit(): continue
        try: up = int(open('/proc/%s/stat' % d).read().rsplit(')', 1)[1].split()[1])
        except (OSError, IndexError, ValueError): continue      # it has ended meanwhile
        kids.setdefault(up, []).append(int(d))
    out = [pid]
    for p in out: out += kids.get(p, [])
    return out


def _tell(pids, sig):
    for p in pids:
        try: os.kill(p, sig)
        except OSError: pass


def end(p, wait=4):
    """ends a program and all it started: asked first, made to after `wait` seconds. Comes back at once"""
    if p.poll() is not None: return
    who = family(p.pid); _tell(who, signal.SIGTERM)

    def rest():
        till = time.time() + wait
        while time.time() < till and any(alive(q) for q in who): time.sleep(.1)
        _tell([q for q in who if alive(q)], signal.SIGKILL)
    threading.Thread(target=rest).start()


def alive(pid):
    try: return open('/proc/%d/stat' % pid).read().rsplit(')', 1)[1].split()[0] != 'Z'
    except (OSError, IndexError): return False


def watched(cmd, says, limit=900, every=10):
    """runs a program that is silent for long. `says(seconds)` is called every few seconds meanwhile.
    -> its return code and all it wrote; None for the code when it was still at it after `limit` seconds and was ended"""
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace'); q = queue.Queue(); got = []; t = time.time(); told = 1

    def read():
        for line in p.stdout: q.put(line)
        q.put(None)
    threading.Thread(target=read, daemon=True).start()
    while True:
        try:
            line = q.get(timeout=.5)
            if line is None: return p.wait(), ''.join(got)
            got.append(line)
        except queue.Empty: pass
        gone = time.time() - t
        if gone > limit: end(p); return None, ''.join(got)
        if gone > told * every: says(int(gone)); told += 1
