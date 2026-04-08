"""Parallel execution utilities using concurrent.futures."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Callable, Iterable

from synaptica.utils.logging import get_logger

logger = get_logger("parallel")


def parallel_map(
    func: Callable,
    items: Iterable,
    max_workers: int = 4,
    desc: str = "Processing",
) -> list:
    """Execute a function across items in parallel using threads.

    Args:
        func: Callable that takes a single item and returns a result.
        items: Iterable of items to process.
        max_workers: Maximum number of concurrent threads.
        desc: Description for logging.

    Returns:
        List of results in completion order.
    """
    results = []
    items_list = list(items)
    total = len(items_list)

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_item = {executor.submit(func, item): item for item in items_list}

        for i, future in enumerate(as_completed(future_to_item), 1):
            item = future_to_item[future]
            try:
                result = future.result()
                results.append(result)
            except Exception:
                logger.exception("%s failed for item: %s", desc, item)

            if i % 100 == 0 or i == total:
                logger.info("%s: %d/%d complete", desc, i, total)

    return results