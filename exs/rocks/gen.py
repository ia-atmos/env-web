#!/usr/bin/env python3
# Generates rocks-01..08.atm from rocks-09.atm (the game of env-pico in one
# file, made by sync.py): each step is cut from it, with fewer parts.
#
#   python3 gen.py <this dir>
import re, sys
D = sys.argv[1]
full = open(D + '/rocks-09.atm').read()

def cut (a, b, keep_b=False, s=None):
    s = full if s is None else s
    i = s.index(a)
    j = s.index(b, i + 1)
    return s[i:j + (len(b) if keep_b else 0)]

def task (name):                        # a task, up to its closing brace at column 0
    i = re.search(r'(?m)^(val )?task %s \(' % name, full).start()
    j = full.index('\n}\n', i) + 3
    return full[i:j]

def rep (s, a, b):
    assert a in s, a
    return s.replace(a, b)

def dedent (s):
    return '\n'.join(l[4:] if l.startswith('    ') else l for l in s.split('\n'))

def unwrap (s, head):                   # `head {` ... `}`: the body, one level less
    i = s.index(head)
    ind = len(s[:i]) - len(s[:i].rstrip(' '))
    j = s.index('\n' + ' ' * ind + '}\n', i)
    body = dedent(s[i + len(head):j])
    return s[:i].rstrip(' ') + body.lstrip('\n') + s[j + ind + 3:]

OPEN   = cut('pico.open &[', '\n]\n', True) + '\n'
M_IMG  = cut('pin meteors_img', 'pin ships_cfg')
S_CFG  = cut('pin ships_cfg', 'task Move (')
MOVE   = task('Move') + '\n'
BATTLE = task('Battle') + '\n'
BG     = cut(';; BACKGROUND\nspawn {', 'pin points')
POINTS = cut('pin points', ';; MAIN-LOOP')
MAIN   = cut(';; MAIN-LOOP', '\n}\n', True)
SEED   = 'math.randomseed()\n\n'

# the parts of the body of Battle, at column 0
BODY   = dedent(cut('    pin meteors = tasks()', '    ;; waits dead ship', s=BATTLE))
B_MET  = cut('pin meteors = tasks()', ';; max of 3', s=BODY)
B_SHOT = cut(';; max of 3', 'pin ships = [', s=BODY)
B_SHIP = cut('pin ships = [', ';; collisions', s=BODY)
B_COLL = BODY[BODY.index(';; collisions'):].rstrip() + '\n'

def meteor (collide):
    m = task('Meteor') + '\n'
    if not collide:
        m = rep(m, '''    par :any {
        await Move(task.rect, [x=vx,y=vy])
    } with {
        await :collided
        pico.output.sound "snds/meteor.wav"
    }
''', '''    await Move(task.rect, [x=vx,y=vy])
''')
    return m

def shot (collide):
    s = task('Shot') + '\n'
    if not collide:
        s = rep(s, '''    par :any {
        await :collided
    } with {
        await Move(task.rect, [x=vx, y=from.vy])
    }
''', '''    await Move(task.rect, [x=vx, y=from.vy])
''')
    return s

def ship (shots, collide, pause=False):
    s = task('Ship') + '\n'
    if not pause:                       # the keys start once: no pause yet
        s = rep(s, '''    spawn {
        loop {
            spawn Key(:l, -0.1,  0)
            spawn Key(:r,  0.1,  0)
            spawn Key(:u,  0,   -0.1)
            spawn Key(:d,  0,    0.1)
            await :mute &[true]
        }
    }
''', '''    spawn Key(:l, -0.1,  0)
    spawn Key(:r,  0.1,  0)
    spawn Key(:u,  0,   -0.1)
    spawn Key(:d,  0,    0.1)
''')
    if not shots:
        s = rep(s, 'task Ship (shots) {', 'task Ship () {')
        s = rep(s, '''            loop on :key.dn &[key=V.ctl.shot] {
                spawn @shots Shot [
                    me  = me,
                    pos = task.rect,
                    vy  = vel.y,
                ]
            }
        } with {
''', '')
    if not collide:
        i = s.index('\n    watching 100ms {')
        s = s[:i].rstrip() + '\n}\n\n'
        s = unwrap(s, '    watching :collided {')
    return s

