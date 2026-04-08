""" 
Parses the Grantham substitution matrix

Matrices are downloaded from the AAIndex website: https://www.genome.jp/aaindex/
"""
import re
import numpy as np

from synaptica.utils.logging import get_logger

logger = get_logger("annotations.residue_metrics.metrices")

grantham_str = """H GRAR740104
D Chemical distance (Grantham, 1974)
R PMID:4843792
A Grantham, R.
T Amino acid difference formula to help explain protein evolution
J Science 185, 862-864 (1974)
M rows = ARNDCQEGHILKMFPSTWYV, cols = ARNDCQEGHILKMFPSTWYV
      0.
    112.      0.
    111.     86.      0.
    126.     96.     23.      0.
    195.    180.    139.    154.      0.
     91.     43.     46.     61.    154.      0.
    107.     54.     42.     45.    170.     29.      0.
     60.    125.     80.     94.    159.     87.     98.      0.
     86.     29.     68.     81.    174.     24.     40.     98.      0.
     94.     97.    149.    168.    198.    109.    134.    135.     94.      0.
     96.    102.    153.    172.    198.    113.    138.    138.     99.      5.      0.
    106.     26.     94.    101.    202.     53.     56.    127.     32.    102.    107.      0.
     84.     91.    142.    160.    196.    101.    126.    127.     87.     10.     15.     95.      0.
    113.     97.    158.    177.    205.    116.    140.    153.    100.     21.     22.    102.     28.      0.
     27.    103.     91.    108.    169.     76.     93.     42.     77.     95.     98.    103.     87.    114.      0.
     99.    110.     46.     65.    112.     68.     80.     56.     89.    142.    145.    121.    135.    155.     74.      0.
     58.     71.     65.     85.    149.     42.     65.     59.     47.     89.     92.     78.     81.    103.     38.     58.      0.
    148.    101.    174.    181.    215.    130.    152.    184.    115.     61.     61.    110.     67.     40.    147.    177.    128.      0.
    112.     77.    143.    160.    194.     99.    122.    147.     83.     33.     36.     85.     36.     22.    110.    144.     92.     37.      0.
     64.     96.    133.    152.    192.     96.    121.    109.     84.     29.     32.     97.     21.     50.     68.    124.     69.     88.     55.      0.
"""

miyata_str = """
H MIYT790101
D Amino acid pair distance (Miyata et al., 1979)
R PMID:439147
A Miyata, T., Miyazawa, S. and Yasunaga, T.
T Two types of amino acid substitutions in protein evolution
J J. Mol. Evol. 12, 219-236 (1979)
M rows = ARNDCQEGHILKMFPSTWYV, cols = ARNDCQEGHILKMFPSTWYV
      0.
    2.92      0.
    1.78    2.04      0.
    2.37    2.34    0.65      0.
    1.39    3.06    2.83    3.48      0.
    1.92    1.13    0.99    1.47    2.48      0.
    2.46    1.45    0.85    0.90    3.26    0.84      0.
    0.91    3.58    1.96    2.37    2.22    2.48    2.78      0.
    2.17    0.82    1.29    1.72    2.56    0.32    0.96    2.78      0.
    2.69    2.49    3.37    3.98    1.63    2.57    3.39    3.60    2.45      0.
    2.76    2.62    3.49    4.10    1.65    2.70    3.53    3.67    2.59    0.14      0.
    2.96    0.40    1.84    2.05    3.27    1.06    1.14    3.54    0.79    2.84    2.98      0.
    2.42    2.29    3.08    3.69    1.46    2.30    3.13    3.34    2.19    0.29    0.41    2.63      0.
    3.23    2.47    3.70    4.27    2.24    2.81    3.59    4.14    2.63    0.61    0.63    2.85    0.82      0.
    0.06    2.90    1.80    2.40    1.33    1.92    2.48    0.97    2.15    2.62    2.70    2.94    2.36    3.17      0.
    0.51    2.74    1.31    1.87    1.84    1.65    2.06    0.85    1.94    2.95    3.04    2.71    2.67    3.45    0.56      0.
    0.90    2.03    1.40    2.05    1.45    1.12    1.83    1.70    1.32    2.14    2.25    2.10    1.86    2.60    0.87    0.89      0.
    4.23    2.72    4.39    4.88    3.34    3.42    4.08    5.13    3.16    1.72    1.73    3.11    1.89    1.11    4.17    4.38    3.50      0.
    3.18    2.02    3.42    3.95    2.38    2.48    3.22    4.08    2.27    0.86    0.94    2.42    0.93    0.48    3.12    3.33    2.45    1.06      0.
    1.85    2.43    2.76    3.40    0.86    2.13    2.97    2.76    2.11    0.85    0.91    2.70    0.62    1.43    1.79    2.15    1.42    2.51    1.52      0.
"""

