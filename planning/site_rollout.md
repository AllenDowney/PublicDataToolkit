# Rolling out the rewritten sites (Task 81)

Three sites have been rewritten under Task 80: pdt-nsfg, pdt-gss and pdt-cps-asec. Each round of outside review found fewer problems, and most of the fixes went into the shared generator (`lib/pdt/site.py`), so every site picks them up when it is regenerated. This plan covers the other 16 sites: how to do them in parallel with the worker threads, and how to review them internally instead of sending each one out.

Questions for Allen are at the end.

## What the generator already does, and what each site still needs

Regenerating a site with v0.2.6 gives it the new home, About, Using, release, variable and changes pages. What regeneration can't fix is in each repository's own inputs. The three sites so far needed the same kinds of fixes:

| Input | What went wrong before it was fixed | Where it lives |
|---|---|---|
| Publisher's short name | "from Census Bureau", "NORC at the University of Chicago's documentation" | `dataset.yaml` `publisher.short_name` |
| Short title, scope, description | no scope, so pages implied full coverage; a description that listed topics after a colon | `dataset.yaml` |
| Terms | a person named; the decision mixed with what the publisher says; a notice the publisher doesn't require | `dataset.yaml` `terms.summary`, `basis`, `notice` |
| Citation | `<year>` placeholders | `dataset.yaml` `citation` |
| Design notes | "not in this slice", a task number, guidance copied from another file, a claim not checked against the publisher's documentation (CPS household standard errors) | `dataset.yaml` tables' `design.note` |
| Table labels and descriptions | internal names; facts a reader needs (noninterviewed households) missing | `dataset.yaml` tables |
| Reference descriptions | "with the same PH_SEQ" when the columns differ | `dataset.yaml` references' `description` |
| Provenance notes | internal wording ("ranges and described values go in valid_range") | the build script's origin notes |
| Rule names | a name that said the opposite of what the rule does (`cps_identical_dictionary`) | the build script |
| Facts in the data | a change in the data that the documentation comparison can't show (PERLIS 2019) | a dated link note |

The checklist in [Per-site steps](#per-site-steps) turns this table into steps.

## Per-site steps

A worker thread doing one site:

1. **Write a brief** in `planning/site_drafts/<dataset>.md`, before reading the current pages, as [`cps_asec.md`](site_drafts/cps_asec.md) and [`gss.md`](site_drafts/gss.md) do. It names the reader and their questions, has a table of how the dataset differs from the NSFG, GSS and CPS ASEC (releases, files, links between files, reference period, missing values, weights), and lists the words to use.
2. **Fix the inputs** in the table above, in the dataset's repository.
3. **Check the facts the pages state** against the data and the publisher's documentation: counts, weights (sums after implied decimals), what the design notes say about standard errors, links between files (C12), terms (the publisher's pages, read, not remembered). A fact that can't be checked comes off the page or is marked as unchecked.
4. **Regenerate and check:** `make views check` (and `make data` where the data are local), under the memory cap.
5. **Read the sampled pages as text:** home, About, Using, one release page, one changes page if any, and four or five variable pages chosen to cover the dataset's kinds of variable (an answer to a question, a weight, an ID, a derived variable, a flag, a top-coded number).
6. **Internal review** (below), then apply what survives verification.
7. **Report to main:** what changed, what the review found, what was declined and why, and any generator change needed.

A worker doesn't change `lib/` (see [Generator changes](#generator-changes)).

## Order and assignment

The 16 sites fall into four groups by how they differ from the three done so far. Doing one site from each group first finds the generator gaps early. The rest of each group then follows with fewer surprises.

| Group | Sites | Pilot | Closest site done |
|---|---|---|---|
| Cumulative or repeated cross-sections, one file | anes-cdf, ces, pisa, yrbss, nsduh, hints, brfss, nhis | anes-cdf | GSS |
| Several linked files per release | nhanes, meps, pulse | nhanes | CPS ASEC |
| Panels and time use | nlsy97, atus | nlsy97 | (none: rounds, person-years) |
| Administrative and event records | fars, chicago-crimes | fars | (none: nothing asked) |

pdt-ncvs is left out. ICPSR's terms keep its metadata unpublished, so it has no public site to revise.

Assignment (Allen, 2026-11-29: red and blue pause Tasks 78 and 79 and join). One pilot per group goes first; the other threads start at the same time, and their generator gaps go into the same batches:

| Thread | Paused | Sites, in order |
|---|---|---|
| orange | | anes-cdf (pilot), ces, pisa, yrbss |
| yellow | | nhanes (pilot), meps, pulse |
| green | | nlsy97 (pilot), atus |
| purple | Task 77 (at its wrap-up) | fars (pilot), chicago-crimes |
| red | Task 78 | nsduh, hints |
| blue | Task 79 | brfss, nhis |

Main coordinates, makes the generator changes, does a final read of each site, and brings anything about terms or the standard to Allen.

