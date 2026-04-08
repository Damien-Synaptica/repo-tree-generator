"""High-level annotation service coordinating module calls.

Wraps the core master.annotate_variant() with additional validation,
logging, and error handling for use by the CLI and external callers.
"""

from synaptica.core.master import annotate_and_save, annotate_variant
from synaptica.core.pipeline import PipelineContext
from synaptica.utils.exceptions import GeneNotFoundError, VariantNotFoundError
from synaptica.utils.file_io import read_gene_list
from synaptica.utils.logging import get_logger
from synaptica.utils.validators import validate_variant_input

logger = get_logger("service.annotation")


class AnnotationService:
    """Provides variant annotation with validation."""

    def __init__(self, ctx: PipelineContext):
        self.ctx = ctx
        self._gene_symbols: set[str] | None = None

    def _load_gene_symbols(self) -> set[str]:
        if self._gene_symbols is None:
            gl = read_gene_list(self.ctx.gene_list_path)
            self._gene_symbols = set(gl["gene"].tolist())
        return self._gene_symbols

    def annotate(
        self,
        gene: str,
        ref_aa: str,
        position: int,
        alt_aa: str,
        save: bool = True,
    ) -> dict:
        """Validate inputs and annotate a single variant.

        Raises:
            GeneNotFoundError: If gene is not in the panel.
            VariantNotFoundError: If validation fails.
        """
        errors = validate_variant_input(gene, ref_aa, position, alt_aa)
        if errors:
            raise VariantNotFoundError("; ".join(errors))

        genes = self._load_gene_symbols()
        if gene not in genes:
            raise GeneNotFoundError(f"Gene '{gene}' is not in the Synaptica panel")

        if save:
            return annotate_and_save(self.ctx, gene, ref_aa, position, alt_aa, skip_existing=False)
        return annotate_variant(self.ctx, gene, ref_aa, position, alt_aa)