"""Caching decorators for annotation functions."""

import functools
from typing import Callable

from synaptica.caching.memory_cache import MemoryCache


def cached(cache: MemoryCache, key_func: Callable | None = None):
    """Decorator that caches function results in a MemoryCache.

    Args:
        cache: The MemoryCache instance to use.
        key_func: Optional function to derive cache key from arguments.
                  If None, uses all positional args as a tuple key.

    Usage:
        gene_cache = MemoryCache("gene_info")

        @cached(gene_cache)
        def get_gene_info(gene_name):
            ...
    """

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            if key_func:
                key = key_func(*args, **kwargs)
            else:
                key = args

            if cache.contains(key):
                return cache.get(key)

            result = func(*args, **kwargs)
            cache.put(key, result)
            return result

        wrapper.cache = cache
        return wrapper

    return decorator


def preloaded(cache: MemoryCache):
    """Decorator for functions whose data is fully pre-loaded into cache.

    The decorated function only does a cache lookup; the actual data
    loading happens separately during initialization.

    Usage:
        vep_cache = MemoryCache("vep")

        @preloaded(vep_cache)
        def get_vep_annotations(variant_id):
            return vep_cache.get(variant_id)
    """

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)

        wrapper.cache = cache
        return wrapper

    return decorator
