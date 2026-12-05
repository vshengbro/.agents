# Reactivity: Signal, Memo, Effect, Scope, Selector, batch

Source: `core/src/reactive/` at `7259c7bc376ba91d97bfd89a1bf66a4ec5d6d663` / `0.57.0`.
Verification: names/signatures checked against this source tree; code examples are illustrative and not compiled as standalone crates. Runtime behavior requires target/device verification.


The runtime is an **arena of generation-indexed slots**. `Signal`, `Memo`,
`LocalState`, `GlobalState`, `Effect`, and `Scope` are `Copy` handles;
`Selector` is an owned `Rc<RefCell<…>>` handle and is not `Copy`.
User-facing constructors take no context/hook argument: `Signal::new(0)` is a
plain constructor, and reading inside an `Effect`/`Memo`/`reactive_text` closure
records the dependency automatically.

## Handles

| handle | construction | key methods |
|---|---|---|
| `Signal<T>` (`T: 'static`) | `Signal::new(v)`, `Signal::new_detached(v)` | `get`, `get_untracked`, `try_get`, `try_get_untracked`, `with`, `with_ref`, `try_with_ref`, `try_with_ref_untracked`, `set`, `set_if_changed`, `track`, `has_subscribers`, `subscriber_count`, `is_inline`, `id`, `dispose` |
| `Memo<T>` (`T: Clone + PartialEq + 'static` for `new`) | `Memo::new(f)` / `computed!(…)` | `get`, `try_get`, `with_ref`, `try_with_ref`, `id`, `dispose` |
| `Effect` | `Effect::new(f)` / `watch!(…)` | `id`, `dependency_count`, `dependency_edge_snapshot`, `dispose` |
| `LocalState<T>` | `state!(init)` | `signal`, `get`, `get_untracked`, `try_get_untracked`, `set`, `set_if_changed`, `watch` |
| `GlobalState` (unit handle; methods are generic over the store type) | `state!(global Type [= init])` | `provide`, `use_state`, `use_or_init`, `get`, `get_untracked`, `set`, `set_if_changed`, `watch`, named-store helpers |
| `Scope` | `Scope::run(\|scope\| …)` → `(Scope, R)` | `enter`, `id`, `freeze`, `resume`, `is_frozen`, `dispose` |
| `Selector<K>` (`K: Clone + Eq + Hash + 'static`) | `Selector::new(source)` | `is_selected(key)`, `dispose` |

Rules that bite:

- **`get` tracks, `get_untracked` does not.** Use `get_untracked` inside event
  handlers and one-shot reads (`state.get_route().get_untracked()`) when the
  handler may execute inside a reactive scope; use tracking reads only where
  a subscription is intended.
- `set` returns `true` when the signal is alive and the write succeeds, even
  when the replacement equals the previous value. `set_if_changed` returns
  `true` only when the stored value actually changes. Bind the result with
  `let _: bool = sig.set_if_changed(v);` when the caller needs that distinction.
- `Signal::new_detached` creates a slot that no scope owns; it is **not**
  disposed with its parent scope.
- `Selector<K>` notifies only the previously and newly selected keys — average
  O(1) switching between registered keys instead of O(n) — and its source
  closure must return the active key.
- `Scope::run` returns the scope together with the closure result, so
  `let (scope, effect): (Scope, Effect) = Scope::run(|_| Effect::new(…));` is
  the idiomatic pairing. Attach the scope to a node through the scene tree with
  `scene.with_write(|tree| tree.attach_scope(node_id, scope), ())`; unmounting the
  node disposes the scope.

## Free functions (`reactive::runtime`)

- `batch(|| …)` — group writes so dependents run once at the end.
- `untracked(|| …)` — read without recording dependencies.
- `on_cleanup(|| …)` — register a cleanup for the current scope.
- `flush_effects()` — drain the pending queue synchronously (tests).
- `reactive_stats()` / `reactive_graph_metrics()` / `reset_reactive_runtime()` — telemetry and test reset.

## Typed events

`CustomEvent` is the marker trait (`Clone + 'static`); `EventBus::emit` and
`EventBus::on` provide the typed runtime path. `#[event]`, `emit!`, and `on!`
generate/forward to these APIs, and subscriptions are scope-owned `Effect`s.

## Binding scene nodes

`SceneHandle` owns `bind_text` / `bind_style` (both return `Effect`); `Context::bind_children` owns structural rebuilds, and `Context::bind_style` returns `()`. Use the ambient context plus the scene handle:

```rust
ctx.bind_children(host, move || { /* rebuild subtree on dependency change */ });
let _: Effect = scene.bind_text(node_id, move || format!("{}", count.get()));
let _: Effect = scene.bind_style(node_id, move || if dark.get() { dark_style() } else { light_style() });
```

`view!`'s closure child form is sugar for `reactive_text`, and a `text { … }`
child closure re-runs whenever a signal it read changes. Reach for
`bind_children` when the *structure* changes (route, theme, viewport), not just
the string.

## Pitfalls

| Symptom | Cause |
|---|---|
| effect re-runs in a loop | a `get()` (tracking) read inside the effect writes the same signal |
| state survives a route change | signal created outside the scope that owns the route's nodes; attach the scope with `attach_scope` |
| derived value is stale | the memo closure used untracked reads, or its captured signal was disposed before recomputation |
| list of 1000 rows stutters | per-row `Effect`s; use a `Selector` or bind the container once with `bind_children` |
