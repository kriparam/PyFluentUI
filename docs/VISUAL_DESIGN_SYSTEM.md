# PyFluentUI — Visual Design System

## Spacing Scale (`SpacingScale`)
`SPACE_4` (4px), `SPACE_8` (8px), `SPACE_12` (12px), `SPACE_16` (16px), `SPACE_20` (20px), `SPACE_24` (24px), `SPACE_32` (32px), `SPACE_40` (40px), `SPACE_48` (48px).

## Typography Ramp (`TypographyRamp`)
- `Caption` (12px, normal, 16px) / `CaptionStrong` (12px, semibold, 16px)
- `Body` (14px, normal, 20px) / `BodyStrong` (14px, semibold, 20px)
- `BodyLarge` (18px, normal, 24px)
- `Subtitle` (20px, semibold, 28px)
- `Title` (28px, semibold, 36px)
- `TitleLarge` (40px, semibold, 52px)
- `Display` (68px, semibold, 92px)

Fonts resolve cross-platform via `PlatformFontProvider` (`Segoe UI Variable`/`Segoe UI` on Windows, `SF Pro Text`/`Helvetica Neue` on macOS, `Inter`/`Noto Sans`/`DejaVu Sans`/`Nimbus Sans L` on Linux) using pixel-exact Tk sizing (`-px`).

## Surface Materials (`styling/materials.py`)
`MaterialKind` defines `SOLID`, `SUBTLE`, `ELEVATED`, `CARD`, `DIALOG`, `ACRYLIC`, and `MICA`. Where native OS backdrop blur is unavailable, `resolve_material` produces calibrated tinted fallback surfaces explicitly marked `is_simulated=True`.
