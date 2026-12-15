# Reactivity: Signal, Memo, Effect, Scope, Selector, batch

Source baseline: `core/src/reactive/` at `f8131536bac6eff5b69c0d9d7957711681d58506` / `0.73.13`.

Verification: names/signatures checked against this source tree. The source tree contains 21 `tests::reactive::*` tests and 7 `tests::reactive_coherency::*` tests (28 total). Code examples are illustrative and were not compiled as standalone crates. Runtime behavior requires target/device verification.

The runtime is a **thread-local arena of generation-indexed slots**. `Signal`, `Memo`, `LocalState`, `GlobalState`, `Effect`, and `Scope` are `Copy` handles; `Selector` is an owned `Rc<RefCell<…>>` handle and is not `Copy`. User-facing constructors take no context/hook argument: `Signal::new(0)` is a plain constructor, and reading inside an `Effect`/`Memo`/reactive-text closure records the dependency automatically.

## Handles and bounds

| handle | construction | key methods |
|---|---|---|
| `Signal<T>` (`T: 'static`) | `Signal::new(v)`, `Signal::new_detached(v)` | `get`, `get_untracked`, `try_get`, `try_get_untracked`, `with`, `with_ref`, `try_with_ref`, `try_with_ref_untracked`, `set`, `set_if_changed`, `try_update`, `update`, `track`, `has_subscribers`, `subscriber_count`, `is_inline`, `id`, `dispose` |
| `Memo<T>` | `Memo::new(f)` / `computed!(…)` | `id` requires only `T: 'static`; `new`, `get`, `try_get`, `with_ref`, `try_with_ref`, and `dispose` require `T: Clone + PartialEq + 'static`; `get` also requires `T: Default` |
| `Effect` | `Effect::new(f)` / `watch!(…)` | `id`, `dependency_count`, `dependency_edge_snapshot`, `dispose` |
| `LocalState<T>` | `LocalState::new(v)` / `state!(v)` | `signal`, `get`, `get_untracked`, `try_get_untracked`, `set`, `set_if_changed`, `watch` |
| `GlobalState` | `state!(global Type [= init])` | `provide`, `use_state`, `use_or_init`, `get`, `get_untracked`, `set`, `set_if_changed`, `watch`, `provide_named`, `use_named`, `watch_named` |
| `Scope` | `Scope::run(\|scope\| …)` → `(Scope, R)` | `enter`, `id`, `freeze`, `resume`, `is_frozen`, `dispose` |
| `Selector<K>` (`K: Clone + Eq + Hash + 'static`) | `Selector::new(source)` | `is_selected(key)`, `dispose` |

`ReactiveRuntime`, `ReactiveStats`, and `ReactiveGraphMetrics` are public root-exported types. Normal application code uses the free functions and handles rather than constructing a runtime directly.

## Read/write semantics

- **`get` tracks, `get_untracked` does not.** Use `get_untracked` inside event handlers and one-shot reads when the handler may execute inside a reactive scope; use tracking reads only where a subscription is intended.
- `Signal::get`/`get_untracked` return `T::default()` after disposal. `try_get`/`try_get_untracked` return `Option<T>` and are the non-defaulting alternatives.
- `Signal::set` returns `true` when the signal is alive and the write succeeds, even when the replacement equals the previous value. `set_if_changed` returns `true` only when the stored value actually changes. Both drop the displaced value after releasing the runtime borrow. `try_update` mutates in place and returns `Option<bool>` (`None` on disposal/re-entrant borrow failure); `update` is the infallible-boolean wrapper that maps `None` to `false`.
- `Signal::with` clones a snapshot and calls the reader outside the arena borrow; it tracks because it uses `try_get`. `with_ref` borrows the stored `&T` without cloning and tracks. `try_with_ref` returns `None` on disposal/borrow failure; `with_ref` requires `R: Default` and returns `R::default()` on that failure instead of panicking. `try_with_ref_untracked` is the non-tracking borrow variant.
- `Memo::new` is lazy and evaluates on first read. Recomputation returning an equal value does not notify downstream subscribers. `Memo::get` returns `T::default()` after disposal; `try_get` returns `Option<T>`.
- `Effect::new` runs immediately and then re-runs when tracked dependencies change. Disposing a handle unlinks its edges and drops its payload outside the runtime borrow.
- `Signal::new_detached` creates a slot that no scope owns; it is not disposed with its parent scope. Global state and event channels use detached root-lifetime signals and are cleared by `reset_reactive_runtime`.

