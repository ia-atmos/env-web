# Pico guide, step 17 (`exs/pico/pico-17.atm`): over the box

General review of 2026-12-18/19 (rule 3A suspended: table and skeleton
written here, then the code).

Before: `var over`, set at each motion, read by the drawing to choose the
color: a phase mirror.

## Transitions

| from | event | to |
|---|---|---|
| `::out::` | motion that ends over the box | `::over::` |
| `::over::` | motion that ends out of the box | `::out::` |

## Skeleton

```
loop {
    ::out::
    watching :mouse.motion -> filter \{ over() } { await Box(:white) }
    ::over::
    watching :mouse.motion -> filter \{ !over() } { await Box(:red) }
}
```
