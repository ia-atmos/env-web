@title Atmos: a tour in the language
@mode text
@source ATMOS:doc/guide.md
@base ATMOS:tst/guide
@link https://github.com/ia-atmos/lang/blob/main/doc/

A tour of Atmos, one small program at a time, following the guide of
the language
([`doc/guide.md`](https://github.com/ia-atmos/lang/blob/main/doc/guide.md)):
one step for each of its programs. Each step has two exercises: edit the
program and click **Run**. The button `>` goes to the next step.

# 00-events

1. Print a line before the `emit`. In which order do the two lines
   appear, and why?
2. Spawn a second trail that also awaits `:X`. Does one `emit` awake
   both?

# 02-clock

1. Count 5 half seconds (`500ms`) instead of 5 seconds.
2. Print the number of each second: `1`, `2`, ... (a loop gives its
   counter with `loop i in 5`, from 0).

# 01-tasks

1. Spawn a third task, `t3`, with `3`, and print its `pub` with the
   other two.
2. Emit `:Y` before `:X`. Why does nothing print at that point?

# 13-pools

1. Wait `250ms` in place of `150ms`. Which tasks are still in the pool?
2. After the loop over the pool, wait `100ms` more and traverse the
   pool again.

# 04-timers

1. Make the first branch await `20ms`. Which lines print now?
2. Emit the 30ms as three emits of `10ms`, one after the other. Does
   the output change?

# 05-hierarchy

1. Swap the two `emit`s, so that `:Y` comes first. What prints now?
2. Move the nested `spawn` out of the outer task, to the top of the
   program. What prints now?

# 07-defer

1. Give the outer task a `defer` of its own. Which of the two runs
   first?
2. Make the outer task await `:X` before it terminates, and emit `:X`
   at the end of the program. Does the output change?

# 14-mute

1. Remove the line `mute t(false)`. What prints?
2. Spawn a second task that is never muted. Which one awakes at the
   first `emit`?

# 16-errors

1. Throw `:Z` in place of `:Y`. What happens to the program?
2. Move the `catch` into the task `T`, around its nested `spawn`.