## Scope, local state, and global state

- `Scope::run` returns the scope together with the closure result: `let (scope, effect): (Scope, Effect) = Scope::run(|_| Effect::new(…));`.
- Attach a scope to a node with `scene.with_write(|tree| tree.attach_scope(node_id, scope), ())`; unmounting the node disposes the scope.
- `Scope::freeze` suspends owned effects while retaining dirtiness. `Scope::resume` flushes coalesced updates. `Scope::dispose` disposes child scopes, signals, memos, effects, and registered cleanups.
- `LocalState::watch` returns an `Effect`. Its first run seeds the previous value; the callback receives `(&previous, &next)` only on subsequent mutations.
- `GlobalState::get` and `get_untracked` return `Option<T>` because the store may be absent. `GlobalState::watch` and `watch_named` likewise return `Option<Effect>` and return `None` when the requested store is not registered.
- `GlobalState::provide`/`provide_named` replace an existing live value or create a detached signal. `use_or_init` invokes its initializer only when the type-keyed store is absent.

```rust
reset_reactive_runtime();
let count: LocalState<i32> = state!(42);
let global: Signal<Banner> = state!(global Banner = Banner::default());
let doubled: Memo<i32> = computed!(move || count.get() * 2);
let _watch: Effect = watch!((count) => move |value: i32| {
    let _ = value;
});
let _: bool = count.set(43);
```

## Selector

`Selector<K>` tracks the key returned by its source closure. `is_selected(key)` subscribes only to that key's boolean signal. On a key change, the selector updates the previously selected and newly selected registered keys instead of notifying every key, giving average O(1) switching between registered keys. The first `is_selected` call for a key registers its signal; `dispose` removes the watcher and all per-key signals.

## Free functions

- `batch(|| …)` groups writes so dependents run once when the outermost batch ends.
- `untracked(|| …)` reads without recording dependencies; the guard is panic-safe.
- `on_cleanup(|| …)` registers a cleanup on the current active scope.
- `flush_effects()` drains pending effects synchronously in normal use. If a `SceneTree` borrow is active, flushing is deferred until the outer borrow exits.
- `reactive_stats()` / `reactive_graph_metrics()` return diagnostic snapshots.
- `reset_reactive_runtime()` resets the current thread's arena, system-event hub, and scene-borrow/flush state. Existing handles become stale and must not be reused.

## Typed events

`CustomEvent` is the marker trait `Clone + 'static`. `EventBus::emit<E: CustomEvent>(event)` and `EventBus::on<E, F>(handler) -> Effect` provide the typed runtime path. `#[event]`, `emit!`, and `on!` generate/forward to these APIs.

Subscriptions are scope-owned effects. While a scope is frozen, event notifications are coalesced; the channel retains the latest payload and sequence, so a resumed listener observes the latest event rather than replaying every intermediate payload.

## Binding scene nodes

`SceneHandle::bind_text` and `SceneHandle::bind_style` each return `Effect`. `Context::bind_children` owns structural rebuilds in an isolated scope, and `Context::bind_style` returns `()`. Use the ambient context plus the scene handle:

```rust
ctx.bind_children(host, move || { /* rebuild subtree on dependency change */ });
let _: Effect = scene.bind_text(node_id, move || format!("{}", count.get()));
let _: Effect = scene.bind_style(node_id, move || if dark.get() { dark_style() } else { light_style() });
```

`view!`'s closure child form is sugar for reactive text, and a `text { … }` child closure re-runs whenever a signal it read changes. Reach for `bind_children` when the *structure* changes (route, theme, viewport), not just the string. `Context::bind_children_keyed(host, items_fn, key_fn, render_fn)` reconciles by stable key in O(N), retaining unchanged mounted nodes and scopes.

## Pitfalls

| Symptom | Cause |
|---|---|
| effect re-runs in a loop | a `get()` tracking read inside the effect writes the same signal |
| state survives a route change | signal created outside the scope that owns the route's nodes; attach the scope with `attach_scope` |
| derived value is stale | the memo closure used untracked reads, or its captured signal was disposed before recomputation |
| list of 1000 rows stutters | per-row `Effect`s; use a `Selector`, `bind_children_keyed`, or bind the container once with `bind_children` |
| watcher fires on first read | `LocalState::watch`/`GlobalState::watch` seed their previous value on the initial effect run; only later mutations invoke the handler |
| event history is lost while frozen | frozen event channels intentionally retain only the latest payload/sequence |
