@title Rocks: a full game
@group Graphics
@mode pico
@base WEB:exs/rocks
@preload PICO:exs/rocks/imgs imgs
@preload PICO:exs/rocks/snds snds
@preload WEB:exs/rocks/res res

*Rocks!* is a spaceship shooter for two players on the same keyboard:
each one moves a ship and shoots at the other, among meteors. This
guide builds it in 9 steps, one program each, that grows until the
whole game of
[`exs/rocks/`](https://github.com/ia-atmos/env-pico/tree/main/exs/rocks)
of env-pico. Each declaration of the program has a comment before it.

The left ship moves with `W` `A` `S` `D` and shoots with the left
`Shift`; the right one with the arrows and the right `Shift`. Click on
the picture before using the keyboard. The program is long: scroll the
editor to see each part, in sections (`CONSTANTS`, `HELPERS`, `SHIPS`,
...).

# 1. The background

@code rocks-01.atm

`pico.open` opens the window with a title and its size: 640x480 pixels,
and the world has the same size.

The background is a task of its own: a `spawn` with a `loop on :draw`,
which draws the image at the center of the screen, at its full height,
at each frame. `<-` gives the call one more argument, at its end: the
rectangle where the image goes, a constant table (`&[...]`), made once. The
tasks react to `:draw` in the order in which they were spawned: the
background, as the first, is always under the rest.

`await false` keeps the program alive, with its task.

### Exercises

1. Draw the text "Rocks!" at the top of the screen, in a second task.
2. Spawn that task before the background: what happens to the text?

# 2. A ship

@code rocks-02.atm

A ship is a task, `Ship`, with its parameters in a table, `CFG.l` (the
left ship): its keys, its limits, its image. The image has 4 frames,
one per direction, cut by `pico.layer.images`.

Inside the task, three loops react side by side:

- a key down sets the acceleration (`acc`), and a key up resets it;
- at each frame, the ship is drawn with the frame of its last key;
- at each step of the clock, the speed grows with the acceleration, up
  to a maximum, and the position grows with the speed, inside the
  limits. `between` keeps a value between two others.

Positions are in `'%'`, fractions of the screen, so speeds are fractions
of the screen per second.

### Exercises

1. Make the ship twice as fast, changing only a constant.
2. Let the ship cross the whole screen, not only its half.

# 3. Two ships

@code rocks-03.atm

The second ship is the same task, with other parameters: `CFG.r`, with
the arrows, the right half of the screen, and its own image. Nothing in
`Ship` changes.

The two ships live in a **pool** of two tasks, `tasks(2)`, and
`spawn @ships` puts each one there. A pool holds tasks of the same kind,
and frees each one when it ends. Later, the battle will check the ships
of this pool against each other.

### Exercises

1. Spawn a third ship, in the pool: what happens?
2. Make the right ship start at the top of the screen.

# 4. Shots

@code rocks-04.atm

`Shift` fires a shot: the ship spawns a task `Shot` in its pool of
shots. A pool of 3 is full while 3 shots are on the screen: a fourth
`spawn` does nothing, which limits the shots of each player.

A shot moves with `Move_T`, a small physics: it moves a rectangle by a
speed, and **terminates when the rectangle leaves the screen**
(`watching ... -> filter`). The shot awaits it in a `par :any`, with the loop
that draws it: when the move ends, the drawing is aborted, the shot
ends, and the pool frees it.

### Exercises

1. Allow 5 simultaneous shots for each ship.
2. Make the shots twice as fast.

# 5. Meteors

@code rocks-05.atm

The meteors come from the top or the bottom, at random, from time to
time: the main program, at its end, spawns one every 1 to 5 seconds,
in a pool with no limit, `tasks()`.

A `Meteor` waits a random moment, crosses the screen with `Move_T`, and
ends when it leaves. Meanwhile, two more branches of its `par :any`
draw it, and turn it: its frame changes along its way, faster when it
is faster.

`math.randomseed` makes each run another game.

### Exercises

1. Make the meteors come twice as often.
2. Make them bigger and slower.

# 6. Collisions

@code rocks-06.atm

Each object now shows where it is: its `pub` is its rectangle, tagged
with its kind: `:M [rect=rect]` for a meteor, `:L` or `:R` for a ship,
and `:L.shot` or `:R.shot` for its shots (`tag([rect=rect], ...)`). The
`pub` of a task can be read from outside, through the pool.

At each step of the clock, the main program puts all the objects of the
four pools in one vector, and compares each pair. A pair that collides
receives `:collided`, with `emit @t1 :collided`, an event to that task
alone; but not two of the same side: `t1.pub ?? :L` holds for the left
ship and also for its shots, `:L.shot`, and two meteors are both `:M`.

Each task decides what a collision means. A shot ends; a meteor ends
with a sound; a ship leaves its `watching :collided`, which aborts its
drawing and its moves, and then explodes for 100ms. The game goes on
with one ship.

### Exercises

1. Make the meteors pass through each other's shots harmlessly, but
   still hit the ships.
2. Make the explosion last a second, and grow twice as big.

# 7. A battle

@code rocks-07.atm

The gameplay moves into a task, `Battle`, with the pools inside it.
`watching :any ships` runs the gameplay while both ships live: when one
ends, the `watching` ends with that ship (`t`), and aborts the meteors
and the collisions. The battle returns the tag of the winner, the
other one: `match t.pub` gives `:R` for the left ship, `:L` for the
right.

The main program is now a loop of battles: `await Battle()` spawns one
and awaits its end. When a battle ends, **all that it spawned ends with
it**: the pools, the shots, the meteors. Nothing is removed by hand,
and nothing leaks: the next battle starts from nothing.

### Exercises

1. Draw the tag of the winner for a second, between the battles.
2. End a battle also after 30 seconds, with no winner.

# 8. The score

@code rocks-08.atm

The points of each player outlive the battles, so they are declared
outside the main loop, with a task that draws them.

Each turn of the loop now starts with a message that blinks until
`Enter`: `watching :key.dn &[key=:Enter]` around a loop of 500ms on and
500ms off. Then a sound, the battle, and a point for its winner.

### Exercises

1. Stop the game when a player has 3 points, and show who won.
2. Make the message blink faster as the score grows.

# 9. Pause

@code rocks-09.atm

The complete game. `P` pauses the battle: `mute battle(true)` stops it
from reacting to any event, so its objects neither move nor draw, and
the time does not pass for it. An image shows the pause until `P`
again, which unmutes it, as it was.

The task of the pause lives in the turn of the main loop: when the
battle ends, the turn ends, and the pause ends with it.

This is the game of env-pico, in one file: there, it is in three
modules (`main.atm`, `battle.atm`, `ts.atm`), joined with `import`.

### Exercises

1. Keep drawing the objects of the battle during the pause.
2. Pause the game also when the window loses the focus, or with
   `Escape`.
