# Doc checks

Automated checks that compare the documentation with the StyleBI product
source. They report problems such as API pages that name a method the product
does not have, or examples that use a Data Worksheet that is not in
`examples.zip`.

The checks are **report-only**. They never block publishing. (Broken xrefs,
includes, and images are caught separately, by the Antora build in
`publish.yml`, which does fail.)

## Where to see results

The **Doc checks (report only)** workflow (`.github/workflows/doc-checks.yml`)
runs on every push to `main` that changes the docs, every Monday, and on demand
(Actions tab > Doc checks > Run workflow). Each run checks all four docs
branches in the table below. Open the run and read its **Summary** page; each branch's report is
also attached as an artifact.

Each docs branch is compared with its own product branch:

| Docs branch | Product branch (`inetsoft-technology/stylebi`) |
|---|---|
| `main` (2.1, unreleased) | `main` |
| `v2.0.x` | `v2.0.x` |
| `v1.1.x` | `v1.1.x` |
| `epic-74519` | `epic-74519` |

Docs branches share their names with the product branches they describe.
When the product cuts a new release branch, cut the docs branch of the same
name from docs `main`, then add it to this table and to the matrix in
`doc-checks.yml`. `v1.0.x` is archived and no longer checked.

## Checks

| Check | What it verifies |
|---|---|
| `chartapi` | Every Chart API page title (`Class.method(...)`) names a class in the product's `inetsoft.graph` source, and a method or constant on that class or one of its parent classes. |
| `calc` | Every `CALC.<function>` reference page and every `CALC.x(...)` call in the docs names a function in the product's CALC library (`inetsoft.util.script` CalcDateTime, CalcFinancial, CalcLogic, CalcMath, CalcStat, CalcTextData). Also lists, for information, CALC functions that have no reference page. |
| `dashboard` | Every Dashboard Scripting reference page title, and every component property used in an example (`Chart1.tooltipVisible`), is a name the product exposes to scripts (`inetsoft.report.script`, `inetsoft.util.script`, `inetsoft.uql.viewsheet`). Names are compared case-sensitively, because a miscased property silently does nothing. Name-level only: it does not verify that the name applies to that particular component. |
| `examples` | Example Data Worksheets and Dashboards that the docs place in Examples or Sample Queries, `runQuery('ws:global:...')` paths, and `.query = '...'` data block names all exist in the product's `community-examples/examples.zip`. |
| `helplinks` | The product's Help buttons reach the right documentation: every route in `playbook/antora-router.yml` points at a page and anchor that exist, and every help ID the product uses (`@ContextHelp`, `cshid`/`helpLink`/`helpLinkKey` in `web/projects`) has a route. The publish build applies the triggering branch's router to every version, so keep the router the same on all docs branches. |
| `ai` | How well the docs convert for the AI assistant, which inlines partials into every page and splits pages into chunks by heading. Estimates the chunks and reports: pages with no H2 heading that become one chunk of over about 1,200 tokens, H2 sections over about 1,200 tokens, `[start=N]` values that do not follow the steps before them, large partials inlined into many pages, missing or over-long `ifdef::ai[]` summaries, `ifndef::ai[]` closed with `endif::ai[]` (the converter then drops the rest of the file), includes with `lines=` or `tag=` that the converter cannot resolve, and `=====` blocks that should be `====` (the converter only recognises `====`; a `=====` block is fine when it is nested inside a `====` block). Needs no product source. The thresholds follow the assistant developers' description of their loader and may need updating. |
| `anchors` | Every `==` to `======` heading has an explicit id (`[#id]` above the heading, or an `[[id]]` anchor). The AI assistant's chunks and the product's Help buttons link to sections by id, so the id must stay stable. When adding an id to an existing heading, use the id Asciidoctor already generates for it (for example `[#_where_to_group_and_aggregate]` for `== Where to Group and Aggregate`, with `_2`, `_3` for a repeated title on the same page); a different id breaks existing links. Headings inside delimited blocks are skipped. Needs no product source. |

## Handling a finding

1. Fix the docs (or report a product problem), **or**
2. If the finding is correct as written (for example, a syntax template or a
   hypothetical name), add a line to `exceptions.txt`:

   ```
   check | docs-branch-or-* | key   # reason
   ```

   The key is printed with each finding in the report. It may use `*` and `?`
   wildcards (for example `missing-page:*`).

## Running locally

The checks need only Python 3 (standard library). Point them at a docs
checkout and a product checkout (a sparse checkout of
`core/src/main/java/inetsoft/graph`, `core/src/main/java/inetsoft/report/script`,
`core/src/main/java/inetsoft/uql/viewsheet`, `core/src/main/java/inetsoft/util/script`,
`community-examples`, and `web/projects` is enough):

```
python tools/doc-checks/run.py --docs . --product ../stylebi --docs-branch main
```

## Adding a check

Add a `check_<name>.py` module with a `run(docs_root, product_root)` function
that returns a `CheckResult` (see `common.py`), add it to `CHECKS` in `run.py`,
extend the product sparse checkout in `doc-checks.yml` if it needs more source,
and describe it in the table above.
