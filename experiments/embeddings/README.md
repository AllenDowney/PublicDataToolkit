# Embedding experiments (Task 98)

Notebooks for the [embedding exploration](../../planning/embeddings_design.md). The records come from `../pdt-gss`, which must be checked out next to this repo.

| File | What |
|---|---|
| `environment.yml` | the `pdt-embed` environment: PyTorch on the CPU, sentence-transformers, UMAP, plotly, rank-bm25 |
| `gssembed.py` | loads pdt-gss records with corrections applied, renders the text templates, embeds with a cache |
| `make_stage0.py` | writes `stage0_explore.ipynb` from its cells |
| `stage0_explore.ipynb` | round 1: neighbours, similarity distributions, maps, wording, examples as queries, a first look at models and templates |
| `make_stage0b.py`, `stage0_round2.ipynb` | round 2: centering and removing top components; nomic-embed-text-v1.5 |
| `make_round3.py`, `round3_outside_subject.ipynb` | round 3: ranking outside the Religion subject, embeddings and BM25 side by side |
| `make_round4.py`, `round4_misses.ipynb` | round 4: the hits ranked lowest and the top items the key doesn't list, for religion and mental health |
| `make_round5.py`, `round5_related.ipynb` | round 5: nearest neighbours as related variables; how many are battery siblings; neighbours of untagged variables |
| `make_round6.py`, `round6_specific_queries.ipynb`, `round6_queries.yaml` | round 6: eight specific queries per topic, written by a fresh agent, against one general query |
| `make_round7.py`, `round7_versions_orphans.ipynb` | round 7: near-duplicate pairs as versions; subjects suggested for untagged variables, checked on tagged ones |
| `make_families_report.py`, `families_report.md` | question families outside any battery (round 7's groups), classified by name and waves, as a reading list for pdt-gss |
| `similar_cmd.py` | round 8: the eval harness's `similar` command (`eval/harness/setup_run.py --similar`); runs are in `eval/runs/gss_mental_health_full-*` |

Git ignores `cache/` (the vectors) and the interactive HTML maps: both are derived from NORC's text, and whether vectors could be published is a terms question for later.

Rounds 1 and 2 left gender roles and economic insecurity out of maps and examples (`gssembed.HELD_OUT_SUBJECTS`), from an earlier plan that held those topics out; nothing is held out now.

```bash
mamba env create -f experiments/embeddings/environment.yml
cd experiments/embeddings
~/miniforge3/envs/pdt-embed/bin/python make_stage0.py
~/miniforge3/envs/pdt-embed/bin/jupyter nbconvert --to notebook --execute --inplace stage0_explore.ipynb
```
