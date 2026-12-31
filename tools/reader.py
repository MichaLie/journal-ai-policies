"""Static controls and the dated change log. The directory supplies the live comparison."""
from html import escape
import json
from pathlib import Path
import yaml
from common import SCHEMA, SNAPSHOTS

HERE = Path(__file__).parent
CSS = (HERE / "reader.css").read_text(encoding="utf-8")
JS = (HERE / "reader.js").read_text(encoding="utf-8")


def verification(entity, source):
    """Retrieval, quote matching and maintainer adjudication are different events."""
    path = SNAPSHOTS / entity / source["id"]
    def load(name):
        p = path / name
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    attempt = load("attempt.json")
    meta = load("meta.json")
    signed = source.get("adjudicated_sha256")
    status = ("Stored text awaits first recorded sign-off" if not signed else
              "Stored text matches the signed version" if signed == meta.get("text_sha256") else
              "Stored text differs from the signed version" if meta.get("text_sha256") else
              "Stored version unknown")
    return dict(status=status, unavailable=attempt.get("status") == "failed",
                page_text_only=attempt.get("status") == "web_text",
                attempted=attempt.get("attempted"))


def load_changes(entities):
    log = yaml.safe_load((SCHEMA / "changes.yml").read_text(encoding="utf-8"))
    by_id = {(e["id"], s["id"]): s for e in entities for s in e["sources"]}
    for item in log["items"]:
        if "source" in item:
            s = by_id[item["entity"], item["source"]]
            item["url"] = s.get("live_url") or s["url"]
        if "other_source" in item:
            other = by_id[item["entity"], item["other_source"]]
            item["other_url"] = other.get("live_url") or other["url"]
        if not item["url"].startswith("https://"):
            raise ValueError("Missing or invalid source for " + item["name"])
    return log


def history(log, entities, checks):
    rows = []
    for item in log["items"]:
        link = (f' · <a href="#{escape(item["entity"])}">Record</a>'
                if "entity" in item else "")
        if "other_url" in item:
            other_label = escape(item.get("other_label", "Compare the FAQ"))
            link = f' · <a href="{escape(item["other_url"])}">{other_label}</a>' + link
        future = ' data-upcoming="true"' if not item.get("entity") else ""
        rows.append(f'<article class="change"{future}><div><h3>{escape(item["name"])}</h3>'
                    f'<span>{escape(item["label"])}</span></div><div><p>{escape(item["text"])}</p>'
                    f'<a href="{escape(item["url"])}">Source</a>{link}</div></article>')
    failed = [f'<a href="#{escape(e["id"])}">{escape(e["name"])}</a>'
              for e in entities if any(checks[e["id"], s["id"]]["unavailable"] for s in e["sources"])]
    n = sum(c["unavailable"] for c in checks.values())
    partial = [f'<a href="#{escape(e["id"])}">{escape(e["name"])}</a>'
               for e in entities if any(checks[e["id"], s["id"]]["page_text_only"] for s in e["sources"])]
    note = (f'<p class="unresolved"><strong>{n} sources could not be rechecked.</strong> '
            f'Earlier evidence remains for the affected pages at {" and ".join(failed)}. '
            'Check the source date before relying on a rule.</p>' if n else '')
    if partial:
        note += ('<p class="muted small">We matched the quotations on the official pages for '
                 + ' and '.join(partial) + '. A direct browser check is still pending.</p>')
    return ('<section id="changes" aria-labelledby="latest"><div class="sec-head">'
            '<h2 id="latest">Changes</h2>'
            f'<p class="muted small">Compared {escape(log["baseline"])} with {escape(log["reviewed"])}. '
            'New coverage can describe an older policy.</p></div>' + note +
            '<div class="changes-list">' + ''.join(rows) + '</div>'
            '<p class="small"><a href="https://github.com/MichaLie/journal-ai-policies/tree/main/reviews">'
            'Earlier reviews</a> · <a href="data.json" download>Download the records and changes</a></p></section>')


def controls(plain, entities):
    options = ''.join(f'<option value="{escape(k)}">{escape(v)}</option>' for k, v in plain.items())
    orgs = ''.join(f'<option value="{escape(e["name"])}" data-id="{escape(e["id"])}" '
                   f'data-type="{escape(e["type"])}" data-parent="{escape(e.get("parent") or "")}" '
                   f'data-related="{escape(" ".join(e.get("related", [])))}"></option>' for e in entities)
    journals = sum(e["type"] == "journal" for e in entities)
    publishers = sum(e["type"] in ("publisher", "imprint") for e in entities)
    return f"""<section id="check" aria-labelledby="check-title">
    <form class="lookup" data-lookup hidden role="search" aria-label="Check and compare policies">
      <h2 id="check-title">What did you use AI for?</h2>
      <div class="criteria">
        <label>Activity<select id="activity"><option value="">All activities</option>{options}</select></label>
        <label for="q-top">Journal, publisher or organisation
          <input type="search" id="q-top" list="org-list" autocomplete="off" placeholder="Search by name" aria-describedby="scope">
        </label>
        <datalist id="org-list">{orgs}</datalist>
        <label>Include<select id="population">
          <option value="">All organisations</option>
          <option value="publishers">Publishers</option>
          <option value="journals">Journals</option>
          <option value="combined">Publishers &amp; journals</option>
          <option value="funders">Funders</option>
          <option value="preprints">Preprint servers</option>
          <option value="standards">Ethics &amp; standards</option>
        </select></label>
      </div>
      <div class="scope-line"><p id="scope">We list {journals} journals or journal families and {publishers} publishers. Check your journal’s own instructions as well.</p>
      <button type="reset" id="reset" hidden>Clear</button></div>
      <div id="examples">Try
        <button type="button" data-task="language_refinement">Language editing</button>
        <button type="button" data-task="reviewer_use">Peer review</button>
        <button type="button" data-task="illustrative_images">Illustrations</button>
      </div>
      <p class="vh" role="status" id="match-count"></p>
      <div id="results"></div>
    </form>
    <noscript>Choose an entry in <a href="#records">the directory</a> or use the <a href="#grid">full grid</a>.</noscript>
    </section>"""
