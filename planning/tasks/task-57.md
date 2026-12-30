# Task 57 — Design: topic annotation vs. belief-module groups

**Status:** `DOING (blue)`. The design is written and waits for the coordinator's review. Nothing is built.

Assigned by the coordinator on 2026-11-20, after Task 53: design the §7.5 comparison of a religion topic annotation versus belief-module groups, and how to measure it. Don't build it until the design has been read.

**The design:** [`planning/topic_annotation_design.md`](../topic_annotation_design.md).

**Findings:**
- **Modules don't help religion.** Of the 242 GSS hits, the religion modules cover 143, all already in the publisher's subject "Religion" (205), and they add 64 variables outside the key.
- **Variant groups by rule help a little.** `-v`/`-nv` experiment versions and `_next` follow-ons take coverage from 0.86 to 0.90.
- **About 25 hits need an annotation.** They have no subject, module or battery.
- **The key's candidate rules make a keyword annotation circular,** so the design uses a model annotation blind to the key, adjudicates every new item, samples 300 non-candidates to estimate what the key misses, and adds a second topic.

**Decisions needed** (from the design):
1. Variant groups: a group kind, or a link relation? (coordinator)
2. A budget and a model for annotating 6,943 records, about 1M input tokens. (Allen)
3. The second topic, and its key's reader.
4. Whether to include the ANES and NSFG slices.

**What Task 98 learned that bears on this design** (2026-12-30; details in [`planning/embeddings_design.md`](../embeddings_design.md)). These are inputs for the design's review, not decisions about it.
- Decision 1 is partly overtaken. Allen decided that pdt-gss builds `variants` as a group kind (already defined in STANDARD.md §5), by the rule `variants_from_name_suffix` 0.1: 96 groups, 236 variables, from the suffixes `v`, `nv`, `g`, `x`, `y`, `z`. The rule doesn't cover the `_next` follow-ons that this design counts. STANDARD.md now says a variants group records versions, not that they're interchangeable.
- pdt-gss now has module groups: 97, from gssrdoc's modules, origin `upstream_package`. The finding that modules don't help religion still holds for coverage. But a module's name helps find follow-ups whose own text says nothing about the topic (`agerborn` and `numrborn`, in "Spirituality and Religion").
- `pdt search` has an experimental `similar` filter, an embedding search that is always `approximate`. It's in the agents' SKILL.md. It's another route to the items that this design says need an annotation:
  - Ranking only the variables outside the Religion subject, one query puts 27 of the key's 37 hits there in the top 100 and 33 in the top 200 (round 3).
  - Of the 26 religion hits with no subject, 25 get Religion as the top subject suggested by their nearest neighbours (round 7).
  - In the eval harness, two agents with the command found 0.958 and 0.944 of the mental-health hits, against 0.775 and 0.930 for two without it (round 8). That's too few runs to measure the effect.
  - Whether the comparison should include similarity search beside the annotation and the groups is a question for the coordinator.
- For mental health, the neighbours' subjects reproduce NORC's split. Only 2 of the 20 untagged hits get Mental Health; the rest get Feelings or Health. A model annotation blind to the publisher's subjects might not share that split.
- Checking the keys: the embeddings' top items that the key doesn't list make a short candidate list for checking it, and it could complement the design's sample of 300 non-candidates. In round 4, the first unlisted item ranks 113 for religion but 7 for mental health. The candidates read so far are listed in the design doc's rounds 4 and 6; whether any belong in the keys is Allen's call.
- Cost: on the laptop's CPU, embedding the 6,943 records with bge-small takes about three minutes. That's a reference point for decision 2's budget for model annotation.

**Files:** `planning/topic_annotation_design.md` and this file. Building would add files in pdt-gss's `metadata/annotations/` and `metadata/groups.jsonl` (through its build), and in `eval/`.
