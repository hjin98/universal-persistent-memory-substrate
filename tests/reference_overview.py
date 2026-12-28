"""Reference projection (evidence 1.90 section 2.2): the hub projection of D4 0.86 section 11, applied
to a complete replay of the canonical commits.

It is written from the text of D4 (sections 5.2, 5.3, 7.1, 11, 12.1 to 12.6), with Amendments 1 to 6,
9 and 10, and imports nothing of the product. It is direct and unoptimized: it plays every commit in order from
the first one and only then looks at what is left. It takes the canonical rows as plain dictionaries,
with protected fields already opened by the caller.

It covers one scope and one reader who holds `read` on it. Rights and their narrowing are the subject
of OV2, not of this module; restriction tags are applied.

Where the text leaves something open, the projection does not choose. It names the point in `OPEN` and
puts what depends on it into `Facts.undecided`; a comparison may neither demand nor forbid it.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from datetime import datetime, timedelta

# D4 11.1 with point 3 of Amendment 6 (D-216): the commit time is not earlier than 168 hours before
# the time of the cut. The observed time plays no part.
def recent(committed_at: datetime, cut: datetime) -> bool:
    return committed_at >= cut - timedelta(hours=168)


OVERLAY_WITHOUT_CHECKPOINT = timedelta(days=7)                                   # D4 11.1
COVERAGE_LINE = ("Conflict detection covers identical coordination keys only; "
                 "the rest of memory is unscreened in Slice 1.")                 # D4 11.1, verbatim

# Decision labels that D4 12.1 quotes. "interpretation" has no wording there, so it is a name of ours.
WITHDRAWN = "cites a withdrawn record"
NO_ROUTES = "evidential routes: none recorded in Slice 1"
INTERPRETATION = "interpretation"

OPEN = {
    "checkpoint_event": "a checkpoint is an event (5.3) and has its own item in 11.1; whether it is listed among "
                        "the recent events as well is not said. The same holds for the event of a rendering",
    "mixed_class": "11.1 lets A and M text be quoted and shows R and X events as locators only; an agent's event "
                   "carries M plus the classes it was exposed to (8.1), and no sentence decides M with R",
    "event_author": "11.1 asks for the author of an event; 5.2 has no author field for events, and for a captured "
                    "user turn the witness, the session and the frame's speaker differ",
    "operational_commit": "'every commit' (11.1): commits that hold only release, processing, session or "
                          "configuration records",
    "change_unit": "'a count of earlier changes' (11.1): commits or records",
    "cue_after_close": "whether a possible_duplicate_key cue stays when the other key's last record closes (12.1)",
    "curating_session": "closing by an agent session that holds curate: core 6.9 permits it, D4 12.1 names only "
                        "the author and direct entry",
    "overdue_kind": "11.1 gives every coordination line an overdue flag, 12.1 describes it for commitments only",
    "unreadable_reference": "how a checkpoint shows a cited record that its reader may not read (12.2)",
    "other_controls": "11.1 lists corrections, suppressions, redactions, deletions, permission and grant changes; "
                      "it does not say whether other control records are shown",
}

# Permission changes are controls (5.2). Grant changes are the rows of the session grant.
LISTED_CONTROLS = {"correction", "suppression", "redaction", "deletion_request", "permission_revision"}
IDENTITY = "[a-z2-7]{26}"                                                        # D4 5.1: 26 characters of base32
DELETED_LINK = "input deleted"                                                   # D4 12.6, verbatim


@dataclass(frozen=True)
class Reader:
    session: str | None
    principal: str
    satisfies: frozenset = frozenset()          # restriction tags this reader satisfies


@dataclass
class Facts:
    coordination: dict = field(default_factory=dict)   # open records by revision
    checkpoints: dict = field(default_factory=dict)    # latest checkpoint of each open task, by task
    controls: dict = field(default_factory=dict)       # listed controls: identity -> kind
    grants: dict = field(default_factory=dict)         # grant changes of this reader: commit time -> how many
    events: dict = field(default_factory=dict)         # recent events by revision
    changes: dict | None = None                        # commit position -> (time, usable records, grant changes)
    earlier: tuple | None = None                       # least and greatest admissible count; None: not counted
    start: tuple | None = None                         # the overlay's checkpoint: revision, task, commit time
    coverage: str = COVERAGE_LINE
    classes: dict = field(default_factory=dict)        # source classes of every record that still exists
    tags: dict = field(default_factory=dict)
    usable: set = field(default_factory=set)           # records that may be a line's source
    needs: dict = field(default_factory=dict)          # line's record -> sources it is computed from
    withheld_text: dict = field(default_factory=dict)  # event -> text that no line may show
    undecided: dict = field(default_factory=dict)      # identity -> name in OPEN


# --- replay -----------------------------------------------------------------------------------------

@dataclass
class State:
    records: dict = field(default_factory=dict)
    events: dict = field(default_factory=dict)
    coordination: dict = field(default_factory=dict)
    keys: dict = field(default_factory=dict)
    renderings: dict = field(default_factory=dict)
    controls: dict = field(default_factory=dict)
    commits: dict = field(default_factory=dict)        # position -> [time, records that say something]
    operational: dict = field(default_factory=dict)    # position -> records of an undecided kind
    replaced: set = field(default_factory=set)         # corrected, retracted or redacted revisions
    retracted: set = field(default_factory=set)        # by their own author
    grants: list = field(default_factory=list)
    suppressed: set = field(default_factory=set)       # items (core 6.6), so a new revision lifts nothing
    deleted: set = field(default_factory=set)


def _identity(row, author="author"):
    """Who wrote it: a session writes as itself, direct entry as the person (D4 2, 12.1)."""
    return ("session", row["session_id"]) if row.get("session_id") else ("person", row[author])


def _may_supersede(row, target):
    # D4 12.1 item 4: the superseded record's author, or a holder of `curate`. Direct entry is the
    # owner, who holds it (5.2, permission_revision's default).
    return row["session_id"] is None or _identity(row) == _identity(target)


def replay(tables: dict) -> State:
    """Play every row in commit order. Inside one commit a record comes before what acts on it."""
    order = ("record", "event", "rendering", "key_registry_entry", "coordination", "coordination_action",
             "control", "tombstone", "session_grant", "session", "scope_config")
    timeline = sorted(((row["commit_position"], step, number, table, row)
                       for step, table in enumerate(order) for number, row in enumerate(tables[table])),
                      key=lambda item: item[:3])
    state = State()
    for position, _, _, table, row in timeline:
        said = state.commits.setdefault(position, [row["committed_at"], []])[1]
        quiet = state.operational.setdefault(position, [])
        if table == "record":
            state.records[row["revision_id"]] = row
            (quiet if row["kind"] in {"processing", "release", "key_registry_entry"} else said).append(row["revision_id"])
        elif table == "event":
            state.events[row["revision_id"]] = row
        elif table == "rendering":
            state.renderings[row["revision_id"]] = row
        elif table == "key_registry_entry":
            state.keys[row["key_id"]] = row
        elif table == "coordination":
            entry = {**row, "state": "open", "attempts": []}
            state.coordination[row["revision_id"]] = entry
            target = state.coordination.get(row["supersedes"])
            if target is not None:
                if _may_supersede(row, target):
                    if target["state"] == "open":
                        target["state"] = "superseded"
                else:                                            # recorded as a conflict, on both
                    target["attempts"].append((row["revision_id"], _identity(row)))
                    entry["attempts"].append((target["revision_id"], _identity(target)))
        elif table == "coordination_action":
            if row["revision_id"] in state.coordination:         # the superseding record, played above
                continue
            target = state.coordination[row["target_ref"]]
            if row["session_id"] is None or row["session_id"] == target["session_id"]:
                if target["state"] == "open":
                    target["state"] = row["requested_status"]
            else:
                target["attempts"].append((row["revision_id"], ("session", row["session_id"])))
        elif table == "control":
            state.controls[row["revision_id"]] = row
            targets, kind = set(row["target_refs"]), row["control_kind"]
            if kind == "correction" and row["reason_class"] in {"replacement", "retraction"}:
                state.replaced |= targets
                if row["reason_class"] == "retraction":
                    written = {**state.events, **state.coordination}
                    state.retracted |= {ref for ref in targets if ref in written
                                        and written[ref]["session_id"] == row["actor_session"]}
            elif kind == "redaction":
                state.replaced |= targets
            elif kind == "suppression":
                items = {state.records[ref]["logical_id"] for ref in targets if ref in state.records}
                state.suppressed = state.suppressed - items if row["state"] == "lifted" else state.suppressed | items
        elif table == "tombstone":
            state.deleted.add(row["logical_or_revision_id"])
        elif table == "session_grant":
            state.grants.append(row)
        else:
            quiet.append((table, position))
    return state


# --- projection -------------------------------------------------------------------------------------

def _similar(a: str, b: str) -> bool:
    """D4 12.1 item 1, the three criteria that need no model."""
    def plain(text):
        return " ".join(unicodedata.normalize("NFKC", text).casefold().split())

    a, b = plain(a), plain(b)
    if a == b or set(re.findall(r"\w+", a)) & set(re.findall(r"\w+", b)):
        return True
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        previous, row[0] = row[0], i
        for j, y in enumerate(b, 1):
            previous, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, previous + (x != y))
    return row[-1] <= 2


def project(tables: dict, reader: Reader, cut: datetime) -> Facts:
    state, facts = replay(tables), Facts()

    def usable(revision):
        record = state.records.get(revision)
        return (record is not None and revision not in state.replaced | state.deleted
                and record["logical_id"] not in state.deleted | state.suppressed and record["archive_state"] == "active"
                and set(record["restriction_tags"]) <= reader.satisfies)

    for revision, record in state.records.items():
        if revision not in state.deleted:
            facts.classes[revision] = set(record["source_classes"])
            facts.tags[revision] = set(record["restriction_tags"])
        if usable(revision):
            facts.usable.add(revision)

    # Open coordination records, with same-key conflicts and duplicate cues.
    live = {ref: row for ref, row in state.coordination.items() if row["state"] == "open" and usable(ref)}
    for ref, row in live.items():
        conflicts = {(peer, _identity(other)) for peer, other in live.items()
                     if peer != ref and (other["coord_kind"], other["key_ref"]) == (row["coord_kind"], row["key_ref"])
                     and (row["coord_kind"] == "ownership_claim" or other["value"] != row["value"])}
        conflicts |= {(peer, author) for peer, author in row["attempts"] if usable(peer)}
        key, cues = state.keys[row["key_ref"]], set()
        for peer, other in state.coordination.items():
            theirs = state.keys[other["key_ref"]]
            if (peer != ref and usable(peer) and other["coord_kind"] == row["coord_kind"]
                    and other["key_ref"] != row["key_ref"] and key["system"] is None and theirs["system"] is None
                    and any(_similar(a, b) for a in key["labels"].values() for b in theirs["labels"].values())):
                if peer in live:
                    cues.add(peer)
                else:
                    facts.undecided[ref, peer] = "cue_after_close"
        facts.coordination[ref] = {
            "kind": row["coord_kind"], "labels": key["labels"], "system": key["system"],
            "identifier": key["identifier"] if key["system"] else None, "value": row["value"],
            "author": _identity(row), "status": "recorded", "due": row["due"],
            "overdue": False if row["due"] is None else row["due"] < cut if row["coord_kind"] == "commitment" else None,
            "conflicts": conflicts, "cues": cues,
            "decision": _decision(state, row, reader) if row["coord_kind"] == "decision" else None}
        facts.needs[ref] = {ref, *cues, *(peer for peer, _ in conflicts)}
        if row["coord_kind"] == "decision":
            facts.needs[ref] |= {basis for basis in row["basis_records"] if _withdrawn(state, basis)
                                 or basis in state.renderings}
            authority = facts.coordination[ref]["decision"]["authority"]
            if authority != "authority basis unavailable":
                facts.needs[ref].add(authority)

    # The latest checkpoint of each task that the reader may use, by any author, where it leaves the task open
    # (12.2 with question 4 of Amendment 10). One that it may not use plays no part.
    saved = sorted((row for row in state.events.values() if row["channel"] == "task_checkpoint"
                    and row["body"] is not None and usable(row["revision_id"])),
                   key=lambda row: row["commit_position"])
    latest = {row["body"]["task_ref"]: row for row in saved}
    for task, row in latest.items():
        if row["body"]["task_state"] == "open":
            body, cited = row["body"], set()

            def shown(refs):
                # Any other reference is the author's own text, which 10.5.2 of the core shows as recorded.
                cited.update(ref for ref in refs if re.fullmatch(IDENTITY, ref) and ref not in state.deleted)
                return [DELETED_LINK if ref in state.deleted else ref for ref in refs]

            facts.checkpoints[task] = {
                "revision": row["revision_id"], "author": _identity(row, "witness_principal"),
                "time": row["committed_at"],
                **{name: body[name] for name in ("objective", "open_questions", "blockers", "next_steps")},
                **{name: shown(body[name]) for name in ("decision_refs", "obligation_refs", "artifact_refs")},
                "confirmed_work": [(item["text"], shown(refs := item.get("evidence_refs") or []),
                                    not refs or any(not re.fullmatch(IDENTITY, ref) for ref in refs))
                                   for item in body["confirmed_work"]]}      # words of the author's own prove nothing
            facts.needs[row["revision_id"]] = {row["revision_id"], *(cited & facts.usable)}
            if not cited <= facts.usable:
                facts.undecided["task", task] = "unreadable_reference"

    # Controls: identity and kind, never content.
    for ref, row in state.controls.items():
        if row["control_kind"] in LISTED_CONTROLS:
            facts.controls[ref] = row["control_kind"]
        else:
            facts.undecided[ref] = "other_controls"
    granted = {}
    for row in state.grants:
        if reader.session in (None, row["session_id"]):
            facts.grants[row["committed_at"]] = facts.grants.get(row["committed_at"], 0) + 1
            granted[row["commit_position"]] = granted.get(row["commit_position"], 0) + 1

    # Recent events.
    for ref, row in state.events.items():
        if row["body"] is not None and row["channel"] != "task_checkpoint" and (
                not usable(ref) or facts.classes[ref] <= {"R", "X"}):
            facts.withheld_text[ref] = row["body"]
        if not usable(ref) or not recent(row["committed_at"], cut):
            continue
        if row["channel"] in {"task_checkpoint", "author_rendering"}:
            facts.undecided[ref] = "checkpoint_event"
            continue
        classes = facts.classes[ref]
        facts.events[ref] = {
            "observed": (row["observed_at"], row["observed_precision"]), "committed": row["committed_at"],
            "source": row["channel"], "text": row["body"],
            "quote": True if classes <= {"A", "M"} else False if classes <= {"R", "X"} else None,
            # A captured turn of the user has several candidates for its author.
            "author": None if row["channel"] == "captured_turn" else _identity(row, "witness_principal")}

    # The overlay starts at the last checkpoint of the reader's principal, for any task and in any session.
    own = [row["commit_position"] for row in saved if row["witness_principal"] == reader.principal]
    if own:
        first = next(row for row in saved if row["commit_position"] == own[-1])
        facts.start = first["revision_id"], first["body"]["task_ref"], first["committed_at"]
    facts.changes, least, most = {}, 0, 0
    for position, (at, said) in state.commits.items():
        shown = {ref for ref in said if usable(ref)}
        grants = granted.get(position, 0)
        if position > own[-1] if own else at >= cut - OVERLAY_WITHOUT_CHECKPOINT:
            if shown or grants:
                facts.changes[position] = at, shown, grants
        else:
            least += bool(shown or grants)
            most += len(said) + len(state.operational[position]) + grants
    if not own:
        facts.earlier = least, most
    return facts


def _withdrawn(state, basis):
    """D4 12.1 check 1: 'a basis record its author has withdrawn or retracted'."""
    return state.coordination.get(basis, {}).get("state") == "withdrawn" or basis in state.retracted


def _decision(state, row, reader):
    labels = {NO_ROUTES} if row["decision_kind"] == "outcome" else set()
    for basis in row["basis_records"]:
        if _withdrawn(state, basis):
            labels.add(WITHDRAWN)
        if basis in state.renderings:                            # 12.1 check 2, for `reported`
            labels.add(INTERPRETATION)
    if set(row["basis_records"]) & state.deleted:
        labels.add(DELETED_LINK)                                 # 12.6, "Preview": the link says so
    authority = row["authority_basis_ref"]
    record = state.records.get(authority)
    if (record is None or authority in state.deleted or record["logical_id"] in state.deleted
            or not set(record["restriction_tags"]) <= reader.satisfies):
        authority = "authority basis unavailable"
    return {"kind": row["decision_kind"], "status": row["decision_status"], "decider": row["decider"],
            "authority": authority, "purpose": row["purpose"],
            "interval": row["effective_interval"], "labels": labels}
