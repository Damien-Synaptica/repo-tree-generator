"""Gzip compression utilities for annotation files."""

import gzip
import shutil
from pathlib import Path

from synaptica.utils.logging import get_logger

logger = get_logger("gzip_utils")


def compress_file(source: Path, dest: Path | None = None, keep_original: bool = True) -> Path:
    """Compress a file using gzip.

    Args:
        source: Path to the file to compress.
        dest: Output path. Defaults to source with .gz appended.
        keep_original: If True, keep the original file after compression.

    Returns:
        Path to the compressed file.
    """
    if dest is None:
        dest = source.with_suffix(source.suffix + ".gz")

    with open(source, "rb") as f_in, gzip.open(dest, "wb") as f_out:
        shutil.copyfileobj(f_in, f_out)

    if not keep_original:
        source.unlink()

    return dest


def decompress_file(source: Path, dest: Path | None = None) -> Path:
    """Decompress a gzip file.

    Args:
        source: Path to the .gz file.
        dest: Output path. Defaults to source without .gz suffix.

    Returns:
        Path to the decompressed file.
    """
    if dest is None:
        if source.suffix == ".gz":
            dest = source.with_suffix("")
        else:
            dest = source.with_suffix(source.suffix + ".decompressed")

    with gzip.open(source, "rb") as f_in, open(dest, "wb") as f_out:
        shutil.copyfileobj(f_in, f_out)

    return dest


def compress_annotations_tree(synaptica_path: Path) -> int:
    """Compress all annotations.json files under the output tree.

    Returns the number of files compressed.
    """
    count = 0
    for json_file in synaptica_path.rglob("annotations.json"):
        gz_path = json_file.with_suffix(".json.gz")
        if gz_path.exists() and gz_path.stat().st_mtime >= json_file.stat().st_mtime:
            continue
        compress_file(json_file, gz_path, keep_original=True)
        count += 1
        if count % 1000 == 0:
            logger.info("Compressed %d annotation files...", count)

    logger.info("Compression complete: %d files compressed", count)
    return count