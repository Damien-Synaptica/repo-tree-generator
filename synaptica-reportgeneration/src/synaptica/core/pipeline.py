"""
Pipeline configuration and initialization.
Handles configuration, module registry, and shared context.
"""

from functools import partial
from pathlib import Path
from typing import List, Optional, cast

import pandas as pd

from synaptica.core.registry import ModuleRegistry, registry
from synaptica.utils.config import get_config, load_config
from synaptica.utils.logging import get_logger, setup_logging

logger = get_logger("pipeline")


class PipelineContext:
    """Holds shared state for a pipeline run."""

    def __init__(self, config: dict | None = None):
        self.config: dict = config if config is not None else get_config()
        self.registry: ModuleRegistry = registry

        # Path Resolution
        self.synaptica_path = Path(self.config.get("synaptica_path", "."))
        self.gene_list_path = Path(self.config.get("gene_list_path", "genes.csv"))
        self.vep_path = Path(self.config.get("VEP_path", "/usr/local/bin/vep"))

    def initialize(self) -> None:
        """Initialize core services, directory structures, and module registration."""
        setup_logging()
        logger.info("Initializing pipeline context at %s", self.synaptica_path)

        self.synaptica_path.mkdir(parents=True, exist_ok=True)

        self._register_modules()
        self._register_updaters()

        logger.info(
            "Initialization complete: %d modules, %d updaters registered.",
            len(self.registry.module_names),
            len(self.registry.all_updaters()),
        )

    def initialize_for_update(self) -> None:
        """Lightweight init that only registers updaters (skips annotation module loading)."""
        setup_logging()
        logger.info("Initializing pipeline context for update at %s", self.synaptica_path)

        self.synaptica_path.mkdir(parents=True, exist_ok=True)

        self._register_updaters()

        logger.info(
            "Update initialization complete: %d updaters registered.",
            len(self.registry.all_updaters()),
        )

    def _register_modules(self) -> None:
        """Dynamically imports and registers annotation services."""
        # Importing inside the method to prevent circular dependency issues
        from synaptica.annotations.clingen.service import ClinGenService
        from synaptica.annotations.clinical_trials.service import ClinicalTrialsService
        from synaptica.annotations.clinvar.service import ClinVarService
        from synaptica.annotations.diseases.service import DiseasesService
        from synaptica.annotations.drugs.service import DrugsService
        from synaptica.annotations.expression.service import ExpressionService
        from synaptica.annotations.functional_predictions.service import FunctionalPredictionsService
        from synaptica.annotations.hpo.service import HPOService
        from synaptica.annotations.litvar.service import LitVarService
        from synaptica.annotations.medgen.service import MedGenService
        from synaptica.annotations.pdb.service import PDBService
        from synaptica.annotations.related_variants.service import RelatedVariantsService
        from synaptica.annotations.residue_metrics.service import ResidueMetricsService
        from synaptica.annotations.subcellular.service import SubcellularService
        from synaptica.annotations.treatment.service import TreatmentService
        from synaptica.annotations.uniprot.service import UniProtService
        from synaptica.annotations.vep.service import VEPService

        services = [
            VEPService(self.config),
            UniProtService(self.config),
            ClinVarService(self.config),
            RelatedVariantsService(self.config),
            ResidueMetricsService(self.config),
            FunctionalPredictionsService(self.config),
            DrugsService(self.config),
            ExpressionService(self.config),
            SubcellularService(self.config),
            DiseasesService(self.config),
            ClinGenService(self.config),
            LitVarService(self.config),
            TreatmentService(self.config),
            MedGenService(self.config),
            HPOService(self.config),
            PDBService(self.config),
            ClinicalTrialsService(self.config),
        ]

        # Wire up inter-service dependencies
        self._wire_services(services)

        for service in services:
            self.registry.register(service)

    def _wire_services(self, services: list) -> None:
        """Connect inter-service dependencies after all services are created."""
        # Find UniProt and Subcellular services
        uniprot_service = None
        subcellular_service = None

        for svc in services:
            if hasattr(svc, "name") and svc.name == "uniprot":
                uniprot_service = svc
            if hasattr(svc, "name") and svc.name == "subcellular":
                subcellular_service = svc

        # Wire UniProt subcellular locations to SubcellularService
        if uniprot_service and subcellular_service:
            for gene in uniprot_service._cache.subcellular.keys():
                locations = uniprot_service._cache.subcellular.get(gene, [])
                if locations:
                    subcellular_service.set_gene_locations(gene, locations)

    def _register_updaters(self) -> None:
        """Register logic for database/resource updates."""
        from synaptica.annotations.clingen.downloader import download_clingen_files
        from synaptica.annotations.clinical_trials.downloader import download_clinical_trials
        from synaptica.annotations.clinvar.downloader import download_clinvar_tab as download_clinvar
        from synaptica.annotations.diseases.parser import update_diseases_db
        from synaptica.annotations.drugs.loader import update_iuphar
        from synaptica.annotations.expression.loader import update_hpa
        from synaptica.annotations.hpo.parser import update_hpo
        from synaptica.annotations.litvar.index import build_gene_index
        from synaptica.annotations.medgen.mappings import update_medgen
        from synaptica.annotations.pdb.downloader import download_all_pdb_structures
        from synaptica.annotations.subcellular.mapper import update_subcellular
        from synaptica.annotations.uniprot.downloader import download_uniprot_xml
        from synaptica.services.gene_service import rebuild_gene_list

        cfg = self.config

        # Standard path-based updaters
        # Standard path-based updaters
        updater_map = {
            "iuphar": (update_iuphar, "iuphar_path"),
            "clingen": (download_clingen_files, "clingen_path"),
            "medgen": (update_medgen, "medgen_path"),
            "hpo": (update_hpo, "hpo_path"),
            "subcellular": (update_subcellular, "subcell_description_path"),
            "hpa": (update_hpa, "hpa_path"),
            "litvar": (build_gene_index, "litvar_db"),
            "clinical_trials": (download_clinical_trials, "clinical_trial_db"),
            "clinvar": (download_clinvar, "clinvar_path"),
        }

        for name, (func, cfg_key) in updater_map.items():
            self.registry.register_updater(name, partial(func, cfg.get(cfg_key)))

        # UniProt updater (requires both uniprot_path and gene_list_path)
        self.registry.register_updater(
            "uniprot",
            partial(download_uniprot_xml, str(cfg.get("uniprot_path", "")), str(cfg.get("gene_list_path", ""))),
        )

        # Citations updater (extracts PMIDs from outputs and fetches from PubMed)
        from synaptica.services.citations_service import update_citations

        self.registry.register_updater(
            "citations",
            partial(update_citations, str(cfg.get("synaptica_path", "")), str(cfg.get("citations_db", ""))),
        )

        # Special Case Updaters
        self.registry.register_updater("gene_list", partial(rebuild_gene_list, cfg))
        self.registry.register_updater("humando", partial(self._update_humando, cfg.get("disease_ontology_file")))

        # Context-dependent updaters (require gene list parsing)
        try:
            symbols = self._gene_symbols()
            self.registry.register_updater(
                "diseases_db", partial(update_diseases_db, str(cfg.get("diseases_db", "")), symbols)
            )
        except Exception as e:
            logger.warning("Diseases_db updater skipped: %s", e)

        try:
            pdb_ids = self._all_pdb_ids()
            self.registry.register_updater(
                "pdb", partial(download_all_pdb_structures, pdb_ids, str(cfg.get("pdb_directory", "")))
            )
        except Exception as e:
            logger.warning("PDB updater skipped: %s", e)

        # AAN generator (requires gene list + UniProt mapping + PDB directory)
        try:
            from synaptica.annotations.related_variants.aan_generator import generate_aan_for_genes

            gene_uniprot = self._gene_uniprot_map()
            pdb_dir = Path(cfg.get("pdb_directory", ""))
            aan_dir = cfg.get("aan_directory", "")
            self.registry.register_updater(
                "aan",
                partial(generate_aan_for_genes, gene_uniprot, pdb_dir, Path(aan_dir)),
            )
        except Exception as e:
            logger.warning("AAN updater skipped: %s", e)

        # VEP REST API (on-demand annotation via Ensembl)
        try:
            from synaptica.annotations.vep.rest_client import warm_cache

            symbols = self._gene_symbols()
            self.registry.register_updater(
                "vep_rest",
                partial(warm_cache, symbols),
            )
        except Exception as e:
            logger.warning("VEP REST updater skipped: %s", e)

    def _gene_symbols(self) -> List[str]:
        """Parse unique gene symbols from the master list."""
        from synaptica.utils.file_io import read_gene_list

        try:
            df = read_gene_list(self.gene_list_path)
            return df["gene"].dropna().unique().tolist()
        except Exception as e:
            logger.error("Gene symbol extraction failed: %s", e)
            return []

    def _all_pdb_ids(self) -> List[str]:
        """Extract and de-duplicate all PDB identifiers."""
        from synaptica.utils.file_io import read_gene_list

        try:
            df = read_gene_list(self.gene_list_path)
            if "PDB" not in df.columns:
                return []

            raw_ids = df["PDB"].dropna().astype(str)
            pdb_set = set()
            for row in raw_ids:
                pdb_set.update(p.strip() for p in row.split(",") if p.strip())
            return list(pdb_set)
        except Exception as e:
            logger.error("PDB ID extraction failed: %s", e)
            return []

    def _gene_uniprot_map(self) -> list[tuple[str, str]]:
        """Extract gene symbol to UniProt ID mapping."""
        from synaptica.utils.file_io import read_gene_list

        try:
            df = read_gene_list(self.gene_list_path)
            if "gene" not in df.columns or "UniProtID" not in df.columns:
                return []
            return list(zip(df["gene"], df["UniProtID"]))
        except Exception as e:
            logger.error("Gene-UniProt mapping failed: %s", e)
            return []

    @staticmethod
    def _update_humando(obo_path: Optional[str]) -> None:
        """Download Human Disease Ontology (HumanDO) file."""
        import requests

        if not obo_path:
            logger.error("HumanDO update failed: Config path is missing.")
            return

        url = "https://raw.githubusercontent.com/DiseaseOntology/HumanDiseaseOntology/main/src/ontology/HumanDO.obo"
        try:
            logger.info("Fetching HumanDO.obo...")
            resp = requests.get(url, timeout=60)
            resp.raise_for_status()
            Path(obo_path).write_text(resp.text, encoding="utf-8")
            logger.info("HumanDO.obo updated successfully.")
        except Exception as e:
            logger.error("Network error during HumanDO update: %s", e)


# ---------------- Global Accessors ---------------- #

_context: Optional[PipelineContext] = None


def init_pipeline(config_path: Path | str | None = None) -> PipelineContext:
    """Singleton-style initialization for the pipeline context."""
    global _context
    if _context is not None and config_path is None:
        return _context

    if config_path:
        load_config(cast(str, config_path) if isinstance(config_path, Path) else config_path)

    _context = PipelineContext()
    _context.initialize()
    return _context


def get_pipeline_context() -> PipelineContext:
    """Retrieve the global context or raise error if uninitialized."""
    if _context is None:
        raise RuntimeError("PipelineContext not initialized. Run 'init_pipeline()' first.")
    return _context
