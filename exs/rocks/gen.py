#!/usr/bin/env python3
# Generates rocks-01..08.atm from rocks-09.atm (the game of env-pico in one
# file, made by sync.py): each step is cut from it, with fewer parts.
#
#   python3 gen.py <this dir>
import re, sys
D = sys.argv[1]
full = open(D + '/rocks-09.atm').read()

def cut (a, b, keep_b=False):
    i = full.index(a)
    j = full.index(b, i + 1)
    return full[i:j + (len(b) if keep_b else 0)]

def task (name):                        # a task, up to its closing brace at column 0
    i = full.index('task %s (' % name)
    j = full.index('\n}\n', i) + 3
    return full[i:j]

def drop (s, *lines):                   # removes whole lines
    for l in lines:
        assert l in s, l
        s = s.replace(l, '')
    return s

def unwrap (s, head):                   # `head {` ... `}`: the body, one level less
    i = s.index(head)
    ind = len(s[:i]) - len(s[:i].rstrip(' '))
    j = s.index('\n' + ' ' * (s[:i].count('\n') and ind) + '}\n', i)
    body = s[i + len(head):j]
    body = '\n'.join(l[4:] if l.startswith('    ') else l for l in body.split('\n'))
    return s[:i].rstrip(' ') + body.lstrip('\n') + s[j + ind + 3:]

OPEN    = cut('pico.open &[', '\n]\n', True) + '\n'
CONST   = {k: re.search(r'(?m)^.*\b%s\b.*\n' % k, cut(';; OBJECTS', 'func between')).group(0)
           for k in ('SHIP_FRAMES', 'SHIP_VEL_MAX', 'SHOT_COLOR', 'METEOR_FRAMES', 'METEOR_AWAIT')}
BETWEEN = cut('func between', 'func random_signal')
RSIGNAL = cut('func random_signal', ';; Simple "physics"')
MOVE_T  = cut(';; Simple "physics"', 'pin meteors_img')
M_IMG   = cut('pin meteors_img', 'task Meteor')
S_IMG   = cut('pin ships_img', 'task Ship')
CFG     = cut(';; Left/Right ship constant parameters', 'task Battle (')
BATTLE  = cut('task Battle (', ';; ----')
BG      = cut(';; BACKGROUND\nspawn {', 'pin points')
POINTS  = cut('pin points', ';; MAIN-LOOP')
SPAWNER = cut('            ;; Spawns new meteros', '        } with {')
COLL    = cut('            loop on :clock { ;; COLLISIONS', '\n    pico.output.sound "snds/explosion.wav"')
COLL    = COLL[:COLL.rindex('}')]; COLL = COLL[:COLL.rindex('}')]; COLL = COLL.rstrip() + '\n'
PUB_S   = '    set pub = tag([ rect=rect ], V.tag)\n'
PUB_SH  = '    set pub = tag([ rect=rect ], tag(V))\n'

def meteor (collide):
    m = task('Meteor')
    if not collide:
        m = drop(m, '    set pub = :M [ rect=rect ]\n')
        m = m.replace('''        par :any {
            await Move_T(rect, [x=vx,y=vy])
        } with {
            await :collided
            pico.output.sound "snds/meteor.wav"
        }
''', '''        await Move_T(rect, [x=vx,y=vy])
''')
    return m

def shot (collide):
    s = task('Shot')
    if not collide:
        s = drop(s, PUB_S).replace('''    par :any {
        await :collided
    } with {
        await Move_T''', '''    par :any {
        await Move_T''')
    return s

def ship (shots, collide):
    s = task('Ship')
    if not shots:
        s = s.replace('task Ship (V, shots) {', 'task Ship (V) {')
        s = drop(s, "                    V.ctl.shot   => spawn @shots Shot(V.shot, ['%',x=rect.x,y=rect.y], vel.y)\n")
    if not collide:
        s = drop(s, PUB_SH + '\n')
        i = s.index('    watching 100ms {')
        s = s[:i].rstrip() + '\n}\n'
        s = unwrap(s, '    watching :collided {')
    return s

def cfg (shots, both):
    c = CFG
    if not shots:
        c = drop(c, '            shot  = :Shift.Left,\n', '            shot = :Shift.Right,\n',
                    '        shot = [ tag=:L.shot, x=1 ],\n',
                    '        shot = [ tag=:R.shot, x=-1 ],\n')
    if not both:
        i = c.index('    r = :R [')
        j = c.index('\n    ],\n', i) + 8
        c = c[:i] + c[j:]
        c = c.replace(';; Left/Right ship constant parameters', ';; The left ship: its parameters (a table, so that another ship can come)')
    return c

def s_img (both):
    if both:
        return S_IMG
    i = S_IMG.index('    R = pico.layer.images [')
    j = S_IMG.index('    ],\n', i) + 7
    return S_IMG[:i] + S_IMG[j:]

def sec (t):
    return '\n\n;; ' + '-' * 75 + '\n;; ' + t + '\n\n'

def write (n, title, parts):
    body = ''.join(parts)
    mods = [m for m in ('math', 'to') if re.search(r'\b%s\.' % m, body)]
    imp = ('import ' + ', '.join(mods) + '\n\n') if mods else ''
    src = ';; Rocks!, step %d: %s\n\n' % (n, title) + imp + OPEN + body
    src = re.sub(r'\n{3,}', '\n\n', src)
    open(D + '/rocks-%02d.atm' % n, 'w').write(src)

