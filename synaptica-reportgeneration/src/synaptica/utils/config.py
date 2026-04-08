"""Configuration loader with environment-aware YAML merging.

Loads base.yaml then overlays the environment-specific config
(development.yaml, production.yaml, or test.yaml). The environment
is determined by SYNAPTICA_ENV env var or socket.gethostname().
"""

import os
import socket
from pathlib import Path
from omegaconf import OmegaConf


_CONFIG_DIR = Path(__file__).resolve().parents[3] / "config"

_HOST_ENV_MAP = {
    "internpc": "development",
    "internserver1": "production",
    "Simulation-PC": "development",
}


def _detect_environment() -> str:
    env = os.environ.get("SYNAPTICA_ENV")
    if env:
        return env
    hostname = socket.gethostname()
    return _HOST_ENV_MAP.get(hostname, "development")


def _deep_merge(base: dict, override: dict) -> dict:
    merged = base.copy()
    for key, value in override.items():
        if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def load_config(environment: str | Path | None = None, config_dir: Path | None = None) -> dict:
    """Load configuration by merging base.yaml with the environment overlay.

    Args:
        environment: One of 'development', 'production', 'test'.
                     Auto-detected from SYNAPTICA_ENV or hostname if None.
        config_dir: Path to config directory. Defaults to project config/.
    """
    if config_dir is None:
        config_dir = _CONFIG_DIR
    if environment is None:
        environment = _detect_environment()
    else:
        environment = str(environment)

    base_path = config_dir / "base.yaml"
    env_path = config_dir / f"{environment}.yaml"

    base = OmegaConf.load(base_path)
    if env_path.exists():
        print(f"[INFO] Loading additional configureation file: {env_path}")
        env = OmegaConf.load(env_path)
        config = OmegaConf.merge(base, env)
        print(f"[INFO] Merging configuration files")
    else:
        config = base
        print("[INFO] Using base.yaml configuration file")
    OmegaConf.resolve(config)

    return config


# Module-level singleton loaded on first import
_config: dict | None = None


def get_config() -> dict:
    """Return the cached configuration singleton."""
    global _config
    if _config is None:
        _config = load_config()
    return _config
