#!/usr/bin/env python3
# Makes rocks-09.atm, the whole game, from the game of env-pico, which is in
# three modules (exs/rocks of a checkout of env-pico):
#
#   python3 sync.py <env-pico>      ;; then: python3 gen.py .  (steps 1-8)
#
# The code is the one of env-pico. Only what one file needs changes: no
# import between the modules and no table that a module exports; the names
# that the modules kept apart (the images of the ships and of the meteors,
# beside the pools of Battle; the table of the ships, V, beside the
# parameter V of Ship and Shot); and the background, res/bg.png, an RGBA
# copy of imgs/bg.png (the browser draws no RGB png, env-pico#31).
import os, re, sys

SRC = os.path.join(sys.argv[1], 'exs', 'rocks')
HERE = os.path.dirname(os.path.abspath(__file__))

def read (name):
    return open(os.path.join(SRC, name), encoding='utf-8').read()

def strip (s, *drop):           # without the lines that match, and blank ends
    ls = [l for l in s.split('\n') if not any(re.match(d, l) for d in drop)]
    return '\n'.join(ls).strip('\n') + '\n'

def rep (s, a, b):
    assert a in s, a
    return s.replace(a, b)

ts = strip(read('ts.atm'), r'^import ', r'^;; the tasks that battle\.atm spawns', r'^\[Meteor=')
ts = rep(ts, 'pin meteors = pico.layer.images [', 'pin meteors_img = pico.layer.images [')
ts = rep(ts, 'meteors@frame', 'meteors_img@frame')
ts = rep(ts, 'pin ships = [', 'pin ships_img = [')
ts = rep(ts, 'ships@(V.tag)', 'ships_img@(V.tag)')

bt = strip(read('battle.atm'), r'^import ', r'^val ts = import', r'^;; the task that main\.atm spawns', r'^Battle\s*$')
bt = bt.replace('ts.Ship(', 'Ship(').replace('ts.Meteor(', 'Meteor(')
bt = rep(bt, 'pin V = &[', 'pin CFG = &[')
bt = rep(bt, 'Ship(V.l,', 'Ship(CFG.l,')
bt = rep(bt, 'Ship(V.r,', 'Ship(CFG.r,')

mn = strip(read('main.atm'), r'^import ', r'^val Battle = import')
mn = rep(mn, '"imgs/bg.png"', '"res/bg.png"')
i = mn.index('math.randomseed()')       # pico.open first: ts makes layers
opn, rest = mn[:i].strip('\n') + '\n', mn[i:]

def sec (t):
    return '\n;; ' + '-' * 75 + '\n;; ' + t + '\n\n'

out = (''';; Rocks!: a spaceship shooter for 2 simultaneous players.
;;  - Left ship:  WASD to move, Left Shift to shoot.
;;  - Right ship: the arrows to move, Right Shift to shoot.
;;  - Enter starts a battle, P pauses it.
;;
;; The game of env-pico (exs/rocks), in one file: there, ts.atm (the
;; objects), battle.atm (a battle) and main.atm (the game) are modules,
;; joined with `import`. Here, the images of the ships and of the meteors
;; are ships_img and meteors_img, apart from the pools of Battle, and the
;; table of the ships is CFG (a V would hide the parameter V of Ship). The
;; background is res/bg.png, an RGBA copy of imgs/bg.png (the browser draws
;; no RGB png, env-pico#31).

import math, to

''' + opn + sec('OBJECTS (ts.atm): ships, shots and meteors') + ts
       + sec('BATTLE (battle.atm)') + bt + sec('GAME (main.atm)') + rest)
open(os.path.join(HERE, 'rocks-09.atm'), 'w', encoding='utf-8').write(out)
print('rocks-09.atm from', SRC)