def s_cfg (shots, both):
    c = S_CFG
    if not shots:
        for l in ('            shot = 1,\n', '            shot = -1,\n',
                  '            shot  = :Shift.Left,\n', '            shot  = :Shift.Right,\n'):
            c = rep(c, l, '')
    if not both:
        i = c.index('    R = [')
        j = c.index('\n    ],\n', i) + 8
        c = c[:i] + c[j:]
    return c

def sec (t):
    return '\n\n;; ' + '-' * 75 + '\n;; ' + t + '\n\n'

def write (n, title, parts):
    body = ''.join(parts)
    mods = [m for m in ('math', 'to') if re.search(r'\b%s\.' % m, body)]
    imp = ('import ' + ', '.join(mods) + '\n\n') if mods else ''
    src = ';; Rocks!, step %d: %s\n\n' % (n, title) + imp + OPEN + body
    src = re.sub(r'\n{3,}', '\n\n', src).rstrip('\n') + '\n'
    open(D + '/rocks-%02d.atm' % n, 'w').write(src)

# steps 4-6 pin the pools of the shots at the top: shot_pools, since
# `shots` is the parameter of Ship
POOLS = ';; the shots of each ship, in a pool of 3: no fourth shot while 3 fly\n' + \
        rep(B_SHOT, 'pin shots = [', 'pin shot_pools = [').split('\n', 1)[1] + '\n'
SHIPS = rep(rep(B_SHIP, '(shots.L)', '(shot_pools.L)'), '(shots.R)', '(shot_pools.R)')

write(1, 'the background', [BG, ';; the program lives forever: the window stays open\nawait false\n'])

write(2, 'a ship', [
    sec('OBJECTS'), s_cfg(False, False), ship(False, False),
    sec('GAME'), BG, ';; the ship, with the tag of its side\nspawn :L Ship()\n\nawait false\n'])

write(3, 'two ships', [
    sec('OBJECTS'), s_cfg(False, True), ship(False, False),
    sec('GAME'), BG, ';; the two ships\npin ships = [\n    L = spawn :L Ship(),\n    R = spawn :R Ship(),\n]\n\nawait false\n'])

write(4, 'shots', [
    sec('OBJECTS'), s_cfg(True, True), MOVE, shot(False), ship(True, False),
    sec('GAME'), BG, POOLS, ';; the two ships\n' + SHIPS, 'await false\n'])

write(5, 'meteors', [
    sec('OBJECTS'), M_IMG, s_cfg(True, True), MOVE, meteor(False), shot(False), ship(True, False),
    sec('GAME'), SEED, BG, POOLS, ';; the two ships\n' + SHIPS,
    ';; the meteors, in a pool with no limit, one each 1 to 5 seconds\n' + B_MET, 'await false\n'])

write(6, 'collisions', [
    sec('OBJECTS'), M_IMG, s_cfg(True, True), MOVE, meteor(True), shot(True), ship(True, True),
    sec('GAME'), SEED, BG, POOLS, ';; the two ships\n' + SHIPS,
    ';; the meteors, in a pool with no limit, one each 1 to 5 seconds\n' + B_MET,
    rep(rep(B_COLL, 'shots.L', 'shot_pools.L'), 'shots.R', 'shot_pools.R'), '\nawait false\n'])

GAME7 = [sec('OBJECTS'), M_IMG, s_cfg(True, True), MOVE, meteor(True), shot(True), ship(True, True),
         sec('BATTLE'), BATTLE, sec('GAME'), SEED, BG]

write(7, 'a battle', GAME7 + [''';; the main loop: a battle, and a second later another one; all that a
;; battle spawned ends with it
loop {
    await Battle()
    await 1s
}
'''])

main8 = MAIN[:MAIN.index('    ;; pause with')] + MAIN[MAIN.index('    ;; battle terminates'):]
write(8, 'the score', GAME7 + [POINTS, main8])
