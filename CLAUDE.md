# Life-science AI-use policy observatory — working notes

Read this before touching `data/entities/`. The rules below are not style preferences;
each one exists because a comparable registry failed without it.

## What this repo is

A **time series**, not a table. The git history of `data/entities/` is the dataset.
It cannot be reconstructed after the fact — which is why records go in even when
incomplete, marked as incomplete, rather than waiting until they are perfect.

## The hard rules

1. **Verbatim or nothing.** Never paraphrase policy text into a record. A quote gets
   the exact words, the source id, and nothing else. Accuracy of quotation is this
   project's only asset.

2. **`quote_provenance` is mandatory and meaningful.**
   `raw_bytes` — you extracted it from the fetched document yourself.
   `browser_dom` — directly captured rendered text; save and label the extract and its scope.
   Never describe a browser excerpt as raw HTTP bytes or a full-page capture.
   `summariser_relayed` — it passed through a summarising fetch layer, so it carries
   paraphrase risk and must be re-checked before anyone cites it.
   `unverified` — you have the claim but not the document. Ships marked, never silently.

3. **Never construct a URL by pattern.** If you did not load it, `url: null` and
   `status: unconfirmed`. `tools/validate.py` enforces this. During scoping, a
   plausible-looking URL and a fabricated $23m licensing deal both traced back to a
   content farm impersonating a defunct standards body.

4. **Silence is a value.** `not_addressed` means *we checked and they say nothing*.
   Omitting the axis entirely means *we have not checked*. These are different claims
   and the site renders them differently. Never use one to mean the other.

5. **The diff engine never edits a record.** A changed hash opens a review item.
   A human re-reads the source and updates the quote, then updates `adjudicated_sha256`.
   If that ever becomes automated, the dataset stops being worth more than a scrape.

6. **Never claim `raw_bytes` without bytes.** `validate.py` re-checks every quote against
   the stored copy of its source and fails the build if one is missing or attributed to a
   page that does not contain it. An audit found one quote that was a paraphrase in
   quotation marks and eight attributed to the wrong page. The check is not optional and
   must not be weakened to make a record pass — fix the record.

7. **A stale title tag is not a self-contradiction.** Substantive contradictions go in
   `coherence` and need both sides quoted AND linked. Dating and tagging oddities go in
   `metadata_inconsistency` and are never counted as contradictions. Publicly labelling a
   Crossref deposit timestamp a publisher's self-contradiction is indefensible.

8. **Never hand-write the summary panel.** It is computed by `tools/consensus.py` from the
   records. If a headline claim is wrong, the records are wrong — fix those. Banding is on
   *stance* (allows/forbids/silent), so differing on conditions is not counted as disagreement,
   and any axis with fewer than 4 assessed entities is declared too thin to call rather than
   reported as a rule.

9. **Keep our voice out of `schema/stm-activities.yml`.** That file holds verbatim STM text.
   All reader-facing wording belongs in `schema/reader-guidance.yml`, and the site labels which
   is which. Mixing computed findings with editorial judgement unlabelled is how a resource
   quietly starts asserting more than it knows.

10. **Coverage numbers on a case card are provenance, not a claim.** "2 of 10 entities recorded
   here so far" is a fact about the build. Do not phrase it as "too few to generalise" there —
   that language belongs in the consensus panel, which is making a statistical claim. On an
   advice card it just teaches a frightened reader to distrust guidance that is sound.

## Adding an entity

- Code cells by `schema/coding-conventions.md`.
- `id` is kebab-case and stable forever — it is the join key across the time series.
- `platform` ≠ `policy_owner`. EMBO Press sits on Springer Nature Link and sets its own
  policy; conflating them invents an inheritance that does not exist.
- `delegates_to_journal: true` **only** where journals genuinely deviate. Verify this from the named source; Taylor & Francis also explicitly allows journal-specific limits. Do not set it speculatively —
  it multiplies the maintenance surface by the number of journals.
- Exactly one `authoritative: true` source per audience. That flag powers "cite this,
  not that", which is the feature authors actually need.
- Record `coherence` entries whenever an entity's own sources disagree. Keep differences in product or activity scope out of the contradiction count.

## Fetching

`tools/fetch.py` writes each source to `snapshots/<entity>/<source>/` and nowhere else.
Do not add a shared temp directory. During scoping, one agent's generically-named temp
file was silently overwritten by another agent fetching into a shared directory, yielding
correctly-labelled output containing unrelated content. The failure is invisible because
the output still looks plausible.

Sources marked `browser`, `archive` or `manual` appear in a printed work queue. Never
"fix" this by dropping them — a monitor that silently skips a third of its sources
reports false confidence.

The queue also persists in `snapshots/review-queue.json`; HTTP failures persist in each
source's `attempt.json`. Do not overwrite good evidence with a challenge page. A fixed
archive is historical evidence, not a live freshness check: use its confirmed `live_url`
and record `last_live_verified` after actually reading it. Browser/manual sources use
`last_verified`. The monitor requires a current-day live read for these sources.

## Scope and maintenance

- The collection has gaps in journal, funder, preprint and activity coverage. See the latest
  dated review and source inventory in `reviews/` before describing the scope.
- Record journal exceptions independently. Use `related` where readers need to see another
  organisation’s instructions. A related record contributes no policy text to the first.
- Keep dated notices in `schema/changes.yml`. State when a policy was revised only if the
  source establishes it. Keep future announcements separate from current assessments.
- Refresh the site and JSON with `python3 tools/build.py` and follow the README checks.

## Fetching notes

Check content even on an HTTP 200 response. A challenge page can have a valid body and hash.
For PDFs the monitor hashes document bytes because text extraction varies across versions.
Use the pypdf version pinned in the verification workflow. Read each source’s dates directly
from its record and attempts.

Browser extracts can cover selected sections. Manual HTML and PDF extracts should identify
the original document, retrieval method and scope in the snapshot metadata. Preserve exact
wording in `text.txt`. A historical capture may coexist with a newer version of the same
source. Keep the two dates and links distinct.
