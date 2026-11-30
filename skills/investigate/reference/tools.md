# Research retrieval by capability

> Part of `investigate`. Use the tool names exposed by the current Claude
> Science or CScience session. The reference deployment may prefix a name with
> its server, for example `library-mcp_find_papers`.

## Discover the available route

For a paper, search the connected library first, including when the request
gives its ePrint number. Find the theorem or phrase,
then open the physical pages carrying the statement, its hypotheses and the
argument. Quote the inspected passage with its page and revision. A library
summary or an abstract can help identify the work. If the library lacks it,
try ePrint, a scholarly index, or the publisher's copy.

For a standard, resolve the exact edition and read the normative pages.
For competition comments, errata and repositories, search the open web and
open the exact source. Record unavailable coverage in the source-grounding
record. The [Claude Science environment guide](environment.md) describes how
text, page links and file content reach the kernel through the remote connector.

For a survey, search an earlier period and recent first postings separately.
The [library search guide](library-search.md) shows how to choose filters,
retrieve larger pages, and reorder or page a saved set.

## Reference capability map

| Capability | Reference deployment | Acceptable equivalent |
|---|---|---|
| Find a paper or identify library holdings | `library-mcp` offers `find_papers(query)` | ePrint or a scholarly index |
| Find passages across held papers | `search_library(query)` groups matching passages by paper | Full-text archive or search within supplied papers |
| Read or locate a result | `library-mcp` offers `search_in_paper(identifier, phrase)`, `paper_statements(identifier)` and `read_paper(identifier, start_page=1, page_count=1)`. Pages start at 1. | Read the corresponding PDF or HTML section |
| Follow citations | `library-mcp` offers `paper_references(identifier)` and `related_papers(identifier, relation="cited_by")` | Bibliography or citation index |
| Find a preprint, its metadata or PDF | `e-print-mcp` offers `search_eprint`, `recent_eprint`, `get_eprint` and `eprint_file` | Domain search, DOI or source PDF |
| Search and read a preprint | `search_eprint_fulltext(paper_id, query)` finds passages. `eprint_fulltext(paper_id, start_page=1, page_count=1)` reads whole pages. | Publisher's copy or a local document reader |
| Find and read standards and round reports | `nist-csrc-mcp` offers `nist_search(query, kind="passages")`, `nist_get_publication(query="FIPS 203")` and `nist_read(edition_id, page_index=0)`. Use `printed_page` for a printed label. | Official publication, revision history and page reader |
| Search beyond the library | `paper-search-mcp` offers `search_papers`, `paper_details` and `paper_citations` | Scholarly search or bibliographies |
| Search and open web pages | `firecrawl_search`, `firecrawl_scrape`, `web_fetch` or `fetch_page` when connected | Host web search, repository search or approved local fetch |

**An abstract is not a paper.** Search results identify candidates; they rarely
establish exact preconditions, models, constants, or scope. Open the body and
record a theorem, algorithm, table, page, section, code revision, or normative
locator before using a source as load-bearing evidence.

## Recover from connector failure without looping

- **Tool name not found:** refresh the live tool inventory once and select the
  equivalent capability.
- **Repeated transport, authorization, or server failure:** stop that route
  after the repeated identical failure, preserve the diagnostic, and try one
  materially distinct connector or fetch route.
- If the reader has queued a document, use its returned identifier to retry
  later. Pending acquisition leaves the dependent theorem or parameter unchecked.
- **All routes fail:** mark the source class and affected claims `BLOCKED`, flag
  them to the user, and continue only with work independent of that evidence.

Do not turn a transient failure into a permanent global ignore rule. Keep it as
a retriable, dated entry in the investigation record. Do not issue a large batch
of calls after the same failure has already established that the route is down.

## Read PDFs as documents, not just text

Prefer trustworthy HTML or connector-provided full text when available. If the
source is PDF-only, use the host's PDF reader or available local PDF library or
CLI. Preserve page numbers and extraction provenance.

Text extraction is not authoritative for equations, tables, diagrams, or
pseudocode. Render the relevant pages and inspect the page images with an
available vision-capable model or document tool, then cross-check them against
the extracted text. If neither reliable extraction nor page inspection is
available, mark those portions `BLOCKED` rather than reconstructing them from
memory.

## Fetch responsibly

Prefer a connected fetch tool because it can apply its own network policy,
redirect handling, caching, and request headers. When using a direct HTTP client,
send a descriptive non-empty `User-Agent`, follow redirects deliberately, and
retain the final URL and response status. A publisher-specific rejection is a
reason to try an official mirror or another available route, not evidence that
the document does not exist.

## Cover the open-web gap

Much competition cryptanalysis appears only in forum posts, official comments,
workshop slides, issue trackers, or submission pages. A preprint-corpus miss is
therefore not a prior-art result. For a named competition candidate, cover:

1. official standards or round-status records;
2. forum, comment, announcement, and implementation channels;
3. the scholarly and preprint literature.

A negative is a claim about the search and must name its queries, aliases,
channels, dates, exclusions, and blocked routes.

## Keep compute and retrieval separate

Literature connectors need not provide estimators or compute hosts.

Use [`computation.md`](computation.md) to select among local programs, managed
environments, and configured remote compute. The names below describe the
requirements of particular costing paths.

- For costing, use `analyze-scheme`'s `scripts/sweep.py` only when SageMath and
  `cryptographic_estimators` are available. Otherwise mark the row `NOT CHECKED`
  and name the missing model.
- For large algebra, use the host's configured compute provider when available;
  otherwise preserve the computation as blocked work.

Prefer the narrowest tool that answers the question. Broad crawlers, monitoring
jobs, and autonomous web agents are not ordinary first-line retrieval tools.
