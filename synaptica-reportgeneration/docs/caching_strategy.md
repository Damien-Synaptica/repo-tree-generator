# Caching Strategy

## Philosophy

The pipeline follows a **load-once, lookup-many** pattern. When processing hundreds of thousands of variants, the cost of file I/O or API calls per variant is prohibitive. Instead, all external data is loaded into memory at startup and variant lookups become O(1) dictionary hits.

## Cache Initialization Timeline

At import time (when `PipelineContext.initialize()` is called):

```
1. VEP Cache
   Reads combined_vep_output_across_splits.csv (~millions of rows)
   Builds: {variant_id: {scores, consequence, gnomad_af, ...}}
   Memory: Several GB

2. UniProt Cache (3 sub-caches)
   For each gene: parses {gene}.xml
   Builds: gene_info_cache, features_cache, disease_cache
   Memory: Hundreds of MB

3. ClinVar Cache
   Connects to Synaptica.db (SQLite)
   Loads all variants grouped by (gene, position)
   Memory: Hundreds of MB

4. AAN Cache (Related Variants)
   Loads all {gene}_AAN.pickle files
   Memory: Tens of MB per gene

5. Functional Predictions Cache
   Reads Bosselman parquet → dict
   Reads MissION CSV → dict
   Reads Literature TSV → dict
   Memory: < 100 MB

6. IUPHAR Cache
   Reads interactions.csv → DataFrame
   Memory: < 50 MB

7. HPA Expression Cache
   Reads 7+ TSV files → DataFrames
   Memory: Hundreds of MB

8. Diseases Cache
   Reads per-gene TSVs + Disease Ontology OBO
   Builds depth lookup for DO terms
   Memory: < 100 MB

9. LitVar2 Index
   Builds/loads gene → byte-offset index
   Memory: < 50 MB (index only, data read on demand)

10. Treatment, MedGen, ClinGen, Subcellular
    Small datasets loaded into dicts
    Memory: < 50 MB combined
```

## Total Memory Footprint

Estimated 8-16 GB at runtime, dominated by the VEP output cache.

## Per-Variant Lookup

After initialization:
- All lookups are dictionary gets: O(1)
- No file I/O, no API calls, no database queries
- Typical per-variant annotation: **< 100ms**

## Cache Implementation

### MemoryCache
Simple dict-backed cache (`synaptica.caching.memory_cache`):
```python
cache = MemoryCache("vep")
cache.put_many(loaded_data)
result = cache.get(variant_id)
```

### DiskCache
JSON file-backed cache for expensive intermediate results:
```python
disk = DiskCache("data/indexes")
disk.put("litvar_gene_index", index_data)
index = disk.get("litvar_gene_index")
```

### Decorators
```python
@cached(my_cache)
def expensive_lookup(key):
    ...

@preloaded(my_cache)
def fast_lookup(key):
    return my_cache.get(key)
```
