# Drag, click, or cancel (`exs/hello/toy.atm`): phases

General review of 2026-12-18/19 (rule 3A suspended: table and skeleton
written here, then the code; the author reads them at the end).

Before: one variable, `text`, repeated the phase ("...", "dragging") and
also held the result ("clicked", "dragged", "cancelled"); one task drew it.

## Transitions

| from | event | to |
|---|---|---|
| idle (shows the last result) | press on the square | pressed |
| pressed | `Escape` | idle, result `cancelled`, square back |
| pressed | release | idle, result `clicked` |
| pressed | motion | dragging |
| dragging | motion | dragging (the square follows) |
| dragging | release | idle, result `dragged` |
| dragging | `Escape` | idle, result `cancelled`, square back |

## Skeleton

```
var msg = "drag or click"                   ;; the result: data, not a phase
loop {
    watching <press on the square> {        ;; idle
        await Text(msg)
    }
    set msg = par :any {
        await <Escape> ; <put back> ; "cancelled"
    } with {
        watching :mouse.motion { await Text("...") }      ;; pressed
        par :any {                                        ;; dragging
            await Text("dragging")
        } with {
            loop on :mouse.motion { follow() }
        } with {
            await :mouse.button.up
        }
        "dragged"
    } with {
        await :mouse.button.up ; "clicked"
    }
}
```

`msg` stays: it is the result of the last gesture, shown while idle, not
which phase runs (see doubts.md).
