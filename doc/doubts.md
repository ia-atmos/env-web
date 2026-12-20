# Doubts of the general review (2026-12-18/19)

Each doubt: what, the options, the choice, why. Decided on the
conservative side.

## 1. The id of env/web: a string or a tag

- What: lang 171ba765 refuses string literals in patterns and comparisons,
  and compares strings by identity. `[id="stop"]` stopped compiling, and an
  id built at run time would never match.
- Options: (a) the id is a tag in events and functions; (b) it stays a
  string and each program filters with `is.deep`.
- Choice: (a), decided by the author (#88), as the rule `tag-not-string`
  asks of environments.
- After sub (lang, 2026-12-19), `??` compares texts by content again; the
  ids stay tags (a category of the program, as `tag-not-string` asks), and
  the IDE compares its texts with `??` again, not `is.deep`.
- Details: an HTML id that is not a plain name (`grip-a`) names no element
  for the program: its events go to the nearest element with a plain id.
  The IDE samples are `sample_web`, ...

## 2. The names of properties in `web.set`/`web.get` stay strings

- What: `web.set(:x, "text", v)`: `"text"` is one of a fixed set, which
  `tag-not-string` would make a tag.
- Options: (a) tags (`:text`); (b) strings.
- Choice: (b). Most names are open text: `"style.background-color"`,
  `"attr.data-step"`, `"class.on"` have dashes or are any CSS/HTML name,
  not plain tag names. The function never compares them in Atmos.

## 3. `method` and `type` of `web.fetch` stay strings

- What: `[method="POST", type="application/x-www-form-urlencoded"]`.
- Choice: strings: they go to HTTP as they are; no comparison in Atmos.

## 4. The IDE: the step index and the match on the event

- What: `Guide` keeps `var i` (the step shown) and, after the step loads,
  `match e.id { :prev => ..., :next => ..., :step => ... }`.
- Options: (a) keep; (b) one task per button.
- Choice: (a). `i` is data (which step), not a phase; the `match` is on
  the event that ended the step, not on a field polled after an await.
  The phases of the IDE (idle, compiling, running; a new Run starts over;
  Stop ends) are already `watching` nesting.

## 5. toy.atm keeps `msg`

- What: after the rewrite (doc/toy-labels.md), `var msg` holds the result
  of the last gesture.
- Choice: keep: it is data that outlives the gesture (shown while idle),
  not a mirror of the phase; the phases draw their own texts.

## 6. The copies of Birds and Rocks

- What: `exs/rocks/` and the Birds steps are copies of env-pico's exs.
- Choice: not rewritten here: env-pico reviewed them in its own review
  (b68fc365), and env-web mirrors it (sync.py, gen.py, the pin). The
  guides describe the code as it is.

## 7. SHOULD idioms left as they are

- `no-unused-val`: `val _ = :black` in `exs/pico/pico-05.atm` is used: it
  names the empty pixel of the image drawn with `_`, `o`, `x`.
- `frozen-literal-call`: only tables whose contents are all literals are
  `&[...]`; a table that reads a variable (`x=p.x`, `color=color`) stays a
  table made at each call. `web.fetch`'s `body` is computed: it stays.
