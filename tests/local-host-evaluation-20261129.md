# CScience skill discovery on November 29, 2026

Across 45 fixed queries, the original pack returned the expected skill first
36 times. The Claude Science port returned it first 40 times. The expected
skill appeared in the four displayed results 43 and 44 times respectively.
The [case file](cscience-discovery-20261129.json) records each query, expected
skill and observed rank. A null rank means the skill was absent from all four
results.

| Pack installed in the isolated CScience profile | Expected skill first | Expected skill in first four |
|---|---:|---:|
| Claude Science proof checkpoint, `ef9dc3d` | 36/45 | 43/45 |
| Checkpoint with only the 40 revised descriptions | 41/45 | 44/45 |
| Full port with the revised descriptions, router indexes and source guidance | 40/45 | 44/45 |

The concrete-cost, investigation, symmetric complexity, symmetric assessment
and evidence-synthesis lookups moved from second to first in the full port.
The public-key transfer query gained its expected result in third place. The
symmetric solver-model query moved from first to second. The symmetric
research-hypothesis query missed its expected specialist in both packs. The
Lean bit-vector query returned its expected skill first in every condition.

## How the measurements were made

The comparison used the installed CScience fork `0.8.0-rc.1.local.1-linux-x64`,
built from Claude Science `0.1.60`. Each run used a fresh local profile, a
project and a frame. Each pack supplied 162 skills and the existing diagnostic
skill. The host reported 196 searchable entries and returned four per query.
Model-assisted reranking was disabled.

A scripted loopback model endpoint submitted the same `search_skills` calls
in each run. Ranks came from the tool results returned by CScience. The
queries and expected names were fixed before editing the descriptions. Three
descriptions were refined after inspecting a preliminary run. Repeating the
baseline and full-port runs reproduced every expected rank. The comparison
measures retrieval for these queries. Model-selected queries, subsequent skill
choices and research quality require separate evaluation.

The host’s `skill` tool returned the diagnostic marker from its body in each
condition. In the full port it also loaded all three router bodies with their
index links. The host’s local file viewer served each linked Markdown file
byte-for-byte from the installed profile. The formal methods index contained
62 specialists, the public-key index 58 and the symmetric index 28.

To repeat the search comparison, install the baseline in one isolated CScience
profile and the candidate in another, along with `tests/cscience-skill-probe`.
Use the recorded host settings and submit the `query` strings from the case
file through `search_skills`. Preserve each ordered tool result and compare
the position of its `expected` name, counting from one.

## Portable descriptions and opening guidance

Four shared specialists received revised descriptions and opening guidance.
The CScience baseline was the full working port in the first table. The Atlas
baseline was the general pack at `f628f93`. Each host used the same version
and lookup settings before and after the pack edits. All four revised
descriptions fit in 295 characters.

| Lookup on the same 20 portable queries | Expected skill first, before → after | Expected skill displayed, before → after |
|---|---:|---:|
| CScience, up to four results | 11 → 20 | 14 → 20 |
| Cryptography Atlas, up to five results | 9 → 18 | 12 → 19 |
| CScience with the skill bodies removed from the test catalog, up to four results | 13 → 18 | 15 → 19 |

The original symmetric research-hypothesis query moved from outside the
displayed results to second in CScience and from second to first in Atlas.
The Lean word-equivalence, QROM game-hop and vacuity queries all returned
their expected specialist first in both hosts. The
[rank records](portable-discovery-ranks-20261129.csv) contain those four
queries and the [20 portable cases](portable-discovery-cases.json). An empty
rank means the host omitted the expected skill from its displayed results.

Some early cases informed the wording. The last four portable queries were
written after the final edit. CScience returned the expected skill first on
all four. Atlas returned it first on three. The remaining question described
an index at least 12 and strictly less than 8. CScience found the vacuity
specialist first, while Atlas and the metadata-only fixture missed it.
Across the broader 99-query CScience comparison, the expected skill moved
from first on 73 queries to first on 92, and from displayed on 84 to
displayed on all 99. Two of those 99 queries target the diagnostic skill.

The CScience counts came from native search tool receipts with 196 searchable
entries. For Atlas, we imported each archive into an isolated local project
at harness revision `b7f89e5`. Its main role saw 162 pack skills and nine
built-ins. We submitted each query to its discovery hook with lexical scoring
and recorded the ordered notice before any model call. At this catalog size
the Atlas startup index lists names, while the discovery notice includes
descriptions.

Codex CLI `0.162.1` listed all 162 packaged skills as enabled and returned
their source descriptions verbatim. Claude Code `2.1.263` validated the
marketplace and plugin manifests. Its advisories concerned an optional
marketplace description, plugin version and author. These two checks cover
catalog loading and packaging. Measuring a model's decision to load and
follow a skill requires a separate trial.
