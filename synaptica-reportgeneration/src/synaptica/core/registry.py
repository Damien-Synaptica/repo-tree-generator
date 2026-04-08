"""Annotation module registry.

Provides a central registry of all annotation modules so the master
orchestrator can iterate over them without hard-coding imports.
"""

from typing import Callable, Protocol


class AnnotationModule(Protocol):
    """Interface that every annotation module must satisfy."""

    name: str

    def annotate(self, gene: str, ref_aa: str, position: int, alt_aa: str) -> dict:
        """Return annotation data for a single variant."""
        ...


class ModuleRegistry:
    """Registry of annotation modules."""

    def __init__(self):
        self._modules: dict[str, AnnotationModule] = {}
        self._update_funcs: dict[str, Callable] = {}

    def register(self, module: AnnotationModule) -> None:
        self._modules[module.name] = module

    def register_updater(self, name: str, func: Callable) -> None:
        self._update_funcs[name] = func

    def get(self, name: str) -> AnnotationModule:
        return self._modules[name]

    def all_modules(self) -> list[AnnotationModule]:
        return list(self._modules.values())

    def get_updater(self, name: str) -> Callable | None:
        return self._update_funcs.get(name)

    def run_updater(self, name: str) -> None:
        """Look up and execute an updater by name. Raises KeyError if not found."""
        func = self._update_funcs.get(name)
        if func is None:
            raise KeyError(f"No updater registered for: {name}")
        func()

    def all_updaters(self) -> dict[str, Callable]:
        return dict(self._update_funcs)

    @property
    def module_names(self) -> list[str]:
        return list(self._modules.keys())


# Global registry singleton
registry = ModuleRegistry()
