"""Generate API reference index from live PyFluentUI modules and DependencyProperties."""

from __future__ import annotations

from pathlib import Path

from pyfluentui import controls, core, layout, mvvm, navigation, styling, xaml
from pyfluentui.core.dependency_property import DependencyProperty

ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "docs" / "api_reference.md"


def collect_dps(cls: type) -> list[str]:
    names = []
    for k, v in cls.__dict__.items():
        if isinstance(v, DependencyProperty):
            names.append(v.name)
    return sorted(set(names))


def main() -> None:
    lines = [
        "# PyFluentUI — API Reference",
        "",
        "Auto-generated reference of public modules, classes, and registered DependencyProperties.",
        "",
        "## Core Base Classes (`pyfluentui.core`)",
        "",
    ]
    for cls_name in ["DependencyObject", "FrameworkElement", "UIElement", "Control", "ContentControl", "Window", "Application"]:
        cls = getattr(core, cls_name)
        dps = collect_dps(cls)
        lines.append(f"### `{cls_name}`")
        if cls.__doc__:
            lines.append(cls.__doc__.strip())
        if dps:
            lines.append(f"- **DependencyProperties**: {', '.join(f'`{d}`' for d in dps)}")
        lines.append("")

    lines.extend(["## Controls (`pyfluentui.controls`)", ""])
    for name in sorted(controls.__all__):
        obj = getattr(controls, name)
        if isinstance(obj, type):
            dps = collect_dps(obj)
            lines.append(f"### `{name}`")
            if obj.__doc__:
                lines.append(obj.__doc__.strip())
            if dps:
                lines.append(f"- **Properties**: {', '.join(f'`{d}`' for d in dps)}")
            lines.append("")

    lines.extend(["## Layout Panels (`pyfluentui.layout`)", ""])
    for name in sorted(layout.__all__):
        obj = getattr(layout, name)
        if isinstance(obj, type):
            dps = collect_dps(obj)
            lines.append(f"### `{name}`")
            if obj.__doc__:
                lines.append(obj.__doc__.strip())
            if dps:
                lines.append(f"- **Properties**: {', '.join(f'`{d}`' for d in dps)}")
            lines.append("")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Generated {OUT_PATH}")


if __name__ == "__main__":
    main()
