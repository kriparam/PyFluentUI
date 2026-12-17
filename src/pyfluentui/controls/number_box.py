"""Fluent NumberBox numeric input control with spin buttons and safe expression evaluation."""

from __future__ import annotations

import ast
import math
import operator
from enum import Enum
from typing import Any

from pyfluentui.controls._helpers import resolve_parent_background
from pyfluentui.core.control import Control
from pyfluentui.core.dependency_property import DependencyProperty
from pyfluentui.core.property_metadata import PropertyMetadata
from pyfluentui.events.event import Event
from pyfluentui.events.event_args import ValueChangedEventArgs
from pyfluentui.events.input_events import PointerEventArgs
from pyfluentui.styling.typography import make_tk_font
from pyfluentui.utilities.geometry import HorizontalAlignment, Rect, Size, VerticalAlignment
from pyfluentui.utilities.validation import coerce_bool, coerce_float

_SAFE_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def safe_eval_math(expr: str) -> float:
    """Safely evaluate basic arithmetic expressions (+, -, *, /, **) without eval()."""
    tree = ast.parse(expr.strip(), mode="eval")

    def _eval(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.BinOp) and type(node.op) in _SAFE_OPS:
            return float(_SAFE_OPS[type(node.op)](_eval(node.left), _eval(node.right)))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _SAFE_OPS:
            return float(_SAFE_OPS[type(node.op)](_eval(node.operand)))
        raise ValueError(f"Unsupported expression node: {type(node).__name__}")

    return _eval(tree)


class NumberBoxSpinButtonPlacementMode(str, Enum):
    """Spin button layout modes for NumberBox."""

    HIDDEN = "hidden"
    COMPACT = "compact"
    INLINE = "inline"