## Generator changes

The rule in [`PROJECT_BOARD.md`](../PROJECT_BOARD.md) stands: only one thread at a time changes an existing module in `lib/`. `site.py` is the module every site depends on, so main owns it for this task:

- A worker who finds a generator problem sends main the page, the wrong text, and what it should say, with the reason. The worker doesn't patch `site.py`.
- Main batches the requests, changes the generator with tests, rebuilds all 19 sites, and checks the NSFG, GSS and CPS ASEC diffs for unintended changes, as for v0.2.6.
- Main tags a version when a batch is in (v0.2.7, ...). Workers then regenerate against it.

Waiting for main's batches is the main cost of working in parallel. The pilots are meant to find most gaps in the first batch.

## Internal review

The outside reviews worked because the reviewer saw only the pages, not our reasoning, and checked them against what a researcher needs. An internal review keeps that, and adds verification:

1. **A fresh reviewer.** The prompt is in [`site_review_prompt.md`](site_review_prompt.md). The worker starts a review subagent and gives it only the sampled pages (the docs/ subset as files), the publisher's public documentation URLs, and the rubric below. It doesn't get the brief or the worker's notes, so its reading isn't anchored on ours. It returns findings ranked by priority, each a specific claim about a page.
2. **Verification before any change.** The worker checks each finding against the data, the publisher's documentation, or the generator's code, as was done for the CPS reviews (the PERLIS counts, Census's Table 14). It applies what holds and records what it declined and why. A finding about terms, or one that would change the standard, goes to main.
3. **A second pass** on the revised pages, by a new reviewer with the same inputs, to catch what the fixes broke. Stop when that pass finds nothing high-priority.
4. **Main's read.** Main reads the home page and two other pages of each site before it goes to Allen. Allen reads whatever he wants to, and Task 80's outside reviewer can still take a site where the stakes are higher.

### When a site is ready (Allen, 2026-11-30)

A site is ready when its own inputs and records (dataset.yaml, sources, the build, the records) have no open high-priority finding, it's regenerated on the current toolkit tag, and `pdt check` reports 0 failures. Findings about the generator's text go to the next toolkit version and don't hold a site back; the site picks them up when it's regenerated. A review pass is run when the repo's own inputs have changed enough to need one, not to re-find generator items. Ready sites are published in batches: main reads each, then pushes it with its Pages build moved to the current tag.

### The rubric

Drawn from the three rounds of outside review. Each question is one the reviews raised more than once.

- **Accuracy of claims about the publisher:** terms, citation, what the publisher's documentation says about weights and standard errors. Is each claim sourced, and does the source say it?
- **Overclaiming:** "Same", "Nothing changed", "comparable", "every code", "complete". Is each claim limited to what was compared?
- **Source and derived facts:** is it clear which facts came from the publisher, the data, a rule or a judgment? Are judgments dated?
- **Variables that aren't answers:** weights, IDs, flags, derived classifications, counts. Do their pages avoid "who was asked", "response codes", "answers"?
- **Numbers:** implied decimals, top codes, ranges as stored and as extracted, special values inside a range.
- **Examples:** do the extraction commands use the file's full key, the right weight, and related variables (a flag and its target)? Would they run?
- **Links between files and releases:** are the matching columns named on both sides? Is the basis for each connection stated, without implying equivalence?
- **Data changes the documentation hides:** where a variable's documentation changed between releases, do the counts in the data agree with the change?
- **Plain language:** internal names, rule wording, jargon, a reader's first question unanswered.
- **The reader's questions:** for this dataset's typical user, can each page answer what they came for?

### Cost

A review subagent reads about 10 pages and some publisher documentation, a modest run per pass. Two or three passes per site, for 16 sites, is roughly 40 review runs, each far cheaper than a round trip to an outside reviewer. Use Sonnet for the reviewer by default. Use Opus where the pilot shows Sonnet missing the kinds of problems the outside reviews found. Comparing the pilot's internal review with the outside reviews of the CPS ASEC is the check.

**Calibrating the review on a site already reviewed:** before the pilots, run the internal review on pdt-cps-asec as it was before the second outside review (commit 7de14ad's pages) and compare its findings with that review's. If it finds most of the high-priority items (PERLIS, ranges, keys, "who was asked"), the process is ready. If not, revise the rubric first.

## Publishing

Workers commit locally in the dataset repos and don't push, as now. When a site has passed its internal review and main's read, main asks Allen. Pushing a site and moving its Pages workflow to the current tag is one step per site, as for pdt-cps-asec and pdt-gss.

## Decisions (Allen, 2026-11-29)

1. Internal review for every site; an outside review only when Allen asks for one.
2. Calibrate the internal review on pdt-cps-asec's pages from before the second outside review, before the threads start.
3. Red and blue pause Tasks 78 and 79 and take sites now.
4. Each site is pushed on its own, with Allen's OK, when it has passed internal review and main's read.
