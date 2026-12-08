# Names when the publisher renumbers

A design note for Allen's decision on §3.2 of [alpha_round_2_triage.md](alpha_round_2_triage.md) (Task 94). Written 2026-12-08 by Claude (orange). No code or site has been changed for it.

## 1. The problem

A lineage (STANDARD §5.5) is one variable across releases. Its name is what `load` takes and what the variable's page URL is. That name is one of its members' names, and it stays fixed once given. CDC numbers YRBS questions by position, so each release gives the same name to a different item. A lineage named after one release's name then collides with another release's item of that name.

What pdt-yrbss does today (all checked against the local clone, 2026-12-08):

| Asked for | In | Gets | The release's own item of that name |
|---|---|---|---|
| `load(["q24"])` | sadc-2023 | electronic bullying (2023's `q25`) | bullying at school |
| `load(["q41"])` | sadc-2025 | 2025's `q40` | 2025's `q41`, which is in lineage `q42` |
| `load(["q16"])` | sadc-2025 | physical fighting (2025's `q15`) | 2025's `q16` (not in the slice) |
| `load(["q65"])` | sadc-2021 | an empty column, "not_connected" | sexual identity (lineage `q62`) |

`load`'s report does name the release's own column, for example "q24: sadc-2023 q25". But the column comes back named `q24`, and no caution appears. The pages show the same split: `q41.html` is titled "q40", `q16.html` "q15" and `q65.html` "q63". The URL uses the lineage name, while the title uses the latest member's name.

Which release's names the lineages carry depends on when each variable joined the slice:
- Variables in the slice before sadc-2025 carry their 2023 names (`q16`, `q28`).
- Variables added afterwards carry their 2025 names (`q23` is bullying at school, which 2023 calls `q24`).

So one client needs 2023 names for some variables and 2025 names for others, and nothing tells it which.

Three things in the toolkit combine to do this:
1. **Naming** (`lineages.update`): a new lineage takes its latest record's name unless another *lineage* already has that name. It doesn't check other lineages' *member* names, so `q65` was free even though sadc-2021's `q65` belongs to lineage `q62`.
2. **Resolving** (`lineages.resolve`, then `loader._resolve`): a lineage name or alias wins before member names are considered. A member name in several lineages is already refused ("q25 names records in 2 different variables"), but only when it isn't also a lineage name.
3. **Checking**: C2's same-name warning (`check_name_reuse`) compares every pair of releases that share a name, but it warns only when one of the two records has a direct link to a differently named record in the other release. Links run between consecutive releases, so it misses `q57`: sadc-2021's `q57` is in lineage `q56` and sadc-2025's `q57` is in lineage `q59`, and no link joins either to sadc-2021 or sadc-2025 directly.

## 2. The count

Method: for each of the 19 sites' clones (read-only, toolkit at HEAD), I counted two things:
- C2's same-name warnings;
- names a client could pass that point to more than one active lineage in a table: a lineage name, an alias, a member name or a `published_name`.

The script is in the scratchpad, not the repo.

| Site | Lineages | C2 warnings | Names in more than one lineage | Kind |
|---|---|---|---|---|
| pdt-yrbss | 43 | 18 | 19 (16 of them lineage names) | different items: renumbering |
| pdt-brfss | 69 | 0 | 12 | same variable, unlinked: `SEX`, `SEXVAR`, `_STATE`, `_STSTR`, `INCOME2`, `INCOME3`, `ALCDAY4`, `ALCDAY5`, `IYEAR`, `LSATISFY`, `SMOKE100`, `ADDEPEV2` |
| pdt-pisa | 49 | 0 | 9 | same variable, unlinked: `BELONG`, `CNT`, `ESCS`, `PV1READ`–`PV5READ`, `W_FSTUWT` |
| pdt-hints | 865 | 0 | 5 | same variable, unlinked: `HHID`, `STRATUM`, `VAR_STRATUM`, `VAR_CLUSTER`, `ProbCare_RedoTest` |
| pdt-nsduh | 59 | 0 | 3 | same variable, unlinked: `QUESTID2`, `VEREP`, `VESTR_C` |
| pdt-ces | 46 | 0 | 1 | same variable, unlinked: `common/caseid` |
| the other 13 | | 0 | 0 | |

The other 13 are pdt-anes-cdf, -atus, -chicago-crimes, -cps-asec, -fars, -gss, -meps, -ncvs, -nhanes, -nhis, -nlsy97, -nsfg and -pulse.

pdt-yrbss's 19 are `q24`–`q29`, `q41`, `q42`, `q46`, `q57`, `q65`, `q85`, `qn24`–`qn29` and `qn85`.

The "Kind" column comes from a test the code can apply: do two of the lineages a name points to have members in the same release? If so, the release holds two different variables, and the name means different items. If not, the lineages follow one another in time, and one variable has been split. The test separates the 49 exactly: all 19 of pdt-yrbss's names have overlapping lineages, and none of the other 30 do.

The two kinds have different causes:
- **Different items under one name** is YRBS alone. Only a publisher that numbers questions by position does it.
- **One variable split into `NAME`, `NAME@2024`, …** happens because no link joins its releases (the publisher's documentation changed, or the item was recoded). The name is right; the link is missing. Yellow's finding 1 (task-94.md) is this case. pdt-brfss #2 and decision §3.1 (`codes_extended`) address some of it.

**Clients.**

| Client | Names it passes | In the 49 |
|---|---|---|
| MarriageNSFG (`nsfg/marriage.py`, one `load` call) | 46 pdt-nsfg names and concept ids | none (pdt-nsfg has no clashing names) |
| TeenMentalHealthYRBS (blue) | `qn26`, `qn27`, `q28`, `q29` and others | 4, each meaning 2023's item, as intended |
| ObesityBRFSS (red) | `SEX`, `SEXVAR`, `_STATE`, `INCOME2`, `INCOME3`, each with its `@release` parts listed beside it | 5, each meaning that exact lineage, on purpose |
| Loneliness (green) | NHIS and ATUS names | none |

Red's case matters for the options. Red works around missing links by asking for every part (`["SEX@2015", "SEX", "SEX1", "SEXVAR@2021", …]`), and means the plain name as one exact lineage. Refusing every name in more than one lineage would break that code, though nothing in it is wrong.

## 3. The options

In short: (a) changes YRBS's names and breaks nothing until a later refusal; (b) breaks clients at once unless it's limited to names that mean different items; (c) changes nothing and fixes nothing.

From §3.2 and review_4.md item 5:

- **(a) Lineage ids that aren't any release's name**, such as a slug from the question. Each release's name resolves as `release:name`.
- **(b) `load` refuses a name that means different variables in different releases**, and asks for the lineage id or `release:name`. Warn first; count first (done above).
- **(c) Concepts only**: cross-release names come from hand-declared concepts (STANDARD §5.6). Lineage names stay as they are.

| | (a) ids that aren't release names | (b) refuse ambiguous names | (c) concepts only |
|---|---|---|---|
| **lineages.py's namespace** | Aliases are one flat namespace per table: a lineage's name and aliases. Today that namespace and the member names overlap. (a) separates them: lineage ids in one namespace, member names reached only through `release:name`, or bare when unique. Needs a naming rule for the ids and a new invariant: a lineage name or alias is never a member name in another lineage of its table. `update`'s `taken` set must include member names. | No change to the file. `_resolve` checks member names before taking a lineage-name hit, and refuses when they point elsewhere. | No change. Concepts already live in `dataset.yaml`, and C2 already fails a concept id that names a variable. |
| **Page URLs and `load` names** | YRBS's URLs and column names change, from `q41.html` and column `q41` to, say, `alcohol_current.html` and `alcohol_current`. The old URLs could become one page per clashing name, listing each release's item with links, which keeps old links working and explains the clash. `release:name` is new syntax in `load` and on pages. | URLs unchanged. `load` names unchanged, but a clashing name fails with the choices listed. Needs `release:name` too, or the error has nothing to offer for a release's own item. | URLs and names unchanged; the clashes stay. A concept id is a further name, and a hand-written concept is needed for every YRBS item. It is the only option that leaves the namespace code alone, and C2 already keeps concept ids distinct from every release's names. |
| **Existing clients** | YRBS clients: blue's 4 names. They can't simply stay as aliases, since an alias equal to another lineage's member name breaks the invariant. A deprecation period keeps them resolving, with a warning. Other sites unaffected. MarriageNSFG unaffected. | Everywhere at once: blue's 4 and red's 5 refused. MarriageNSFG unaffected. Narrowed to C2's kind (a name linked to a different name in another release), only YRBS's 19 are refused. | None. |
| **Harmonization tier 2** ([harmonization.md](harmonization.md)) | Tier 2 already allows a declared chain name (`chain_names`, origin hand) and titles the page by it. (a) uses that route, set by a rule for a whole dataset. It also adds the invariant, which tier 2 lacks. Tier 2's "standard name of the latest member" became "stable once given" in STANDARD §5.5. YRBS shows why neither alone is enough when names are positions. | Tier 2 unchanged. The chain name stays a release's name and stays ambiguous; (b) only stops it being used silently. | Tier 2 unchanged. Concepts sit outside the chain: a concept is a judgment, a chain is links. |
| **What it fixes** | The cause for YRBS: no lineage name is a position. | The silent wrong answer, everywhere. Not the URL/title split, and not the mixed 2023/2025 naming. | Nothing about the clash itself. |

Two fixes apply under every option, because they're bugs whichever way the names go:
- **Page titles.** The page is titled by the latest member's name (`q41.html` → "q40"), against tier 2 ("the variable page is titled by [the chain name]"). Title it by the lineage name, and list each release's name under it.
- **C2 by lineage.** Warn when two records with the same name are in different lineages, whether or not a link touches them (`q57`). That is the same test the `load` warning below uses.

## 4. Recommendation and migration path

**Recommended:** (a) for datasets whose publisher numbers questions by position, which today is pdt-yrbss alone. Add `release:name` and a warning everywhere. Refuse only the kind of name (b) is about: one that means different items. Leave names split by a missing link resolvable, with a warning. Their fix is the link, and refusing them would break red's working code.

Ids for YRBS: a slug of CDC's short SAS label when the lineage is first named, for example `physical_fighting` or `considered_suicide`, then kept stable like every lineage name.
- **Which lineages.** Every question lineage (`q…` and `qn…`), not only the 19 that clash today: any q-name will clash after CDC's next renumbering. Sample and demographic variables (`year`, `weight`, `PSU`, `age`, `sex`, `grade`, `race4`) keep their names, which CDC doesn't renumber.
- **Recodes.** A `qn` lineage takes its question's id plus `_qn` (`considered_suicide_qn`). The pair stays visible, and CDC's own long qn labels aren't used.
- **Label changes.** CDC's labels change between releases (the `labels_changed` links of pdt-yrbss #4), so the slug comes from the label at naming time and doesn't follow later changes.
- **Collisions.** Two items with the same short label: the later one gets `@release`, as `lineages.update` already does for names.
- **Overrides.** A hand override in slice.yaml, with author and date, covers a bad slug. That's tier 2's `chain_names`.
- **Concept ids.** An id must not equal a concept id. C2 would check both.

**How old names keep working.** They can't be aliases: `q28` is also a member name of lineage `q29` (sadc-2021's `q28`), so an alias would break the invariant on day one. A new lineage field, `deprecated_names`, holds them, with the version that removes them.
- `resolve` checks it last, after names, aliases and member names, and always warns, naming the new id.
- The invariant exempts these names until the removal version.
- This is a change to `schema/lineage.schema.json` and STANDARD §5.5, made in v0.6.0 so the site can use it.

**The warning, by kind.** Using the test in §2:
- A name whose lineages overlap in a release (different items) gets a caution every time, naming each release's item and the `release:name` form.
- A name whose lineages follow one another (one variable, split) gets a line in the report, not a caution: "SEX is also the name of SEX@2015's 2015 record". That is yellow's finding 1. Red's exact lineage names then load without warnings.

**Other interactions.**
- Retired names: the rules are unchanged. A slug-named lineage that is later split retires its slug as any name is retired.
- `published_name`: it is the third stage of `_resolve`, and no YRBS record has one, so it has no effect on (a).
- Syntax: `release:name` is a member name in one release (`sadc-2021:q65`); `name@release` is a lineage name (red's `SEX@2015`). They look alike and mean different things; the `load` docs and the error messages must say so. `table=` applies to both as it does to plain names.
- Naming new lineages (`taken` including member names) changes `lineages.update`'s rule. That needs `rule_version` 0.2 and a STANDARD §5.5 edit, and it changes only lineages first named after the change. Every site has a `lineages.jsonl` today, so no existing name moves. A test on a repo without the file shows the new rule.
- Pins: pdt-yrbss's USING.md pins v0.5.0. v0.5.0's lineage schema has `additionalProperties: false`, so `pdt check` at v0.5.0 would fail a `lineages.jsonl` with `deprecated_names`. v0.5.0's `load` reads the file without validating it and would ignore the field. An old q-name would then reach its member-name rule, which refuses `q28` (a member of two lineages) and lists the ids. A client that passes `version=` keeps its old data release and is unaffected; one reading the latest release sees the refusal. So pdt-yrbss writes `deprecated_names` only with its views and pin at v0.6.0, in one data release.

The content document's row key (`1991:Q16`) is stable and CDC's, but unreadable, and the content document stops at 2023.

**Migration (warn first, refuse later):**

| When | What | Breaks |
|---|---|---|
| v0.6.0 (the current branch) | `load` accepts `release:name`. `load` cautions on a name that means different items (19 names, all YRBS) and adds a report line for a split variable's name (30 names). `deprecated_names` in the schema, STANDARD §5.5 and `resolve`. New lineages get `name@release` when the name is any other lineage's member name (rule 0.2; existing names kept). Page titles use the lineage name. C2 by lineage. | nothing; YRBS clients see cautions |
| pdt-yrbss, after Allen decides | `dataset.yaml` declares positional naming, and the build names question lineages by label slug, with overrides in slice.yaml. Old q-names move to `deprecated_names`. An old URL becomes a page listing what that name means in each release. A data release and the USING pin (v0.6.0) say so. | nothing, unless a client adopts the new ids, whose columns have new names |
| v0.7.0 | A name that means different items in different releases is refused. This is the existing member-name rule once the old q-names are no longer lineage names. Names split by a missing link still only warn. | YRBS code still using old q-names (blue's 4); the warning will have named the replacement for one release |

What Allen decides:
1. (a) for YRBS, with label-slug ids, or keep the q-names and do (b) only.
2. Whether refusal ever extends to names split by a missing link (the 30 in pdt-brfss, -pisa, -hints, -nsduh and -ces), or they only get a report line until their links are made.
3. Whether the v0.6.0 parts (warning, `release:name`, page titles, C2, naming new lineages) go on the current branch.

## 5. Review

A cold review by an agent (Sonnet), 2026-12-08, read the code, the pdt-yrbss metadata and pages, and the clients. It reproduced the §1 cases, the resolution order and the count table for six sites.

| # | Finding | Decision |
|---|---|---|
| 1 | The migration keeps old q-names resolving, but §3 says they can't be aliases; no mechanism was named. | **Accepted.** `deprecated_names`, a lineage field checked last and always warned on, exempt from the invariant until its removal version (§4). Schema and STANDARD §5.5 change in v0.6.0. |
| 2 | The v0.6.0 warning would fire on red's working code every time; and the note didn't say how code tells the two kinds apart. | **Accepted.** The test is whether two of the name's lineages have members in the same release. Checked on the six sites with clashes: it separates the 49 names exactly (§2). Different items get a caution; a split variable gets a report line (§4). |
| 3 | C2 doesn't compare adjacent releases only; it needs a direct link from one record to the other release. | **Accepted.** §1 reworded. The fix is C2 by lineage membership, the same test as the warning. |
| 4 | (a) didn't say how `q` and `qn` lineages differ, what happens on a slug collision, or which lineages get ids. | **Accepted.** All question lineages; `qn` takes its question's id plus `_qn`; collisions get `@release`; sample and demographic names stay (§4). |
| 5 | Naming new lineages by member names changes STANDARD §5.5 and the rule's version. | **Accepted.** Rule 0.2, a §5.5 edit, new lineages only; every site has the file, so no existing name moves (§4). |
| 6 | Retired names, `published_name`, `release:name` against `name@release`, and pins weren't discussed. | **Accepted**, with one correction: pdt-yrbss does have a USING.md, pinned to v0.5.0. That raised a new point: v0.5.0's schema rejects an unknown lineage field, so the site writes `deprecated_names` only with its pin at v0.6.0 (§4). |
| 7 | Option (c)'s cost was one-sided. | **Accepted.** One sentence added: it is the only option that leaves the namespace code alone. |
| — | Clarity: a summary above §3's table; "nothing" in the Breaks column was misleading for adopters. | **Accepted.** Both changed. |

## 6. Decisions (Allen, 2026-12-08)

1. **(a) for YRBS:** question lineages get label-slug ids (`considered_suicide`, `considered_suicide_qn`).
2. **No compatibility path.** PDT has no outside users yet, so the design favors the best user experience over compatibility. That changes §4:
   - **No `deprecated_names` field, and no warn-then-refuse migration.** In v0.6.0, a plain name that means different items in different releases is refused. The message lists what the name means in each release and the `release:name` form, so a reader holding CDC's codebook gets the right item in one step.
   - **Names split by a missing link** (the 30 on five sites): the fix is the missing links. `codes_extended` and the site fixes restore most of them. Any that remain get a printed caution, not just a report line: "INCOME3 stops at 2023; 2024–2025 are INCOME3@2025". Silently returning a short series is the worst outcome.
   - **Our own analyses are updated directly:** blue's YRBS names, and red's names once BRFSS's links are fixed.
3. **On the v060 branch:** `release:name`, the refusal and the caution, page titles by lineage name, C2 by lineage membership, and new lineages avoiding other lineages' member names (rule 0.2). pdt-yrbss adopts slug ids with its pin at v0.6.0.