class NumberBox(Control):
    """Fluent numeric input with spin buttons, min/max clamping, and safe expression support."""

    value_property = DependencyProperty.register(
        "value",
        float,
        object,
        PropertyMetadata(
            default_value=0.0,
            coerce_value_callback=lambda o, v: o._clamp(v),
            property_changed_callback=lambda o, a: o._on_value_changed(a.old_value, a.new_value),
            affects_render=True,
        ),
    )
    minimum_property = DependencyProperty.register(
        "minimum", float, object, PropertyMetadata(default_value=-math.inf, coerce_value_callback=lambda _o, v: coerce_float(v))
    )
    maximum_property = DependencyProperty.register(
        "maximum", float, object, PropertyMetadata(default_value=math.inf, coerce_value_callback=lambda _o, v: coerce_float(v))
    )
    small_change_property = DependencyProperty.register(
        "small_change", float, object, PropertyMetadata(default_value=1.0, coerce_value_callback=lambda _o, v: coerce_float(v))
    )
    large_change_property = DependencyProperty.register(
        "large_change", float, object, PropertyMetadata(default_value=10.0, coerce_value_callback=lambda _o, v: coerce_float(v))
    )
    accepts_expression_property = DependencyProperty.register(
        "accepts_expression", bool, object, PropertyMetadata(default_value=True, coerce_value_callback=lambda _o, v: coerce_bool(v))
    )
    header_property = DependencyProperty.register(
        "header", str, object, PropertyMetadata(default_value="", affects_measure=True, affects_render=True)
    )
    spin_button_placement_mode_property = DependencyProperty.register(
        "spin_button_placement_mode",
        NumberBoxSpinButtonPlacementMode,
        object,
        PropertyMetadata(
            default_value=NumberBoxSpinButtonPlacementMode.INLINE,
            coerce_value_callback=lambda _o, v: v if isinstance(v, NumberBoxSpinButtonPlacementMode) else NumberBoxSpinButtonPlacementMode(str(v).lower()),
            affects_render=True,
        ),
    )

    value: float = value_property  # type: ignore[assignment]
    minimum: float = minimum_property  # type: ignore[assignment]
    maximum: float = maximum_property  # type: ignore[assignment]
    small_change: float = small_change_property  # type: ignore[assignment]
    large_change: float = large_change_property  # type: ignore[assignment]
    accepts_expression: bool = accepts_expression_property  # type: ignore[assignment]
    header: str = header_property  # type: ignore[assignment]
    spin_button_placement_mode: NumberBoxSpinButtonPlacementMode = spin_button_placement_mode_property  # type: ignore[assignment]

    value_changed: Event[ValueChangedEventArgs] = Event()

    def __init__(self, value: float = 0.0, **kwargs: Any) -> None:
        self._entry_handle: Any = None
        self._syncing = False
        self._up_rect: Rect | None = None
        self._down_rect: Rect | None = None
        super().__init__(value=value, **kwargs)

    def _clamp(self, raw: Any) -> float:
        v = float(raw)
        if math.isnan(v):
            return self.value
        return max(self.minimum, min(self.maximum, v))

    def _on_value_changed(self, old_v: float, new_v: float) -> None:
        if not self._syncing:
            self._push_to_entry()
        self.value_changed(ValueChangedEventArgs(source=self, original_source=self, old_value=old_v, new_value=new_v))

    def step_up(self) -> None:
        if self.is_enabled:
            self.value = self.value + self.small_change

    def step_down(self) -> None:
        if self.is_enabled:
            self.value = self.value - self.small_change

    def commit_text(self, text: str) -> None:
        try:
            parsed = safe_eval_math(text) if self.accepts_expression else float(text)
            self.value = parsed
        except Exception:
            self._push_to_entry()

    def _create_backend_host(self, backend: Any) -> Any:
        host = backend.create_widget("canvas", self)
        if hasattr(host.native, "winfo_exists"):
            self._entry_handle = backend.create_widget("entry", self, master=host.native)
            w = self._entry_handle.native
            w.bind("<Return>", lambda _e: self.commit_text(w.get()), add="+")
            w.bind("<FocusOut>", lambda _e: self.commit_text(w.get()), add="+")
            w.bind("<Up>", lambda _e: self.step_up(), add="+")
            w.bind("<Down>", lambda _e: self.step_down(), add="+")
            self._push_to_entry()
        return host

    def _detach_tree(self) -> None:
        if self._entry_handle is not None and self._backend is not None:
            self._backend.destroy_widget(self._entry_handle)
            self._entry_handle = None
        super()._detach_tree()

    def _push_to_entry(self) -> None:
        if self._entry_handle is None:
            return
        self._syncing = True
        try:
            w = self._entry_handle.native
            w.delete(0, "end")
            w.insert(0, f"{self.value:g}")
        except Exception:
            pass
        finally:
            self._syncing = False

    def _handle_pointer_release(self, args: PointerEventArgs | None = None) -> None:
        was_pressed = self._is_pressed
        super()._handle_pointer_release(args)
        if was_pressed and args is not None and self.is_enabled:
            if self._up_rect and self._up_rect.contains(args.position):
                self.step_up()
            elif self._down_rect and self._down_rect.contains(args.position):
                self.step_down()

    def measure_override(self, available_size: Size) -> Size:
        hdr_h = 22.0 if self.header else 0.0
        return Size(180.0, hdr_h + 32.0)

    def render_control(self, backend: Any, host: Any) -> None:
        renderer = backend.renderer
        if renderer is None:
            return
        canvas = host.native
        palette = self.theme_palette
        renderer.clear(canvas)
        try:
            canvas.configure(bg=resolve_parent_background(self))
        except Exception:
            pass

        hdr_h = 22.0 if self.header else 0.0
        box_h = max(24.0, self.actual_height - hdr_h)
        if self.header:
            renderer.draw_text_aligned(
                canvas, self.header, 0.0, 0.0, self.actual_width, hdr_h - 2,
                color=palette.text_primary, font=make_tk_font(self.font_family, 12, "normal"),
                h_align=HorizontalAlignment.LEFT, v_align=VerticalAlignment.CENTER,
            )

        bg = palette.input_background if self.is_enabled else palette.control_fill_disabled
        renderer.draw_rounded_rect(
            canvas, 0.0, hdr_h, self.actual_width, box_h,
            radius=4.0, fill=bg, outline=palette.control_border, outline_width=1.0,
        )
        canvas.create_line(
            3.0, hdr_h + box_h - 1.0, max(4.0, self.actual_width - 3.0), hdr_h + box_h - 1.0,
            fill=palette.accent if self.is_focused else palette.input_bottom_border,
            width=2.0 if self.is_focused else 1.0, tags=("fluent",),
        )

        show_spin = self.spin_button_placement_mode != NumberBoxSpinButtonPlacementMode.HIDDEN
        spin_w = 52.0 if show_spin else 8.0
        if self._entry_handle is not None:
            w = self._entry_handle.native
            try:
                w.configure(bg=bg, fg=palette.text_primary, font=make_tk_font(self.font_family, self.font_size, "normal"))
                w.place(x=10, y=int(hdr_h + 4), width=max(20, int(self.actual_width - spin_w - 14)), height=max(14, int(box_h - 8)))
            except Exception:
                pass

        if show_spin:
            ux = self.actual_width - 50.0
            self._up_rect = Rect(ux, hdr_h + 2.0, 22.0, box_h - 4.0)
            self._down_rect = Rect(ux + 24.0, hdr_h + 2.0, 22.0, box_h - 4.0)
            renderer.draw_chevron(canvas, ux + 11.0, hdr_h + box_h / 2.0, 8.0, palette.text_secondary, direction="up")
            renderer.draw_chevron(canvas, ux + 35.0, hdr_h + box_h / 2.0, 8.0, palette.text_secondary, direction="down")
        else:
            self._up_rect = None
            self._down_rect = None


for _attr_val in NumberBox.__dict__.values():
    if isinstance(_attr_val, DependencyProperty):
        _attr_val.owner_type = NumberBox
        DependencyProperty._registry[(NumberBox, _attr_val.name)] = _attr_val
