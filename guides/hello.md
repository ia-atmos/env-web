@title Hello: your first program
@mode text
@base WEB:exs/hello

Two small programs, to see the idea of Atmos, and then a choice of where
to go. Edit the program and click **Run**; the button `>` goes to the
next step.

# Ticks

@code ticks.atm

During 5 seconds, the program counts endless ticks, one per second, and then
prints `Bye!`. Click **Run** to see it.

`loop i` repeats its body forever, with `i` counting from 0: it prints
`Tick` and `i`, and awaits one second. On its own, the loop never ends.
`watching 5s` runs its block for 5 seconds, and then aborts it,
wherever it is: here, while the loop awaits, after `Tick 4`. Nothing in
the loop knows about the 5 seconds. Then the program goes on after the
block, and prints `Bye!`.

This is the idea of Atmos: a block that ends takes everything inside it
along.

### Exercises

1. Count a tick every half second, during 3 seconds.
2. Change only the `watching`, so that the program stops after `Tick 2`.

# Drag, click, or cancel

@mode pico
@code toy.atm

A square that can be dragged, or clicked, and a drag that the key
`Escape` cancels, putting the square back. A click must not be a drag
that did not move. This is a
[toy problem](https://fsantanna.github.io/toy.html) of Patrick Dubroy,
to compare ways of handling input. Try the three gestures on the
square.

A task draws the square at each frame (`loop on :draw`), and a task
`Text` draws a text under it while it lives. The main loop is the
sequence of a gesture: it shows the result of the last one until a
press on the square (`watching :mouse.button.dn -> filter \{ ... }`),
and then the three possible endings run side by side in a `par :any`.
The first to end aborts the others, and its last value is the result:

- the cancel awaits `Escape`, and puts the square back;
- the drag shows `...` until a motion, and then `dragging`, while the
  square follows the mouse, until the release;
- the click awaits the release.

After a drag, the release ends both the drag and the click: the drag
comes first, so it wins, and no variable has to remember whether the
mouse moved. Each phase draws its own text, so no variable says which
phase is running either: the phase is the line where the program is.
The order of the branches is the order in which they react, always the
same.

### Exercises

1. Count the clicks, and show the count in the text.
2. Cancel a drag also when it takes more than 2 seconds (`watching`, or
   one more branch).

# Next

@code next.atm

The two programs used the same few ideas: `await` waits for time or
for an event, a block that ends (`watching`, `par :any`) aborts all that
is inside it, and branches side by side react in a fixed order.

From here, there are two ways to go on, and either one is a good start:

- [Atmos: a tour in the language](guide/atmos/): the language, one
  small program at a time, with the output in text.
- *Graphics*: [Pico](guide/pico/), the graphics library, step by step;
  then [Birds](guide/birds/), a game in 11 steps; and
  [Rocks](guide/rocks/), a full game for two players.

Both are in the choice of guides above.
