"""Logging setup for the Synaptica pipeline with colors and progress tracking."""

import logging
import sys
import time
from datetime import datetime
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

from synaptica.utils.config import get_config


# ANSI color codes
class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"

    # Foreground colors
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"

    # Bright foreground colors
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"

    # Background colors
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"


class ColoredFormatter(logging.Formatter):
    """Colored formatter for console output."""

    LEVEL_COLORS = {
        logging.DEBUG: Colors.CYAN,
        logging.INFO: Colors.GREEN,
        logging.WARNING: Colors.YELLOW,
        logging.ERROR: Colors.RED,
        logging.CRITICAL: Colors.BRIGHT_RED + Colors.BOLD,
    }

    def format(self, record: logging.LogRecord) -> str:
        # Get the message first (before any modifications)
        msg = record.getMessage()

        # Create a copy to avoid modifying the original record
        record = logging.makeLogRecord(record.__dict__)

        # Color the level name
        color = self.LEVEL_COLORS.get(record.levelno, Colors.WHITE)
        record.levelname = f"{color}{record.levelname}{Colors.RESET}"

        # Color the module name
        record.name = f"{Colors.CYAN}{record.name}{Colors.RESET}"

        # Color the message based on content
        if "complete" in msg.lower() or "done" in msg.lower():
            record.msg = f"{Colors.BRIGHT_GREEN}{msg}{Colors.RESET}"
        elif "error" in msg.lower() or "fail" in msg.lower():
            record.msg = f"{Colors.BRIGHT_RED}{msg}{Colors.RESET}"
        elif "download" in msg.lower() or "fetch" in msg.lower():
            record.msg = f"{Colors.BRIGHT_CYAN}{msg}{Colors.RESET}"
        elif "warning" in msg.lower():
            record.msg = f"{Colors.YELLOW}{msg}{Colors.RESET}"
        else:
            record.msg = msg

        # Clear args since we've already formatted the message
        record.args = ()

        return super().format(record)


class ProgressLogger:
    """Helper class for logging download/progress with percentages."""

    def __init__(self, logger: logging.Logger, total: int, desc: str):
        self.logger = logger
        self.total = total
        self.desc = desc
        self.current = 0
        self.start_time = time.time()
        self.last_pct = -1

    def update(self, count: int = 1, extra: str = "") -> None:
        """Update progress and log if percentage changed."""
        self.current += count
        pct = int((self.current / self.total) * 100) if self.total > 0 else 100

        # Only log every 10%
        if pct >= self.last_pct + 10:
            self.last_pct = pct
            elapsed = time.time() - self.start_time
            rate = self.current / elapsed if elapsed > 0 else 0

            bar_len = 20
            filled = int(bar_len * self.current / self.total) if self.total > 0 else bar_len
            bar = "█" * filled + "░" * (bar_len - filled)

            self.logger.info(
                f"{Colors.BRIGHT_CYAN}┌{Colors.CYAN}{bar}{Colors.BRIGHT_CYAN}┤ {pct:3d}% "
                f"({self.current}/{self.total}) {Colors.YELLOW}{self.desc}{Colors.RESET} "
                f"{Colors.WHITE}[{rate:.1f}/s]{Colors.RESET}"
            )

    def finish(self, extra: str = "") -> None:
        """Log completion."""
        elapsed = time.time() - self.start_time
        self.logger.info(
            f"{Colors.BRIGHT_GREEN}✓ {Colors.BOLD}{self.desc} complete{Colors.RESET} "
            f"{Colors.WHITE}({self.current}/{self.total} in {elapsed:.1f}s){Colors.RESET}"
        )


def setup_logging(name: str = "synaptica") -> logging.Logger:
    """Configure a production-ready logger with colors."""
    config = get_config()
    log_level_str = config.get("log_level", "INFO").upper()
    level = getattr(logging, log_level_str, logging.INFO)

    logger = logging.getLogger(name)

    if logger.hasHandlers():
        return logger

    logger.setLevel(level)
    logger.propagate = False

    # Console formatter with colors
    console_formatter = ColoredFormatter(
        fmt="%(asctime)s │ %(levelname)-8s │ %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Plain formatter for file (no colors)
    file_formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s:%(funcName)s:%(lineno)d - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console Handler
    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(console_formatter)
    console.setLevel(level)
    logger.addHandler(console)

    # File Handler (no colors)
    log_dir = config.get("log_dir", "logs")
    if log_dir:
        log_path = Path(log_dir)
        log_path.mkdir(parents=True, exist_ok=True)

        file_handler = RotatingFileHandler(log_path / f"{name}.log", maxBytes=10 * 1024 * 1024, backupCount=5)
        file_handler.setFormatter(file_formatter)
        file_handler.setLevel(level)
        logger.addHandler(file_handler)

    return logger


def get_logger(module_name: str) -> logging.Logger:
    """Get a namespaced child logger."""
    if not logging.getLogger("synaptica").hasHandlers():
        setup_logging("synaptica")

    if module_name.startswith("synaptica.") or module_name == "synaptica":
        return logging.getLogger(module_name)

    return logging.getLogger(f"synaptica.{module_name}")


def log_section(logger: logging.Logger, title: str) -> None:
    """Log a section header."""
    logger.info("")
    logger.info(f"{Colors.BOLD}{Colors.BRIGHT_MAGENTA}{'═' * 60}{Colors.RESET}")
    logger.info(f"{Colors.BOLD}{Colors.BRIGHT_MAGENTA}  {title}{Colors.RESET}")
    logger.info(f"{Colors.BOLD}{Colors.BRIGHT_MAGENTA}{'═' * 60}{Colors.RESET}")
    logger.info("")


def log_step(logger: logging.Logger, step: str, status: str = "start") -> None:
    """Log a pipeline step with status."""
    if status == "start":
        logger.info(f"{Colors.BRIGHT_CYAN}▶ {step}...{Colors.RESET}")
    elif status == "complete":
        logger.info(f"{Colors.BRIGHT_GREEN}✓ {step} complete{Colors.RESET}")
    elif status == "skip":
        logger.info(f"{Colors.YELLOW}⊘ {step} skipped{Colors.RESET}")
    elif status == "fail":
        logger.info(f"{Colors.BRIGHT_RED}✗ {step} failed{Colors.RESET}")


def log_download_start(logger: logging.Logger, source: str, size: str = "") -> None:
    """Log download start."""
    size_info = f" ({size})" if size else ""
    logger.info(f"{Colors.BRIGHT_CYAN}⬇  Downloading {source}{size_info}...{Colors.RESET}")


def log_download_progress(logger: logging.Logger, current: int, total: int, item: str = "items") -> None:
    """Log download progress with percentage."""
    if total > 0:
        pct = int((current / total) * 100)
        bar_len = 25
        filled = int(bar_len * current / total)
        bar = "█" * filled + "░" * (bar_len - filled)

        logger.info(
            f"{Colors.CYAN}[{bar}] {pct:3d}%{Colors.RESET} {Colors.WHITE}{current:,}/{total:,} {item}{Colors.RESET}"
        )
    else:
        logger.info(f"{Colors.CYAN}Downloaded {current:,} {item}...{Colors.RESET}")


def log_download_complete(logger: logging.Logger, source: str, count: int, time_elapsed: float) -> None:
    """Log download completion."""
    logger.info(
        f"{Colors.BRIGHT_GREEN}✓ {Colors.BOLD}{source} downloaded{Colors.RESET} "
        f"{Colors.WHITE}({count:,} items in {time_elapsed:.1f}s){Colors.RESET}"
    )
