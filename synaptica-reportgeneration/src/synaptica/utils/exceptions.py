"""Custom exceptions for the Synaptica pipeline."""


class SynapticaError(Exception):
    """Base exception for all Synaptica errors."""


class ConfigurationError(SynapticaError):
    """Raised when configuration is invalid or missing."""


class DataNotFoundError(SynapticaError):
    """Raised when a required data file or database is missing."""


class VariantNotFoundError(SynapticaError):
    """Raised when a variant cannot be found in the cache or database."""


class GeneNotFoundError(SynapticaError):
    """Raised when a gene is not in the gene list."""


class VEPError(SynapticaError):
    """Raised when VEP processing or lookup fails."""


class DatabaseError(SynapticaError):
    """Raised when a database operation fails."""


class DownloadError(SynapticaError):
    """Raised when an external data download fails."""


class ParsingError(SynapticaError):
    """Raised when parsing of external data formats fails."""


class CheckpointError(SynapticaError):
    """Raised when checkpoint save/load fails."""