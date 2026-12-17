# PyFluentUI — WinUI 3 Gallery Reference Analysis

Reference studied:
- Microsoft WinUI 3 Gallery (`microsoft/WinUI-Gallery`)
- Microsoft Fluent 2 / Windows App Design Guidelines (`learn.microsoft.com/windows/apps/design/`)

## 1. Visual & Structural Patterns of WinUI 3 Gallery
1. **Cohesive Application Shell**:
   - Left `NavigationView` pane (~260px open, 48px compact) with an integrated **Search box (`Search...`)** at the top, collapsible hamburger toggle, **Home** at top, grouped categories with expand/collapse or clear section headers, crisp 16px vector icons, 3px left accent selection pill, and **Settings** pinned to the footer.
   - Top header area with Breadcrumb trail (`Home > Category > Control`), Page Title (`Title` 28px semibold), concise Subtitle (`Body` 14px secondary), and a quick Theme Toggle button.
2. **Home Page**:
   - **Hero Header Banner**: Gradient/layered Fluent banner card introducing PyFluentUI Gallery with quick-start buttons ("Getting Started", "Explore Themes").
   - **Recently Added / Featured Controls Grid**: Responsive `WrapPanel`/`Grid` of polished clickable **Tile Cards** (icon badge + title + short description + category tag) navigating directly to each control's detail page.
   - **Framework Highlights / Resources Row**: Cards for Getting Started, Design System, and Architecture.
3. **Control Detail Page Anatomy (`ControlExample` Pattern)**:
   - Page header: Control name, brief description, API/namespace tag.
   - Each demonstration block uses a **2-column Card**:
     - **Header**: Example title (e.g., *"A simple Button with text content"*).
     - **Left/Main Preview Area**: Clean padded surface (`LayerAlt` / `Surface`) with the live control properly sized (`HorizontalAlignment.LEFT` instead of stretched!).
     - **Right Options / Property Explorer Panel** (240px wide, separated by a 1px vertical divider): Interactive `CheckBox`, `ToggleSwitch`, `ComboBox`, `Slider`, `NumberBox`, `TextBox` controls mutating live properties (`Content`, `Width`, `Height`, `CornerRadius`, `Padding`, `FontSize`, `FontWeight`, `IsEnabled`, `Visibility`, `Accent`, `HorizontalAlignment`, etc.) in real time!
     - **Bottom Source Code Expander**: Collapsible `<> Source code` bar revealing a readable, **Python syntax-highlighted Code Viewer** with line numbers and a **Copy** button.
4. **Search & Responsive Behavior**:
   - Typing in the sidebar Search box filters navigation items OR opens a dedicated Search Results view matching control names, categories, properties, and descriptions.
   - Resizing below ~860px collapses the NavigationView pane to compact/overlay mode and stacks the Preview + Options panels vertically when narrow.
