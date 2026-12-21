@title Pico: the graphics library
@group Graphics
@mode pico
@base WEB:exs/pico
@preload PICO:c/res res
@preload PICO:doc/img img

[pico](https://github.com/ia-atmos/env-pico) is a small library for 2D
graphics, input and sound, made for teaching and for simple games. This
guide goes through it step by step, adapted from the
[guide of pico-sdl](https://github.com/fsantanna/pico-sdl/blob/main/lua/doc/guide.md).

Here the program is reactive: each frame, pico emits `:draw`, and a
`loop on :draw { ... }` draws the picture again. Time and input are
events as well (`await 1s`, `loop on :key.dn`). Click on the picture
before using the keyboard.

# 1. Open

@code pico-01.atm

`pico.open()` opens the window. Its world has 100x100 pixels, shown in
a window of 500x500: each pixel of the world is a square of 5x5 on the
screen, which makes the pixels easy to see.

The program ends when its last line ends, and the window closes with
it. `await false` awaits what never happens, so the window stays open,
black, with nothing drawn.

### Exercises

1. Replace `await false` with `await 2s`: what happens after two
   seconds?
2. Replace it with `await :key.dn`, and close the window with a key.

# 2. Configure

@code pico-02.atm

`pico.open` takes options, such as the `title` of the window. The calls
`pico.set.*` change the state of pico: `pico.set.dim` sets the size of
the world (and of the window) to 200x200 pixels.

A position or a size is a table with a mode first: `'!'` for pixels,
`'%'` for a fraction of the world, `'#'` for tiles (step 7). The square
of 60x60 pixels is drawn at the center, `x=100, y=100`, of a world
that now has 200x200.

### Exercises

1. Make the world 400x200, and keep the square at its center.
2. Draw a second square of the same size in the top left corner.

# 3. Shapes

@code pico-03.atm

The shapes are `pixel`, `rect`, `line` (from a point to another) and
`oval` (in the rectangle of its position and size). They are drawn with
the current pencil, white by default.

Each frame, the window is cleared and the body of `loop on :draw` runs
again: what it draws is the whole picture.

### Exercises

1. Draw a triangle with three lines.
2. Draw a face: an oval, two eyes and a mouth.

# 4. Colors

@code pico-04.atm

`pico.set.pencil &[color=...]` sets the color of what is drawn next
(`&[...]`: a table of constants, made once, not at each call). A
color is a name (`:red`), a number `0xRRGGBB`, or a table of red,
green, blue and alpha. In `'%'`, the parts go from 0 to 1, and an alpha
of 0.5 is half transparent: the green square shows the red one under
it.

`pico.set.effect &[color=...]` is the color of the background, which
fills the window at each clear.

### Exercises

1. Make the background dark blue, and the big square orange.
2. Draw five squares side by side, from white to black, in steps of
   gray.

# 5. Text, images and pixmaps

@code pico-05.atm

`draw.text` writes a text with the height in `h`, in the built-in font
(`font=true`) or in a font loaded from a file (`pico.font.load`).
`draw.image` draws a picture from a file, in its own size when the size
is omitted.

A **pixmap** is a picture made of colors in the program: a vector of
rows, one color per pixel. `pico.layer.pixmap` makes it a layer, which
is drawn as an image. The font and the pixmap are `pin`ned: they live
while the program lives.

### Exercises

1. Write your name under the pixmap, in the font of the file.
2. Change the pixmap into a smiling face.

# 6. Modes and anchors

@code pico-06.atm

In `'%'`, a position is a fraction of the world: `x=0.5, y=0.5` is the
center, wherever the size of the world. The **anchor** says which point
of the shape is at that position: `:C` (center, the default), `:NW`
(top left), `:SE` (bottom right), and so on.

The three squares share the same position, the white pixel, but each
has another anchor. Their colors are half transparent, with
`pico.color.alpha`.

### Exercises

1. Add a yellow square anchored at `:NE`, and one at `:SW`.
2. Make the four squares meet at the center of the window, without
   changing their anchors.

# 7. Tiles

@code pico-07.atm

`pico.set.scene` describes the world. With `tile`, the world is a grid:
here 5x5 tiles of 20x20 pixels each. In the mode `'#'`, positions and
sizes are counted in tiles, from 1: the first square fills the tile at
the center, `x=3, y=3`.

### Exercises

1. Draw a chess board: alternate colors on the 25 tiles, with two
   loops.
2. Make the tiles of 10x10 pixels, and the world of 10x10 tiles.

# 8. Views

@code pico-08.atm

The world does not need to fill the window. `target` is where the world
goes in the window: here a half of it, at the bottom right. `clip`
limits where drawing has an effect: the image is cut at its borders.

### Exercises

1. Put the world at the top left of the window.
2. Remove the `clip`: what changes?

# 9. Zoom and scroll

@code pico-09.atm

`source` is the part of the world that the window shows. A smaller
source is a zoom: half of the width and of the height shows a quarter
of the world, twice as big. Moving its `x` and `y` scrolls.

Here a task draws the picture, and the main loop awaits the keys: `=`
and `-` zoom in and out, the arrows scroll. `match` picks the branch of
the key: `e.key` is the tag of an arrow, or the byte of a sign (a key
with a char and no name has its char as `key` too).

### Exercises

1. Add a key, `0`, that returns to the original view.
2. Make the scroll move less when the zoom is bigger (proportional to
   `src.w`).

# 10. Time

@code pico-10.atm

The time is an event too: `await 10ms` awaits ten milliseconds. The
loop at the bottom adds a pixel of the circle every 10 ms, one degree
at a time, and the task above draws the pixels up to `n`, at each
frame. In 3.6 seconds, the circle is complete.

Two tasks share `n`: one changes it in time, the other shows it.
Nothing more is needed to animate.

### Exercises

1. Draw the circle twice as fast.
2. When it is complete, erase it pixel by pixel, and start again,
   forever.

# 11. Input

@code pico-11.atm

The input of the user comes as events: `:mouse.button.dn` for a click,
`:key.dn` for a key. `loop e on ...` names the event in `e`, with its
fields: `e.key` is the key, a tag for a key with a name (`:Arrow.Left`)
or the byte of a letter, a digit or a sign (`'a'`), which also comes in
`e.char`. `pico.get.mouse('!')` is where the mouse is, in
pixels.

The two loops await side by side in a `par`: a click moves the square,
a key prints its name in the console of the browser.

### Exercises

1. Move the square with the arrows too, one pixel per key.
2. Make the square follow the mouse while a button is down
   (`:mouse.motion`).

# 12. Layers

@code pico-12.atm

A **layer** is a picture of its own size, drawn once and shown many
times. `pico.layer.empty` makes one of 300x200 pixels;
`pico.set.layer` sends the drawing there, and back to the world with
`pico.layer.world`.

Then the flag is drawn twice per frame, in two sizes, without drawing
its stripes again. Only `w` is given: the height keeps the proportion
of the layer.

### Exercises

1. Draw the flag four times, in the four corners.
2. Make a layer of a house (a square and a roof), and draw a street of
   houses.

# 13. Layer effects

@code pico-13.atm

`pico.set.effect` on a layer says how it is composed when drawn: here
flipped (`flip`), rotated by 30 degrees around its center (`rotate`),
and a bit transparent (`alpha`). The layer itself does not change, only
the way it is shown.

### Exercises

1. Remove the flip, and rotate it by 90 degrees.
2. Turn the flag one degree at each frame (`pico.set.effect` with the
   layer active, inside the loop of drawing).

# 14. Sub-layers

@code pico-14.atm

A layer can belong to another, with `up`: it is then drawn by its
parent, at its `target`, every frame, with no loop of drawing. Here the
world has an image and a panel; the panel has two texts. Moving the
panel moves its texts.

`pico.layer.text` and `pico.layer.image` are layers made of a text and
of an image.

### Exercises

1. Move the panel to the top right, and see the texts go with it.
2. Add a third text to the panel, and make the panel taller.

# 15. Lifetimes

@code pico-15.atm

A `pin`ned value lives while its block lives. In each turn of the loop,
a text layer is made with the number of the turn; when the turn ends,
after 500 ms, the layer is released, and the next turn makes another.

`watching 500ms { ... }` runs its body for 500 ms and aborts it: the
lifetime of what is drawn follows the structure of the program.

### Exercises

1. Count from 5 down to 1, and then show "Go!" for a second.
2. Show each number for a longer time than the one before.

# 16. Animations

@code pico-16.atm

`pico.layer.images` cuts a picture of a sprite sheet in frames: here
4x4 frames of a walker, one direction per row. Indexing the result
(`frames[i]`) gives a frame, from 0.

One loop changes the frame every 150 ms, which moves the legs. The
other awaits the clock (`loop us on :clock`, `us` microseconds since
the last one) and moves the walker by a third of the screen per second.

### Exercises

1. Make the walker go left, with the frames of the last row.
2. Make it turn back when it reaches a border.

# 17. Collisions

@code pico-17.atm

`pico.vs.*` compares positions and shapes: `pico.vs.pos.rect` says
whether a point is inside a rectangle. Here the program has two phases,
labeled `::out::` and `::over::`: each one draws the box with its color
until a move of the mouse crosses the border (a `watching` of
`:mouse.motion` `until` the mouse is over the box, or `while` it is), and
then the loop goes to the other. No variable says where
the mouse is: the phase is the line where the program is.

`pico.get.mouse('%')` gives the mouse in the same mode as the box, so
that both are compared in the same units.

### Exercises

1. Count the times the mouse enters the box, and write the count.
2. Make the box flee: when the mouse enters it, move it elsewhere.

# 18. Sounds

@code pico-18.atm

`pico.sound.load` loads a sound from a file, and `pico.output.sound`
plays it. Each key plays the sound and counts one more.

`++` joins a text and a number. The text is drawn in the built-in
font, the default.

### Exercises

1. Play the sound only with the space bar.
2. Play it by itself, once a second, while no key is pressed for three
   seconds.

# 19. Screenshots

@code pico-19.atm

`pico.output.screenshot` saves a picture of a layer in a PNG file:
here, of the whole window. In the browser, the file is not written to
a disk: the page downloads it, as `picture.png`.

`loop on :key.dn &[char='s']` awaits only the key S: the table after the
event, constant, filters its fields.

### Exercises

1. Save each picture with another name: `picture-1.png`,
   `picture-2.png`, ...
2. Save only the left half of the window (the third argument is the
   rectangle).
