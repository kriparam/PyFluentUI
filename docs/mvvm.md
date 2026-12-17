# MVVM Guide

PyFluentUI supports Model-View-ViewModel without forcing it:
- `ViewModel(ObservableObject)`: base class with `title`, `is_busy`, `on_navigated_to`, `on_navigated_from`
- `RelayCommand(execute, can_execute)`: command implementation with `notify_can_execute_changed()`
- `DataContext`: inherited `DependencyProperty` across the element tree (`Window` -> `Panel` -> `Control`)
- `ViewModelLocator`: maps view types/keys to ViewModel factories
