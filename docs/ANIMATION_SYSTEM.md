# PyFluentUI — Animation System

`AnimationManager` (`src/pyfluentui/rendering/__init__.py`) and `PropertyAnimation` (`src/pyfluentui/styling/animations.py`) drive non-blocking UI-thread transitions via `Backend.invoke_after`:
- Cancellable by key (`AnimationManager.cancel(key)` / `cancel_all()`).
- Deceleration easing (`ease_out_cubic`, `lerp`, `interpolate_color`).
- Honors `PlatformCapabilities.reduced_motion` by completing transitions immediately in 1 step when reduced motion is enabled.
