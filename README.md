# What journals actually require

Check whether you can use generative AI for a particular task, what you need to disclose
and where to put the statement. Every assessment links to the organisation’s own wording.

**[Open the comparison](https://michalie.github.io/journal-ai-policies/)** · [See what changed](https://michalie.github.io/journal-ai-policies/#changes) · [Download JSON](https://michalie.github.io/journal-ai-policies/data.json) · [Report a correction](https://github.com/MichaLie/journal-ai-policies/issues/new?template=correction.md)

## Start with a question

- [Do I need to disclose language editing at PLOS Medicine?](https://michalie.github.io/journal-ai-policies/?org=plos-medicine&axis=language_refinement) Read the journal’s instructions alongside the general FAQ.
- [May I use AI when reviewing a paper?](https://michalie.github.io/journal-ai-policies/?axis=reviewer_use&group=combined) Compare publishers and journals, including restrictions on confidential material.
- [What do funders say about drafting an application?](https://michalie.github.io/journal-ai-policies/?axis=writing_drafting&group=funders) Check the rules that apply to applicants separately from those for reviewers.

Choose an activity to compare organisations or enter a name to open one record. Read the
conditions before acting on a short label. Links preserve your selection. The
[directory](https://michalie.github.io/journal-ai-policies/#records), full grid, change notes
and quotations also work without JavaScript.

## 31 December 2026 edition

**50 organisations · 16 activities · 405 assessments · 133 source records**

The collection focuses on natural and life sciences. It includes 23 publishers, seven journals
or journal families, nine funders, two preprint services and nine standards or national bodies.
The [review notes](reviews/2026-12-31.md) distinguish policy revisions, additions to coverage,
conflicting instructions and announcements about future practice.

We checked 127 source records on 31 December. Five Springer Nature pages and one earlier
EMBO Press page retain their previous check dates. The current EMBO assessments cite the
organisation’s own accessible policy. All 2,232 quotation occurrences match stored extracts.
The [source inventory](reviews/2026-12-31-source-inventory.csv) gives access dates, match
counts and the separate maintainer sign-off status for each stored version.

**Reading a comparison**

- A dash means the activity has yet to be assessed. “Not addressed” records a question the
  checked sources leave open. Neither implies permission or an exemption.
- Permission and disclosure are separate. A statement cannot make a prohibited use acceptable.
  Follow any instructions specific to your journal, article type, role or funding call.
- Counts use only organisations assessed for the activity. The agreement panel covers publishers
  and journals. Their policies can overlap, so the counts cannot estimate prevalence across
  all journals. Published instructions also cannot establish how a policy is enforced.

## Reproduce the site

Use Python 3.11 or newer. From a clean checkout, the build and tests run offline.

```bash
python3 -m pip install pyyaml jsonschema pypdf==6.10.2
python3 tools/validate.py
python3 -m unittest discover -s tests -v
python3 tools/build.py
```

Open `docs/index.html` or serve `docs/` locally with `python3 -m http.server --directory docs`.
GitHub Pages serves the committed `docs/` on `main`. Rebuild and commit both `index.html` and
`data.json` after changing records or reader code.

## Check for policy changes

```bash
python3 tools/verify_quotes.py  # report quotation matches in stored source text
python3 tools/fetch.py          # contact HTTP sources and list pages needing a live read
python3 tools/diff.py           # rebuild snapshots/review-queue.json
```

The scheduled monitor checks for drift. `fetch.py` exits 1 on retrieval failures and 2 for
outstanding live checks. Empty extracts, recognised challenge pages and suspect changes
leave the last good copy intact. Inspect `attempt.json` for the latest attempt. After reading
a suspect change, `python3 tools/fetch.py <entity> --accept-suspect` accepts the new extract.

For browser and manual records, update `last_verified` only after reading the current source.
For a fixed archive, check its `live_url` and record `last_live_verified`. Keep the date of the
historical capture intact. These sources need a live check on the day the monitor runs.

`diff.py` exits 2 while items need attention, including unsigned versions, changed hashes,
failed attempts and overdue checks. The scheduled job reports open items in a GitHub issue
and stays red while work remains. Validation checks whether a quote appears in the stored text.
Freshness, policy interpretation and maintainer sign-off require separate review.

## Edit a record

1. Read the [coding conventions](schema/coding-conventions.md) and [contribution guide](CONTRIBUTING.md).
   Edit `data/entities/<organisation>.yml`. Link the exact source, audience and date.
2. Keep the relevant text, provenance and hashes in `snapshots/<organisation>/<source>/`.
   Use `raw_bytes` for text extracted directly from a retrieved document and `browser_dom` for
   labelled browser extracts. Record the scope of selected excerpts. Raw downloads stay local.
3. Quote the operative text verbatim. Spell out conditions and exceptions. Record substantive
   conflicts in `coherence` with both passages and dating issues in `metadata_inconsistency`.
4. Update `schema/changes.yml` for a reader-facing change. Keep editorial advice and citations
   in `schema/reader-guidance.yml`. The [activity definitions](schema/stm-activities.yml)
   separate nine STM activities from seven extensions. The [schema](schema/entity.schema.json)
   defines the fields and controlled terms.
5. Run validation, tests and the build. `tools/consensus.py` derives the comparison from the
   records. `tools/build.py` and `tools/reader.py` render the site with `tools/reader.js` and
   `tools/reader.css`. Only a maintainer who has read the source updates `adjudicated_sha256`.

## Citation and licence

MichaLie (2026). *What journals actually require* [dataset], 31 December 2026 edition.
[Version history](https://github.com/MichaLie/journal-ai-policies/commits/main/). When reusing
the data, cite the date and preferably the commit you consulted.

The structured records are CC0 and the code is MIT. Quoted passages and source extracts remain
the property of their respective rights holders. They are retained for attribution, comparison
and verification.

Maintained by [MichaLie](https://github.com/MichaLie). Related projects include
[Publishing Under AI](https://michalie.github.io/publishing-under-ai/) on scientific writing
and peer review and [Agent Risk Atlas](https://michalie.github.io/agent-risk-atlas/) on risks
and safeguards when using research agents.