SEED = 'math.randomseed()\n\n'

write(1, 'the background', [BG, ';; the program lives forever: the window stays open\nawait false\n'])

write(2, 'a ship', [
    sec('OBJECTS'), CONST['SHIP_FRAMES'], CONST['SHIP_VEL_MAX'], '\n', BETWEEN, s_img(False), ship(False, False),
    sec('GAME'), cfg(False, False), '\n', BG, ';; the ship\nspawn Ship(CFG.l)\n\nawait false\n'])

write(3, 'two ships', [
    sec('OBJECTS'), CONST['SHIP_FRAMES'], CONST['SHIP_VEL_MAX'], '\n', BETWEEN, s_img(True), ship(False, False),
    sec('GAME'), cfg(False, True), '\n', BG,
    ';; the two ships, in a pool of two\npin ships = tasks(2)\nspawn @ships Ship(CFG.l)\nspawn @ships Ship(CFG.r)\n\nawait false\n'])

write(4, 'shots', [
    sec('OBJECTS'), CONST['SHIP_FRAMES'], CONST['SHIP_VEL_MAX'], CONST['SHOT_COLOR'], '\n', BETWEEN, MOVE_T,
    shot(False), s_img(True), ship(True, False),
    sec('GAME'), cfg(True, True), '\n', BG,
    ';; the shots of each ship, in a pool of 3: no fourth shot while 3 fly\n;; (shot_pools: `shots` is the parameter of Ship)\npin shot_pools = [\n    L = tasks(3),\n    R = tasks(3),\n]\n\n'
    ';; the two ships, in a pool of two\npin ships = tasks(2)\nspawn @ships Ship(CFG.l, shot_pools.L)\nspawn @ships Ship(CFG.r, shot_pools.R)\n\nawait false\n'])

write(5, 'meteors', [
    sec('OBJECTS'), CONST['SHIP_FRAMES'], CONST['SHIP_VEL_MAX'], CONST['SHOT_COLOR'], CONST['METEOR_FRAMES'], CONST['METEOR_AWAIT'], '\n',
    BETWEEN, RSIGNAL, MOVE_T, M_IMG, meteor(False), shot(False), s_img(True), ship(True, False),
    sec('GAME'), cfg(True, True), '\n', SEED, BG,
    ';; the meteors, in a pool with no limit; the shots and the ships, as before\npin meteors = tasks()\n'
    'pin shot_pools = [\n    L = tasks(3),\n    R = tasks(3),\n]\npin ships = tasks(2)\nspawn @ships Ship(CFG.l, shot_pools.L)\nspawn @ships Ship(CFG.r, shot_pools.R)\n\n',
    SPAWNER.replace('\n            ', '\n').lstrip(' ')])

write(6, 'collisions', [
    sec('OBJECTS'), CONST['SHIP_FRAMES'], CONST['SHIP_VEL_MAX'], CONST['SHOT_COLOR'], CONST['METEOR_FRAMES'], CONST['METEOR_AWAIT'], '\n',
    BETWEEN, RSIGNAL, MOVE_T, M_IMG, meteor(True), shot(True), s_img(True), ship(True, True),
    sec('GAME'), cfg(True, True), '\n', SEED, BG,
    ';; the meteors, the shots of each ship, and the ships, in pools\npin meteors = tasks()\n'
    'pin shot_pools = [\n    L = tasks(3),\n    R = tasks(3),\n]\npin ships = tasks(2)\nspawn @ships Ship(CFG.l, shot_pools.L)\nspawn @ships Ship(CFG.r, shot_pools.R)\n\n',
    'par {\n' + SPAWNER.replace('\n        ', '\n').lstrip(' ').replace(';; Spawns', '    ;; Spawns', 1) +
    '} with {\n' + COLL.replace('\n        ', '\n').lstrip(' ').replace('loop on :clock', '    loop on :clock', 1).replace('shots.L', 'shot_pools.L').replace('shots.R', 'shot_pools.R') + '}\n'])

GAME7 = [sec('OBJECTS'), CONST['SHIP_FRAMES'], CONST['SHIP_VEL_MAX'], CONST['SHOT_COLOR'], CONST['METEOR_FRAMES'], CONST['METEOR_AWAIT'], '\n',
         BETWEEN, RSIGNAL, MOVE_T, M_IMG, meteor(True), shot(True), s_img(True), ship(True, True),
         sec('BATTLE'), CFG, BATTLE, sec('GAME'), SEED, BG]

write(7, 'a battle', GAME7 + [''';; the main loop: a battle, and a second later another one; all that a
;; battle spawned ends with it
loop {
    await Battle()
    await 1s
}
'''])

main = cut(';; MAIN-LOOP', 'loop {\n    ;; enter-to-start')
loop = cut('loop {\n    ;; enter-to-start', '    ;; the actual game')
write(8, 'the score', GAME7 + [POINTS, main, loop, '''    ;; the battle; its winner gets a point, and a second later the loop
    ;; starts over
    val winner = await Battle()
    set points@winner = points@winner + 1
    await 1s
}
'''])