sneath_pc1_str = """
H SNEP660101
D Principal component I (Sneath, 1966)
R PMID:4291386
A Sneath, P.H.A.
T Relations between chemical structure and biological activity in peptides
J J. Theor. Biol. 12, 157-195 (1966)
C 
I    A/L     R/K     N/M     D/F     C/P     Q/S     E/T     G/W     H/Y     I/V
   0.239   0.211   0.249   0.171   0.220   0.260   0.187   0.160   0.205   0.273
   0.281   0.228   0.253   0.234   0.165   0.236   0.213   0.183   0.193   0.255
"""

def parse_sneath(matrix_str: str):
    lines = [l.strip() for l in matrix_str.splitlines() if l.strip()]

    # ---- find column pair line ----
    pair_line = None
    for l in lines:
        if l.startswith("I"):
            pair_line = l
            break

    pairs = re.findall(r"[A-Z]/[A-Z]", pair_line)

    # split into full AA list
    cols = []
    for p in pairs:
        a, b = p.split("/")
        cols.extend([a, b])

    rows = cols.copy()

    # ---- read numeric rows ----
    value_lines = []
    for l in lines:
        if re.match(r"^[0-9\.\s]+$", l):
            value_lines.append([float(x) for x in l.split()])

    values = np.array(value_lines)

    if values.shape != (2, 10):
        raise ValueError("Unexpected Sneath matrix shape")

    # ---- expand to 20x20 ----
    matrix = np.zeros((20, 20))

    for row_block in range(2):
        for col_block in range(10):

            val = values[row_block, col_block]

            r1 = row_block * 10 + col_block
            r2 = r1 + 10 if row_block == 0 else None

            c1 = col_block * 2
            c2 = c1 + 1

            matrix[r1, c1] = val
            matrix[r1, c2] = val

            if r2 is not None and r2 < 20:
                matrix[r2, c1] = val
                matrix[r2, c2] = val

    aa_to_idx = {aa: i for i, aa in enumerate(rows)}

    lookup = {(rows[i], cols[j]): matrix[i, j]
              for i in range(20)
              for j in range(20)}

    #return matrix, aa_to_idx, lookup
    return lookup


def parse(matrix_str: str) -> dict[tuple[str,str], float]:
    """ 
    Parse amino acid matrices from string representation
    """
    lines = matrix_str.splitlines()

    # Extract amino acid order
    aa_line = next(l for l in lines if "rows =" in l)
    aa_order = re.search(r"rows\s*=\s*([A-Z]+)", aa_line).group(1)

    lookup = {}
    data_rows = []

    # Collect numeric rows
    for line in lines:
        line = line.strip()
        if re.match(r"^[0-9\.\s]+$", line):
            nums = [float(x) for x in line.split()]
            data_rows.append(nums)

    # Fill lookup table
    for i, row in enumerate(data_rows):
        aa_i = aa_order[i]
        for j, value in enumerate(row):
            aa_j = aa_order[j]
            lookup[(aa_i, aa_j)] = value
            lookup[(aa_j, aa_i)] = value  # symmetric

    return lookup


GRANTHAM_MATRIX = parse(grantham_str)
MIYATA_MATRIX = parse(miyata_str)
SNEATH_MATRIX = parse_sneath(sneath_pc1_str)
logger.info("Parsed amino acid residue metrices")

def distance(ref_aa: str, alt_aa: str, matrix_name: str):
    assert len(ref_aa) == 1, f'Expecting single letter Amino acid, got: {ref_aa}'
    assert len(alt_aa) == 1, f'Expecting single letter Amino acid, got: {alt_aa}'

    if matrix_name.lower() == 'grantham':
        return GRANTHAM_MATRIX[(ref_aa, alt_aa)]
    elif matrix_name.lower() == 'miyata':
        return MIYATA_MATRIX[(ref_aa, alt_aa)]
    elif matrix_name.lower() == 'sneath_pc1':
        return SNEATH_MATRIX[(ref_aa, alt_aa)]
    else:
        supported = 'grantham, miyata, sneath_pc1'
        err_str = f"Unsupported substitution matrix: {matrix_name}, currently supported: {supported}"
        logger.error(err_str)
        raise ValueError(err_str)


if __name__ == "__main__":
    matrix = parse(grantham_str)
    print('matrix:', matrix)
