"""Missense variant generator.

Generates all possible single nucleotide variants (SNVs) that cause
amino acid changes for each gene, plus DNVs and TNVs.
"""

from pathlib import Path

import pandas as pd

from synaptica.utils.logging import get_logger

logger = get_logger("annotations.vep.generator")

# Standard genetic code
CODON_TABLE = {
    "TTT": "F", "TTC": "F", "TTA": "L", "TTG": "L",
    "CTT": "L", "CTC": "L", "CTA": "L", "CTG": "L",
    "ATT": "I", "ATC": "I", "ATA": "I", "ATG": "M",
    "GTT": "V", "GTC": "V", "GTA": "V", "GTG": "V",
    "TCT": "S", "TCC": "S", "TCA": "S", "TCG": "S",
    "CCT": "P", "CCC": "P", "CCA": "P", "CCG": "P",
    "ACT": "T", "ACC": "T", "ACA": "T", "ACG": "T",
    "GCT": "A", "GCC": "A", "GCA": "A", "GCG": "A",
    "TAT": "Y", "TAC": "Y", "TAA": "*", "TAG": "*",
    "CAT": "H", "CAC": "H", "CAA": "Q", "CAG": "Q",
    "AAT": "N", "AAC": "N", "AAA": "K", "AAG": "K",
    "GAT": "D", "GAC": "D", "GAA": "E", "GAG": "E",
    "TGT": "C", "TGC": "C", "TGA": "*", "TGG": "W",
    "CGT": "R", "CGC": "R", "CGA": "R", "CGG": "R",
    "AGT": "S", "AGC": "S", "AGA": "R", "AGG": "R",
    "GGT": "G", "GGC": "G", "GGA": "G", "GGG": "G",
}

BASES = ["A", "C", "G", "T"]


def generate_snvs_for_cds(cds: str, gene: str) -> list[dict]:
    """Generate all possible missense SNVs for a coding sequence.

    For each codon, mutates each nucleotide position to the three
    alternative bases, translates the mutant codon, and keeps only
    those that produce a different amino acid (missense).

    Args:
        cds: Coding DNA sequence (uppercase).
        gene: Gene symbol.

    Returns:
        List of dicts with gene, original_aa, position, substituted_aa.
    """
    variants = []
    codons = [cds[i:i + 3] for i in range(0, len(cds) - 2, 3)]

    for codon_idx, codon in enumerate(codons):
        if len(codon) != 3:
            continue

        ref_aa = CODON_TABLE.get(codon.upper(), "X")
        if ref_aa in ("*", "X"):
            continue

        position = codon_idx + 1  # 1-based protein position

        seen = set()
        for nuc_pos in range(3):
            ref_base = codon[nuc_pos]
            for alt_base in BASES:
                if alt_base == ref_base.upper():
                    continue
                mutant = list(codon.upper())
                mutant[nuc_pos] = alt_base
                mutant_codon = "".join(mutant)
                alt_aa = CODON_TABLE.get(mutant_codon, "X")

                if alt_aa != ref_aa and alt_aa not in ("*", "X"):
                    key = (ref_aa, alt_aa)
                    if key not in seen:
                        seen.add(key)
                        variants.append({
                            "gene": gene,
                            "original_aa": ref_aa,
                            "position": position,
                            "substituted_aa": alt_aa,
                        })

    return variants


def generate_all_variants(
    gene_list_path: str,
    output_path: str,
    cds_dir: str | None = None,
) -> pd.DataFrame:
    """Generate all possible missense variants for all genes.

    Args:
        gene_list_path: Path to gene_list.csv.
        output_path: Path to write All_SNVs_All_Genes.csv.
        cds_dir: Directory with per-gene CDS files (optional).

    Returns:
        DataFrame of all generated variants.
    """
    from synaptica.utils.file_io import read_gene_list

    gene_list = read_gene_list(gene_list_path)
    all_variants = []

    for _, row in gene_list.iterrows():
        gene = row["gene"]
        # CDS would be fetched from Ensembl or loaded from file
        if cds_dir:
            cds_file = Path(cds_dir) / f"{gene}_cds.txt"
            if cds_file.exists():
                cds = cds_file.read_text().strip()
                variants = generate_snvs_for_cds(cds, gene)
                all_variants.extend(variants)
                logger.info("Generated %d SNVs for %s", len(variants), gene)

    df = pd.DataFrame(all_variants)
    if not df.empty:
        df.to_csv(output_path, index=False)
        logger.info("Saved %d total variants to %s", len(df), output_path)

    return df
