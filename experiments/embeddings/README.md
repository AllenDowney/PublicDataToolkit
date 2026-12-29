# Embedding experiments (Task 98)

Experiments for the [embedding search design](../../planning/embeddings_design.md): Stage 0 (exploration) now, Stage 1 (the retrieval benchmark) later. The records come from `../pdt-gss`, which must be checked out next to this repo.

| File | What |
|---|---|
| `environment.yml` | the `pdt-embed` environment: PyTorch on the CPU, sentence-transformers, UMAP, plotly, rank-bm25 |
| `gssembed.py` | loads pdt-gss records with corrections applied, renders the text templates, embeds with a cache |
| `make_stage0.py` | writes `stage0_explore.ipynb` from its cells |
| `stage0_explore.ipynb` | Stage 0: neighbours, similarity distributions, maps, wording, examples as queries, a first look at models and templates |

Git ignores `cache/` (the vectors) and the interactive HTML maps: both are derived from NORC's text, and whether to publish vectors waits for Stage 4.

Stage 0 doesn't query or pick examples from the two topics held out for Stage 1, gender roles and economic insecurity; `gssembed.HELD_OUT_SUBJECTS` lists the subjects it leaves out of maps.

```bash
mamba env create -f experiments/embeddings/environment.yml
cd experiments/embeddings
~/miniforge3/envs/pdt-embed/bin/python make_stage0.py
~/miniforge3/envs/pdt-embed/bin/jupyter nbconvert --to notebook --execute --inplace stage0_explore.ipynb
```
