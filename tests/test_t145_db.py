"""T145 of evidence 1.90; "the note" below is its note T145.

``UPMS_T145_PART`` chooses the part: ``small`` (the suite's default, a regression test that closes nothing), ``a`` or
``c``. Part (b) closes at increment 20; what it asks beyond (a) is not built, so it is refused. The parts of the
row write their record to the file that ``UPMS_T145_RECORD`` names."""
from __future__ import annotations

import hmac
import json
import os
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, replace
from functools import lru_cache
from hashlib import sha256
from itertools import accumulate, chain, cycle, groupby, islice, pairwise, product, zip_longest
from pathlib import Path
from random import Random
from unittest.mock import patch

import regex
import upms
from upms import analyzer, authz, borders, crypto, e2, eq, index, index_jobs, index_reference, lexical, search
from upms.errors import UpmsError
from upms.eq import Structural
from upms.ids import new_id
from upms.index_jobs import APPEND, MERGE, REBUILD
from upms.lexical import And, Not, Or, Phrase, Term

from . import base, sizing, test_deletion, test_increment16c8a_db
from .fretrieval import F_ENV_SEED, F_ENV_SMALL_COUNT, f_env
from .test_lifecycle import NONE

VERSIONS = {"E1": "3", "E2": "3"}        # D4 §9.1 with Amendments 10 and 12, and Amendment 7 point 1 of D4 0.86
BORDER_REASON = "span_border"
BORDER_NOTICE = ("Some phrases or references can be missed where the language or script changes or a sentence ends. "
                 "Try the parts separately.")
RULES = {"en": "en", "zh": "zh-Hans", "fallback": "und"}
WORD, PHRASE, EXCLUSION, ISSUE = GROUPS = ("word", "phrase", "exclusion", "issue")
TOPICS = ("alpha", "bravo", "charlie", "delta")
INSERTED = ("quillwort", "marzipan")     # one word for each rendering; F-ENV has neither
# The stop makes a Chinese word of two characters long enough for the fallback rule.
BROAD = {WORD: [Term(text) for text in ("alpha", "charlie", "fixture", "kubernetes", "docker", "python", "网络。", "文档。",
                                        "接口。", "更新。")],
         PHRASE: [Phrase(text) for text in ("topic bravo", "topic delta", "请检查", "请更新", "继续验证")],
         EXCLUSION: [And((Term("fixture"), Not(Term("alpha")))), And((Term("checks"), Not(Term("kubernetes")))),
                     Or((Term("delta"), Not(Term("fixture")))), Or((Not(Term("alpha")), Not(Term("fixture")))),
                     *(And((Term(text), Not(Term("alpha")))) for text in ("kubernetes", "docker", "python")),
                     And((Or((Term("docker"), Term("python"))), Not(Term("bravo"))))],
         ISSUE: []}


class Noted(dict):
    """A dictionary that tells what is looked up, and what is found."""

    def __init__(self, items, note):
        super().__init__(items)
        self.note = note

    def get(self, key, default=None):
        found = super().get(key, default)
        self.note(key, found)
        return found


@dataclass(frozen=True)
class Part:
    """Each pair counts the small and the large records of one indexing batch, in the order of capture."""
    name: str
    first: int                  # the ordinal of the first small record
    base: tuple                 # indexed first
    appended: tuple             # two batches that one merge can join; a rendering ends the second
    waiting: tuple              # E1 has not indexed these when the first comparison is made
    batch: int
    pairs: int                  # deleted pairs of neighbours
    plans: int
    telling: int                # how many plans must find each E1 segment through one record's own term
    detected: bool = False      # the product's language tags, several spans per record


# An indexing batch also ends at 1 MiB, that is after eight large records. A detected record has four spans.
PARTS = {part.name: part for part in (
    Part("small", 100, ((4, 0),) * 12, ((2, 0), (1, 0)), (5, 0), 16, 3, 160, 1, True),
    Part("a", 0, ((0, 8),) * 13 + ((249, 7),) * 3, ((62, 2), (62, 1)), (153, 0), 256, 6, 1_000, 10),
    Part("c", 100, ((4, 0),) * 20, ((2, 0), (1, 0)), (5, 0), 16, 3, 400, 1, True))}


def schedule(part):
    """All that is fixed before the product runs: ``([{ordinal: text}] for each batch, the ordinals that get a
    rendering, the deleted pairs, the plans)``. Records n and n + 1 share a number and must not share a segment, so
    all even ordinals come first. A deleted pair (n - 1, n) leaves no record that names n. The first two pairs have n
    in a batch that is merged."""
    sizes, rng = (*part.base, *part.appended, part.waiting), Random(F_ENV_SEED)
    small, large = (iter(sorted(f_env(first=first, limit=sum(count)), key=lambda row: row[0] % 2))
                    for first, count in zip((part.first, F_ENV_SMALL_COUNT), zip(*sizes)))
    batches = [{**dict(islice(large, big)), **dict(islice(small, few))} for few, big in sizes]
    ordered = [n for batch in batches for n in batch]
    sources = [n for n in ordered if 100 <= n < F_ENV_SMALL_COUNT][:2]
    spared = {n + step for n in sources for step in (-1, 0, 1)}
    fit = [n for n in ordered if n % 2 and n > 100 and spared.isdisjoint((n, n - 1))]
    held = [rng.choice([n for n in batch if n in fit]) for batch in batches[-3:-1]]
    others = rng.sample([n for n in fit if n not in batches[-3] and n not in batches[-2]], part.pairs - 2)
    gone = [(n - 1, n) for n in held + others]
    return batches, sources, gone, draw(part, batches, sources, gone, rng)


# The English sentence of F-ENV ends in "#101." and a Chinese one follows, in a span of its own. Each phrase stands across
# such a border. No rule can represent it in the Chinese span: a word that only the English one has decides that.
ACROSS = [plan for text in ("1. 继续验证", "0. 请更新") for plan in (
    And((Phrase(text), Term("fixture"), Not(Term("absent")))), And((Term("fixture"), Not(Phrase(text)))))]


def draw(part, batches, sources, gone, rng):
    """[(group, predicate)], a quarter for each group: the plans that name a deleted record, some that match nothing,
    the broad ones, and then one record of every batch in turn, the last ones first."""
    lost = {n for pair in gone for n in pair}
    turns = [n for row in zip_longest(*map(reversed, batches), fillvalue=0) for n in row if n >= 100 and n not in lost]
    topics = {n: raw.split(maxsplit=3)[2].decode() for batch in batches for n, raw in batch.items()}

    def narrow(group, n):
        number = str(n + rng.randrange(2))
        if group == EXCLUSION:
            other = rng.choice([topic for topic in TOPICS if topic != topics.get(n)])
            return And((rng.choice((Term(number), Or((Term(number), Term("absent"))))), Not(Term(other))))
        return {WORD: Term(number), ISSUE: Structural("issue", f"#{n + 1}"), PHRASE: Phrase(rng.choice(
            (f"fixture {n}", f"{n} checks", f"issue #{n + 1}", f"and issue #{n + 1}")))}[group]

    plans = []
    for group in GROUPS:
        found = {WORD: [Term(str(n)) for _, n in gone] + [Term(word) for word in INSERTED],
                 PHRASE: [Phrase(f"fixture {n}") for pair in gone for n in pair],
                 EXCLUSION: [And((Term(str(n)), Not(Term("absent")))) for _, n in gone] + [      # both hits of a rendering
                     And((Or((Term(word), Term(str(n)))), Not(Term("absent")))) for word, n in zip(INSERTED, sources)],
                 ISSUE: [Structural("issue", f"#{n + 1}") for pair in gone for n in pair]}[group] + BROAD[group]
        found += ACROSS if group == EXCLUSION and part.detected else []
        found = dict.fromkeys(found + [narrow(group, rng.randrange(200_000, 1_000_000)) for _ in range(part.plans // 18)])
        for n in cycle(turns):
            if len(found) >= part.plans // 4:
                break
            found.setdefault(narrow(group, n))
        plans += [(group, predicate) for predicate in found]
    return plans


# ---------------------------------------------------------------- the reference (evidence §2.2)

_TOKENS, _IDENTIFIERS = index_reference._canonical_tokens, index_reference._identifiers


class Analysed:
    """What the reference finds in one span of the fixture's own text, and which span it cites."""
    def __init__(self, span, raw, source):
        text = raw[span.start:span.end]
        self.tokens, self.identifiers = tuple(_TOKENS(span, raw)), tuple(_IDENTIFIERS(text))
        self.terms = frozenset(token[0] for token in self.tokens)
        self.citation, self.representation = source or (span.revision, span.number), "rendering" if source else "original"
        self.digest = sha256(text).hexdigest()

    def record(self, tags):
        self.fields = [("tag", tag) for tag in tags]
        self.values = {(kind, value) for kind, value, _ in self.identifiers} | {*self.fields}

    def __getitem__(self, _):                               # the reference cuts the span out of its record
        return self


def analysed_once():
    """The independent matcher over spans that are analysed already. It analyses the plans itself."""
    return patch.multiple(
        index_reference, _identifiers=lambda record: record.identifiers,
        _canonical_tokens=lambda span, raw: raw.tokens if isinstance(raw, Analysed) else _TOKENS(span, raw))


@lru_cache(maxsize=None)
def forms(text):
    """{rule: {(lane, the terms allowed at each position)}} of an atom of undetermined language."""
    return {rule: frozenset((lane, tuple(map(frozenset, positions)))
                            for lane, positions in index_reference._paths(text, tag)) for rule, tag in RULES.items()}


def atoms(tree):
    parts = tree.operands if isinstance(tree, (And, Or)) else (tree.operand,) if isinstance(tree, Not) else ()
    return [atom for part in parts for atom in atoms(part)] or [tree]


def meaning(tree):
    """Two plans are the same if they ask for the same terms in the same shape."""
    if isinstance(tree, (And, Or)):
        return type(tree).__name__, frozenset(map(meaning, tree.operands))
    if isinstance(tree, Not):
        return "Not", meaning(tree.operand)
    return (tree.kind, tree.value) if isinstance(tree, Structural) else frozenset(forms(tree.text).items())


def possible(tree, holds):
    """D2 §3.3 over what ``holds`` says of a term or identifier: a phrase is the AND of its terms, a negated atom is
    unknown. False only if nothing that holds just these can match."""
    if isinstance(tree, Not):
        return True
    if isinstance(tree, (And, Or)):
        return (all if isinstance(tree, And) else any)(possible(part, holds) for part in tree.operands)
    if isinstance(tree, Structural):
        return holds((tree.kind, tree.value))
    return any(all(any(map(holds, allowed)) for allowed in positions)
               for paths in forms(tree.text).values() for _, positions in paths)


@lru_cache(maxsize=None)
def cooked(text):
    """[(character, its first byte, the byte after its last)] as D4 §9.1 compares them. White space is one blank."""
    out, at = [], 0
    for cluster, normal in zip(regex.findall(r"\X", text), index_reference._normal(text), strict=True):
        after = at + len(cluster.encode())
        for c in normal:
            if not regex.match(r"\p{White_Space}", c):
                out.append((c, at, after))
            elif out and out[-1][0] == " ":
                out[-1] = (" ", out[-1][1], after)
            else:
                out.append((" ", at, after))
        at = after
    return out


@lru_cache(maxsize=None)
def spelled(atom):
    """What must stand across a border for this atom, or "" if nothing can: a field is a value, and no text (D-248)."""
    if isinstance(atom, Structural):
        return "" if atom.kind in ("declared", "referent", "tag", "key") else "".join(c for c, *_ in cooked(atom.value)).strip(" ")
    return index_reference._without_outer("".join(c for c, *_ in cooked(atom.text)))


@lru_cache(maxsize=None)
def sign(text, cut):
    """The four characters on each side of the byte ``cut``, and whether a blank stands between. None if the cut is
    inside one character: then nobody can tell."""
    if any(c != " " and lo < cut < hi for c, lo, hi in cooked(text)):
        return None
    left, right = ("".join(c for c, lo, hi in cooked(text) if (lo < cut) == before) for before in (True, False))
    return left.rstrip(" ")[-4:], left.endswith(" ") or right.startswith(" "), right.lstrip(" ")[:4]


def fits(text, cut, words):
    """Whether ``words`` can stand across the byte ``cut`` of ``text`` by its sign."""
    if sign(text, cut) is None:
        return True
    left, blank, right = sign(text, cut)

    def split(at):
        before, after = words[:at], words[at:].removeprefix(" ")
        return (words[at] == " ") == blank and before[-1] != " " and before[-4:].endswith(left[-len(before):]) \
            and after[:4].startswith(right[:len(after)])
    return bool(left and right) and any(map(split, range(1, len(words))))


def open_spans(runs, predicate, found):
    """The spans that nobody can decide yet, found without the product. D4 §10.2 as amended (D-248): ``runs`` holds
    ``(text, [(span, its first byte, the byte after its last)], whether one current segment holds the whole run)`` for
    each piece of a text without a redaction gap. Only a whole run has signs. Beside a border an atom is true if the
    reference ``found`` it in the span, unknown if it can stand across, and else false. The formula follows."""
    crossing = defaultdict(set)
    for text, members, whole in runs:
        for (one, _, cut), (other, *_) in pairwise(members):
            for atom in atoms(predicate):
                if (words := spelled(atom)) and (not whole or fits(text, cut - members[0][1], words)):
                    crossing[one].add(atom)
                    crossing[other].add(atom)

    def truth(tree, ref):
        if isinstance(tree, Not):
            value = truth(tree.operand, ref)
            return None if value is None else not value
        if isinstance(tree, (And, Or)):
            values, decisive = {truth(part, ref) for part in tree.operands}, isinstance(tree, Or)
            return decisive if decisive in values else None if None in values else not decisive
        return ref in found(tree) or (None if tree in crossing[ref] else False)

    return {ref for ref in {*crossing} if truth(predicate, ref) is None}


FACT = ("via", "representation", "revision", "span", "byte_range", "match_range", "match_ranges", "insertion_ranges",
        "text", "rendered_text", "value", "kind", "extractor_version", "modality", "act_state")


def shown(facts, digested=False):
    """The hits of one span with representation, provenance and cited ranges, comparable between the two sides."""
    def plain(name, value):
        if name in ("text", "rendered_text") and not digested:
            return sha256(value.encode()).hexdigest()
        return tuple(plain("", part) for part in value) if isinstance(value, (list, tuple)) else value

    return sorted(repr([(name, plain(name, fact[name])) for name in FACT if name in fact]) for fact in facts)


@dataclass
class Entry:
    """One captured record or rendering in the fixture's own ledger, as it was asked for."""
    name: object                                            # the ordinal, or the inserted word
    text: bytes
    source: tuple | None = None
    edit: dict | None = None


class SeededSequence(test_deletion.DeletionFixture):
    """Only the seeded corpus is eligible. No earlier method can leave live revisions here."""
    quota_bytes = 64 << 30

    def eligible(self, conn):
        """The eligible spans, from the canonical tables and not from the product's selection. They, their texts and
        the edits must be those of the ledger; the reference analyses the ledger's text."""
        rows = conn.execute(
            "SELECT s.revision_id, s.span_no, s.commit_position, e.payload_ref, s.byte_start, s.byte_end, s.language,"
            " s.script, d.of_revision, d.of_span, s.language_corrected, r.logical_id, r.restriction_tags,"
            " ARRAY(SELECT n.declaration_kind FROM canonical.declaration n WHERE n.revision_id = s.revision_id)"
            " FROM canonical.span s JOIN canonical.record r USING (tenant_id, revision_id)"
            " JOIN canonical.event e USING (tenant_id, revision_id)"
            " LEFT JOIN canonical.rendering d USING (tenant_id, revision_id)"
            " WHERE s.tenant_id = %s AND r.home_scope = %s ORDER BY s.commit_position, s.revision_id, s.span_no",
            (self.tenant, self.scope)).fetchall()
        dead = {ref for ref, in conn.execute(
            "SELECT logical_or_revision_id FROM canonical.tombstone WHERE tenant_id = %s", (self.tenant,))}
        found, ends = {}, Counter()
        for row in rows:
            ref, source = row[:2], row[8:10] if row[8] else None
            if not dead.isdisjoint((row[0], row[8], row[11])):
                continue
            entry = self.ledger[row[0]]
            self.assertEqual((row[4], source), (ends[row[0]], entry.source), "not the ledger's spans or sources")
            self.assertLessEqual({*row[13]}, {"none"}, "the fixture declares nothing; E2 would hold it too")
            ends[row[0]] = row[5]
            span = found[ref] = lexical.Span(*row[:8], original_revision=row[8], original_span=row[9], corrected=row[10])
            self.assertEqual(self.spans.setdefault(ref, span), span, "a canonical span changed")
            if source:
                self.edits[row[0]], = self.jobs.read_edits(conn, span)
                self.assertEqual({name: self.edits[row[0]][name] for name in entry.edit}, entry.edit, "not the edit asked for")
                at, inserted = (self.edits[row[0]][name] for name in ("insert_at", "text"))
                raw = self.ledger[source[0]].text[self.spans[source].start:self.spans[source].end]
                self.assertEqual(raw[:at] + inserted.encode() + raw[at:], entry.text, "not the source with its edit")
            if ref not in self.records:
                self.assertEqual(sha256(self.jobs.read(conn, span)).digest(), sha256(entry.text).digest(), "another text")
                self.records[ref] = Analysed(span, entry.text, source)
            self.records[ref].record(row[12])
        self.assertEqual(ends, {revision: len(entry.text) for revision, entry in self.ledger.items()
                                if revision not in self.lost}, "not the records of the ledger")
        return found

    def reference(self, spans, group, predicate, **options):
        """``({span: its hits as the product must show them}, the spans left undecided)``."""
        unknown, matcher = set(), index_reference.match
        options |= {"edits": lambda span: [self.edits[span.revision]],
                   "source_of": lambda span: self.spans[self.records[span.ref].citation]}
        if group == ISSUE:
            matcher, options["fields"] = index_reference.exact, lambda span: self.records[span.ref].fields
        else:
            options["unknown"] = unknown
        with analysed_once():
            found = matcher(predicate, "und", spans, lambda span: self.records[span.ref], **options)
        return {ref: shown(self.cited(ref, hits, group), True) for ref, hits in found.items()}, unknown

    def cited(self, ref, hits, group):
        record, edit = self.records[ref], self.edits.get(ref[0])
        source = self.spans[record.citation]
        fact = {"representation": record.representation, "revision": ref[0], "span": record.citation,
                "via": "extraction" if group == ISSUE else "original"}
        place = {"byte_range": (source.start, source.end), "text": self.records[record.citation].digest}
        if edit:
            fact |= {"via": "rendering_insertion", "modality": "interpretation", "act_state": "unconfirmed"}
            if not hits:                                    # it holds as a whole, without a hit of its own
                return [fact | {"match_ranges": ()}]
            fact |= place | {"rendered_text": record.digest, "insertion_ranges": (
                (edit["insert_at"], edit["insert_at"] + len(edit["text"].encode())),)}
        if group != ISSUE:
            return [fact | {"match_ranges": hits}]
        return [fact | place | {"match_range": where, "kind": kind, "value": value, "extractor_version": VERSIONS["E2"]}
                for kind, value, where in hits]

    # ------------------------------------------------------------ publications

    def log_commits(self):
        """Note every change of a segment or a stored body, with its transaction."""
        self.sql("""CREATE TABLE public.t145_log (n bigint GENERATED ALWAYS AS IDENTITY, tx text, change text, segment jsonb);
                    CREATE FUNCTION public.t145_note() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER AS $$ BEGIN
                      INSERT INTO public.t145_log (tx, change, segment) VALUES (
                        pg_current_xact_id(), TG_TABLE_NAME || ' ' || TG_OP, to_jsonb(coalesce(NEW, OLD))
                          - '{postings,summary,statistics}'::text[]);
                      RETURN NULL; END $$""")
        for table in ("canonical.segment", "serving.e1_body", "serving.e2_body"):
            self.sql(f"CREATE TRIGGER t145 AFTER INSERT OR UPDATE OR DELETE ON {table} FOR EACH ROW"
                     " EXECUTE FUNCTION public.t145_note()")

    def look(self, label):
        """What each commit since the last look published: [(tier, the retired segments, the fresh ones)], each
        {identity: its spans}. Every segment that was ever published must hold exactly what it declares."""
        commits = []
        rows = self.sql("SELECT * FROM public.t145_log WHERE n > %s ORDER BY n", (self.logged,))
        for _, changes in groupby(rows, key=lambda row: row[1]):
            before = {tier: dict(found) for tier, found in self.now.items()}
            for self.logged, _, change, row in changes:
                identity = row["segment_id"]
                if not change.startswith("segment "):       # a body is written once
                    self.assertTrue(change.endswith("DELETE") or change.endswith("INSERT") and identity not in self.written,
                                    f"a stored body was edited in place: {change}")
                    self.written.add(identity)
                    continue
                tier, seal = row["tier"], (row["summary_ref"], row["stats_ref"])
                was = self.now[tier].pop(identity, None)
                if row["state"] == "published" and change != "segment DELETE":
                    members = frozenset((revision, number) for revision, runs in row["span_ranges"].items()
                                        for start, end in runs for number in range(start, end))
                    self.assertTrue(was is not None or identity not in self.seals, f"{tier}: a segment was published again")
                    self.assertEqual(self.seals.setdefault(identity, (seal, members)), (seal, members),
                                     f"{tier}: a segment was edited in place")
                    self.now[tier][identity] = members
            commits += [(tier, {i: old[i] for i in old.keys() - new.keys()}, {i: new[i] for i in new.keys() - old.keys()})
                        for tier, old in before.items() if old.keys() != (new := self.now[tier]).keys()]
        with self.snap().conn as conn:
            self.eligible(conn)
            for tier, version in VERSIONS.items():
                segments = {segment.identity: segment for segment in index.published(conn, self.tenant, self.scope, tier)}
                self.assertEqual({at: version for at in self.now[tier]},
                                 {at: segment.version for at, segment in segments.items()}, f"{tier}: the catalog")
                for at in segments.keys() - self.contents.keys():
                    self.contents[at] = {"tier": tier, "version": version, **self.exact(
                        conn, tier, segments[at], self.now[tier][at])}
        self.assertLessEqual(self.seals.keys(), self.contents.keys(), "a segment was published only for a moment")
        for tier, found in self.now.items():
            every = [ref for members in found.values() for ref in members]
            self.assertEqual(len(every), len(set(every)), f"{tier}: a span is in two segments")
        self.layouts[label] = {tier: list(found) for tier, found in self.now.items()}
        return commits

    def exact(self, conn, tier, segment, members):
        """Unseal and decode a segment without the product's decoder, compare its dictionary and every posting, and
        return its content for the record. No stored body can change later: ``look`` sees every write."""
        sealed = conn.execute(f"SELECT postings, summary FROM serving.{tier.lower()}_body WHERE tenant_id = %s AND"
                              " segment_id = %s", (self.tenant, segment.identity)).fetchone()
        key = self.jobs.index_key(conn, self.scope, segment.key_version).use(self.jobs.clock)
        content = hmac.digest(key, f"upms/{tier}/segment-encryption\0".encode(), "sha256")
        postings, summary = (json.loads(crypto.open_sealed(content, self.tenant, segment.identity,
                                                           segment.associated_data(kind), body))["value"]
                             for kind, body in zip((index.POSTINGS, index.SUMMARY), sealed))

        @lru_cache(maxsize=None)
        def name(*term):                                    # the product's key and key function, only to name a term
            return analyzer.keyed_term(key, term[1], version=VERSIONS[tier], representation=term[0]).hex() \
                if tier == "E1" else e2.term_hash(key, *term, VERSIONS[tier])

        wanted, actual, logical = defaultdict(Counter), {}, []
        for ref in members:
            start, record = self.spans[ref].start, self.records[ref]
            rows = [((record.representation, term), (lane, at, after - at, start + lo, start + hi))
                    for term, lane, at, after, lo, hi in record.tokens] if tier == "E1" else [
                *((item, ()) for item in record.fields),
                *(((kind, value), (start + lo, start + hi)) for kind, value, (lo, hi) in record.identifiers)]
            source, number = record.citation
            logical.append(f"{self.ledger[ref[0]].name}/{ref[1]}")
            self.record["postings"][tier][logical[-1]] = {
                "representation": record.representation, "cites": f"{self.ledger[source].name}/{number}",
                "entries": sorted(rows)}
            for term, where in rows:
                wanted[name(*term)][*ref, *where] += 1
        for term, entries in postings.items():
            actual[term] = Counter(map(tuple, entries)) if tier == "E2" else Counter(
                (revision, number, lane, at, advance, *offset) for revision, number, lanes in entries
                for lane, *places in lanes for at, advance, offset in zip(*places, strict=True))
        self.assertEqual((len(wanted.keys() - set(summary)), len(set(summary) - wanted.keys()), summary),
                         (0, 0, sorted(wanted)), f"{tier}: the summary lacks terms, or has others")
        self.assertEqual(sum(actual.get(term) != wanted.get(term) for term in actual.keys() | wanted.keys()), 0,
                         f"{tier}: the postings of so many terms differ")
        return {"terms": len(wanted), "members": sorted(logical)}

    def purge(self, revision, label):
        """Run one deletion to its end and judge each publication that it committed."""
        self.finish_purge(self.deletions[revision])
        for tier, retired, fresh in self.look(label):
            self.assertTrue(all(any(ref[0] == revision for ref in members) for members in retired.values()),
                            f"{tier}: a purge replaced another segment")
            left = [sorted(ref for ref in members if ref[0] not in self.lost) for members in retired.values()]
            self.assertCountEqual(map(sorted, fresh.values()), filter(None, left), f"{tier}: not the survivors")
        self.assertNotIn(revision, {ref[0] for found in self.now.values() for members in found.values() for ref in members},
                         "a purged record is still published")

    def delete(self, revision):
        self.lost.add(revision)
        self.deletions[revision] = self.drop([revision], self.connection("cli"))["deletion_id"]

    def whole(self, mode, tier):
        """One job takes one batch; repeat it until the mode has nothing left to do."""
        self.job = None
        while not self.job or mode == APPEND or self.sql(
                "SELECT 1 FROM canonical.segment WHERE tenant_id = %s AND tier = %s AND state = 'building' LIMIT 1",
                (self.tenant, tier)):
            self.job, self.done = object(), set()
            try:
                self.made[self.build(mode, tier=tier).identity] = self.done
            except UpmsError as error:
                self.assertEqual((mode, error.fields.get("reason")), (APPEND, "index_not_due"), error)
                break
        self.job = None

    def index(self, label, mode, revisions, *tiers):
        """Index these new records in these tiers. The commits only add segments, and these hold exactly the records.
        Neighbours never share one."""
        for tier in tiers:
            self.whole(mode, tier)
        commits, added = self.look(label), {tier: {} for tier in tiers}
        for tier, retired, fresh in commits:
            self.assertFalse(retired, f"{tier}: indexing retired a segment")
            added[tier] |= fresh
            for members in fresh.values():
                names = {self.ledger[ref[0]].name for ref in members if self.ledger[ref[0]].edit is None}
                self.assertFalse(names & {n + 1 for n in names}, f"{tier}: neighbours in one segment")
        for tier, found in added.items():
            self.assertEqual({ref for members in found.values() for ref in members},
                             {ref for ref in self.spans if ref[0] in revisions}, f"{tier}: not exactly these records")
        return added

    # ------------------------------------------------------------ one plan

    def watch(self):
        """Note all that is read or judged, also if it fails (``read``), and what succeeds (``done``): bodies that open,
        inputs that arrive whole, texts analysed to the end. Each entry names its E1 route, if it is in one."""
        self.calls, self.read, self.done, self.used, self.job, self.at, self.asked = [], set(), set(), {}, None, None, None
        evaluate, decode, ranking, native, listed, possible_here = (
            self.jobs.evaluate, index.decode, index.Snapshot.term_statistics, index.Snapshot._evaluate,
            index._posting_entries, index._possible)

        def routed(snapshot, plan, *args, **options):
            self.at = plan.representation
            result, self.at = native(snapshot, plan, *args, **options), None
            return result

        def evaluated(snapshot, plan, *, stop=None):        # what one evaluation does pays for no other
            self.done = set()
            result = evaluate(snapshot, plan, stop=stop)
            self.calls.append(({span.ref for span in snapshot.spans}, result, self.done))
            self.done = set()
            return result

        # The postings select a span: E2 by the list of the value, E1 if the plan is possible with the span's entries.
        def select(refs):
            self.done |= {(self.at, ref, "selected") for ref in refs}

        def entries(*args):
            return Noted(listed(*args), lambda ref, _: setattr(self, "asked", ref))

        def possibly(*args):
            ref, self.asked = self.asked, None              # a nested call is no answer about the span
            answer = possible_here(*args)
            select([ref] if answer and ref is not None else [])
            return answer

        def decoded(tenant, segment, kind, *args):
            value = decode(tenant, segment, kind, *args)
            self.done.add((self.at, segment.identity, kind))
            if segment.tier == "E2" and kind == index.POSTINGS:
                return Noted(value, lambda _, found: select(tuple(entry[:2]) for entry in found))
            return value

        def ranked(*args, **options):
            """The ranking is no part of T145: its gaps leave the exact outcome, but not without a note. Its reads count."""
            stats = ranking(*args, **options)
            if stats.stopped or stats.uncounted:
                self.gaps.append([repr(self.predicate), args[2], stats.stopped, stats.uncounted])
            return replace(stats, stopped=None, uncounted=0)

        def reading(owner, name, what, whole=lambda _: True):
            called = getattr(owner, name)

            def tapped(*args):
                items = {(self.at, item) for item in what(*args)}
                self.read |= items
                value = called(*args)
                self.done |= items if whole(value) else set()
                return value
            self.enterContext(patch.object(owner, name, tapped))

        def analysing(owner, name):
            called = getattr(owner, name)

            def tapped(spans, text, *rest):
                items = {(self.at, span.ref) for span in ([spans] if owner is lexical else spans)}
                self.read |= items
                place = next((part for part in rest if isinstance(part, analyzer.Place)), None)
                # The copy of an older job ended with its lease (D4 9.6). One that this job makes is its own.
                own = self.job is None or self.used.setdefault(id(text), (self.job, text))[0] is self.job

                def consumed(entries):
                    yield from entries
                    if own and (place is None or place.next is None):       # all of it was taken, the last part too
                        self.done |= items
                return consumed(called(spans, text, *rest))
            self.enterContext(patch.object(owner, name, tapped))

        reading(self.inst.store, "get", lambda unit, _: {unit})
        reading(self.jobs, "read", lambda _, span: {span.ref}, whole=lambda _: False)       # judged by its analysis
        reading(self.jobs, "input_fields", lambda _, unit, __: {("fields", unit)}, whole=lambda page: page["next_offset"] is None)
        reading(e2, "_canonical_match", lambda _, span, *__: {span.ref})
        analysing(lexical, "analyze_span")
        analysing(e2, "sources")
        for owner, name, tap in (
                (self.jobs, "evaluate", evaluated), (index, "decode", decoded),
                (index, "_posting_entries", entries), (index, "_possible", possibly),
                (index.Snapshot, "term_statistics", ranked), (index.Snapshot, "_evaluate", routed),
                (search, "CANDIDATE_CAP", 1 << 30)):
            self.enterContext(patch.object(owner, name, tap))

    def faults(self, conn, spans, group, predicate, expected):
        """Run the product's evaluator and group assembly on one plan. Why that is no agreement, or an empty set."""
        faults, route = set(), "structural" if group == ISSUE else "lexical"

        def ask(holds, text):
            if not holds:
                faults.add(text)

        self.calls, self.read, self.predicate = [], set(), predicate
        out = search.execute(
            conn, self.inst.committer, self.jobs, authz.Caller(self.ids["owner"]), search.Request("T145"),
            search.Compiled([search.Member("formula", route, predicate)], [], [], []),
            (None, "processor_ineligible", 0), budget=1e6, within={self.scope})
        published = set().union(*self.now["E2" if group == ISSUE else "E1"].values())
        lawful = set()
        for ref in spans:
            record, at = self.records[ref], None if group == ISSUE else self.records[ref].representation
            if ref not in published or possible(predicate, (
                    record.values if group == ISSUE else record.terms).__contains__):
                lawful |= {(None, ref), (None, ref[0])} | {
                    (at, item) for examined in (ref, record.citation) for item in (examined, examined[0])}
        ask(self.read <= lawful,
            "a route reads or judges a span that neither waits nor is its candidate by the postings, nor the source of one")
        ask(set().union(*(searched for searched, _, _ in self.calls)) == spans.keys(), "not every span is searched")
        left = self.open_borders(spans, group, predicate)
        ask(out.border_notice == bool(left), "the border notice differs from the reference")
        skipped = [(row["reason"], row["spans"]) for row in out.skipped if row["route"] != "similarity"]
        ask(skipped == [(BORDER_REASON, len(left))] * bool(left), "the skipped count or reason differs from the reference")
        self.borders += len(left)
        if left:                                            # a rendering can hold while its original stays open
            expected = self.reference([span for ref, span in spans.items() if ref not in left], group, predicate)[0]
        for searched, result, done in self.calls:
            if group == ISSUE:
                ask(result.unevaluated_spans == result.border_spans == left & searched,
                    "the E2 spans left undecided differ from the reference")
            for representation, found in ((None, result.e2[predicate]),) if group == ISSUE else (
                    ("original", result), ("rendering", result.rendering)):
                rows = {ref for ref in searched if representation in (None, self.records[ref].representation)}
                if rows:
                    self.route(ask, representation, found, rows, done, expected.keys() & rows, group, predicate, left)
            ask({ref: shown(result.matches[ref] if group == ISSUE else result.route_matches.get(ref, ()))
                 for ref in result.matches} == {ref: expected[ref] for ref in expected.keys() & searched},
                "the hits of the route differ from the reference")
        ask(out.complete == (not left) and out.records_complete and not (out.capped or out.generation_stopped or out.events),
            "the exact result is incomplete, or does not say so")

        groups = defaultdict(dict)
        for ref, facts in expected.items():
            groups[ref[0]][ref] = facts
        wanted = sorted(repr((revision, revision, self.scope, sorted(found.items()))) for revision, found in groups.items())
        _, listed, _ = search._ordering(conn, self.inst.committer, out, self.scope, search.CONFIGURATIONS[1].ordering, None)
        for name, hits in ("exact groups", out.hits.items()), (
                "exact list before the page", ((hit.revision, hit) for hit in listed)):
            ask(sorted(repr((key, hit.revision, hit.scope, sorted((ref, shown(facts)) for ref, facts in hit.spans.items())))
                       for key, hit in hits) == wanted, f"the {name} differ from the reference")
        ask({(fact["route"], fact["member"]) for hit in listed for facts in hit.spans.values() for fact in facts}
            <= {(route, "formula")}, "a hit has another route or member")
        return faults

    def open_borders(self, spans, group, predicate):
        """The spans of the fixture that its signs, and the runs that still wait, leave undecided (``open_spans``)."""
        runs, members = [], defaultdict(list)
        for ref, span in sorted(spans.items()):
            members[ref[0]].append((ref, span.start, span.end))
        for revision, run in members.items():               # a record of F-ENV has no gap, and keeps its first analysis
            if len(run) == 1:
                continue
            runs.append((self.ledger[revision].text.decode(), run, any(
                {ref for ref, *_ in run} <= held for held in self.now["E1"].values())))

        @lru_cache(maxsize=None)
        def found(atom):
            return self.reference(spans.values(), group, atom, **({} if group == ISSUE else {"raw_truth": True}))[0].keys()
        return open_spans(runs, predicate, found)

    def route(self, ask, representation, found, rows, done, hits, group, predicate, undecided):
        """Each span of ``rows`` is ruled out soundly, looked up in its segment's postings, or scanned in the delta. Only
        what this evaluation has ``done`` shows it, and that the text confirmed its ``hits`` and all that postings selected."""
        def judged(refs):
            return {(representation, item) for ref in refs for item in (ref, ref[0])} <= done

        if found is None or found.unavailable is not None or getattr(found, "pruning_disabled", False):
            return ask(False, "the index is not used")
        ask(found.evaluated >= rows - undecided, "an eligible span is not evaluated")
        if group != ISSUE:
            ask(found.unevaluated_spans == dict.fromkeys(rows & undecided, BORDER_REASON)
                and found.border_spans == rows & undecided,
                f"the {representation} spans left undecided differ from the reference")
        selected = {ref for at, ref, *kind in done if kind == ["selected"] and at == representation}
        ask(judged(hits | selected & rows), "a hit or a selected span is not judged by its text")
        restricted = not possible(predicate, frozenset().__contains__)      # else an exact scan is as good
        tier, parts = ("E2", dict(found.parts)) if group == ISSUE else ("E1", found.segments | {"delta": found.delta})
        delta, left = parts.pop("delta"), set(rows)
        for identity, members in self.now[tier].items():
            own, part = members & rows, parts.pop(identity, None)
            left -= own
            if part is not None and part.status == "pruned":
                self.prunes += bool(own)
                ask(not own or (representation, identity, index.SUMMARY) in done,
                    "a segment is ruled out without its summary")
                ask(tier == "E1" and not possible(predicate, self.dictionary(identity, representation).__contains__),
                    "a segment is wrongly ruled out")
            elif own:
                ask(part is not None and part.status == "evaluated" and (
                    part.reason is None and (representation, identity, index.POSTINGS) in done
                    or not restricted and judged(own)),
                    "a segment is not answered from its postings")
        ask(not parts, "a segment that is not published")
        ask((delta.status, delta.spans) == ("evaluated", len(left)) and judged(left), "the delta is not scanned")

    def dictionary(self, identity, representation):
        """How many records of the segment hold each term, as the reference finds them."""
        if (identity, representation) not in self.dictionaries:
            terms = {(ref[0], term) for ref in self.now["E1"][identity]
                     if self.records[ref].representation == representation for term in self.records[ref].terms}
            self.dictionaries[identity, representation] = Counter(term for _, term in terms)
        return self.dictionaries[identity, representation]

    # ------------------------------------------------------------ both comparisons

    def unmet(self, part, plans, answers, former):
        """The conditions of the note's paragraph "Plans" that do not hold at this comparison. ``former`` holds, for
        each plan that matches nothing, the deleted spans that it would match."""
        faults, numbers = [], {group: [n for n, plan in enumerate(plans) if plan[0] == group] for group in GROUPS}

        def ask(holds, text):
            if not holds:
                faults.append(text)

        ask(len({meaning(predicate) for _, predicate in plans}) == len(plans) == part.plans, "distinct plans")
        for group, predicate in plans:
            texts = [forms(atom.text) for atom in atoms(predicate) if not isinstance(atom, Structural)]
            ask(all(paths for text in texts for paths in text.values()), f"an analyzer rule cannot represent {predicate}")
            # A word is one word of the Chinese rule's dictionary lane, which also takes a Latin word or number as one.
            words = [len(positions) for text in texts for lane, positions in text["zh"] if lane == "word"]
            ask({WORD: isinstance(predicate, Term) and words == [1], PHRASE: isinstance(predicate, Phrase) and min(
                words, default=0) > 1, EXCLUSION: "Not" in repr(predicate), ISSUE: isinstance(predicate, Structural)
                 and predicate.kind == "issue"}[group], f"no {group}: {predicate}")
        for group, members in numbers.items():
            ask(len(members) == part.plans // 4, f"{group}: a quarter of the plans")
            ask(5 * sum(not answers[n] for n in members) >= len(members), f"{group}: a fifth match nothing")
            ask(any(former[n] for n in members), f"{group}: one of those names a deleted record")

        def one(text, found):                               # the same plan at both comparisons
            self.met[text] = found & self.met.get(text, found)
            ask(self.met[text], text)

        for revision in self.held:
            for group in (WORD, ISSUE):
                one(f"{group}: a plan for the held deletion {self.ledger[revision].name}",
                    {n for n in numbers[group] if revision in {ref[0] for ref in former[n]}})
        for revision, entry in self.ledger.items():
            if entry.edit:
                ref = revision, 0
                one(f"{entry.name} alone", {n for n in numbers[WORD] if plans[n][1] == Term(entry.name)
                                            and answers[n].keys() == {ref}})
                one(f"one plan for {entry.name} and its original", {
                    n for n, found in enumerate(answers) if entry.source in found and "rendered_text" in str(found.get(ref))})
        finds = {identity: set() for identity in self.now["E1"]}
        home = {ref: identity for identity, members in self.now["E1"].items() for ref in members}
        for n, (group, predicate) in enumerate(plans):
            for ref in answers[n].keys() & home.keys() if group != ISSUE else ():
                # Without the terms that only this record holds, would the segment's summary rule it out?
                terms = self.dictionary(home[ref], self.records[ref].representation)
                if not possible(predicate, lambda term: terms[term] > (term in self.records[ref].terms)):
                    finds[home[ref]].add(n)
        least = min(map(len, finds.values()))
        ask(least >= part.telling, f"E1: a segment is found by {least} plans through one record's term")
        some = min(sum(not members.isdisjoint(answers[n]) for n in numbers[ISSUE]) for members in
                   self.now["E2"].values() if any(self.records[ref].identifiers for ref in members))
        ask(some >= 1, "E2: a segment is found by no issue plan")
        sizes = [len({ref[0] for ref in found}) for found in answers]
        if part.name == "a":
            one("a plan matches more than 100 records", {n for n, size in enumerate(sizes) if size > 100})
        rules = Counter(rule for (group, predicate), found in zip(plans, answers)       # through a word, not an exclusion
                        if group != ISSUE and not possible(predicate, frozenset().__contains__)
                        for rule in {index_reference._mode(span.language, span.script) for span in map(self.spans.get, found)})
        ask(not part.detected or min(rules[rule] for rule in RULES) >= 5, f"plans for each rule: {rules}")
        self.assertFalse(faults, "the plans do not meet their quotas")
        return {"fewest E1 plans": least, "fewest E2 plans": some, "most records": max(sizes), "rules": rules}

    def compare(self, part, plans, publish, phase):
        self.assertEqual(self.look(f"compared after {publish}"), [], "something was published since")
        snapshot = self.snap()
        self.dictionaries, self.prunes, self.borders, self.gaps, wrong = {}, 0, 0, [], Counter()
        spans = self.eligible(snapshot.conn)
        self.assertEqual({span.ref for span in snapshot.spans}, spans.keys())
        for tier, found in self.now.items():
            waiting = {ref for ref in spans if ref[0] in self.waiting and (tier, publish) == ("E1", MERGE)}
            self.assertEqual({*spans} - waiting, set().union(*found.values()), f"{tier}: the published membership")
        with phase(f"{publish}: judge every plan by the reference"):
            judged = [self.reference(spans.values(), *plan) for plan in plans]
            self.assertFalse([plan for plan, (_, unknown) in zip(plans, judged) if unknown], "no definite answer")
            answers = [found for found, _ in judged]
            deleted = [span for ref, span in self.spans.items() if ref not in spans]
            former = [{} if found else self.reference(deleted, *plan)[0] for plan, found in zip(plans, answers)]
            counts = self.unmet(part, plans, answers, former)
        with phase(f"{publish}: compare", plans=len(plans)):
            for (group, predicate), expected in zip(plans, answers):
                for fault in self.faults(snapshot.conn, spans, group, predicate, expected):
                    wrong[fault] += 1
                    if wrong[fault] <= 3:
                        print(f"T145 {publish}: {fault}: {predicate}", flush=True)
        snapshot.conn.close()
        for gap in self.gaps[:3]:
            print(f"T145 {publish}: one of {len(self.gaps)} ranking gaps, which the full run must explain: {gap}", flush=True)
        self.record["results"][publish] = counts | {
            "plans compared": len(plans), "prunes": self.prunes, "undecided at borders": self.borders, "matches": sum(map(len, answers)), "disagreements": wrong,
            "plans that match nothing": answers.count({}), "ranking gaps": self.gaps}
        self.save()
        self.assertFalse(wrong, "disagreements")
        self.assertGreater(self.prunes, 0, "no summary ruled a segment out")
        self.assertEqual(self.borders > 0, part.detected, "only records of several spans have borders")

    def save(self, outcome="unfinished"):
        """The record names what ran: the test, the product, the settings and the manifest."""
        self.record |= {"outcome": outcome, "layouts": self.layouts, "segments": self.contents}
        if target := os.environ.get("UPMS_T145_RECORD"):
            Path(target).write_text(json.dumps(self.record, ensure_ascii=False, indent=1))

    def test_T145_small_seeded_sequence_compares_deletions_merges_and_renderings_with_reference(self):
        name = os.environ.get("UPMS_T145_PART", "small")
        self.assertIn(name, PARTS, "part (b) closes at increment 20 and has quotas of its own, which are not built")
        self.assertTrue(os.environ.get("UPMS_T145_RECORD") or name == "small", "a part of the row keeps its record")
        self.assertEqual(VERSIONS, {"E1": analyzer.VERSION, "E2": eq.VERSION})
        part, phase = PARTS[name], sizing.Phases("T145", base.cluster(), self.root)
        batches, sources, gone, plans = schedule(part)
        root = Path(upms.__file__).parent
        files = "".join(f"{sha256(path.read_bytes()).hexdigest()}  {path.relative_to(root)}\n" for path in sorted(
            root.rglob("*")) if path.is_file() and "__pycache__" not in path.parts)
        manifest = {"order": [list(batch) for batch in batches], "deleted": gone, "held": [n for _, n in gone[:2]],
                    "renderings": dict(zip(INSERTED, sources)), "plans": [[group, repr(tree)] for group, tree in plans]}
        self.record = {"part": name, "seed": F_ENV_SEED, "versions": VERSIONS, "results": {}, "manifest": manifest,
                       "postings": {tier: {} for tier in VERSIONS},
                       "settings": {**asdict(part), "batch bytes": index_jobs.BATCH_BYTES, "cap": 1 << 30, "budget": 1e6},
                       "test": sha256(Path(__file__).read_bytes()).hexdigest(), "product": sha256(files.encode()).hexdigest(),
                       "manifest digest": sha256(json.dumps(manifest).encode()).hexdigest()}
        print("\nT145", {key: value for key, value in self.record.items() if key not in (
            "manifest", "settings", "postings")}, flush=True)
        self.enterContext(patch.object(self.jobs, "batch_spans", part.batch))
        self.ledger, self.spans, self.records, self.contents, self.seals, self.layouts = {}, {}, {}, {}, {}, {}
        self.lost, self.written, self.deletions, self.met, self.edits, self.made, captured = set(), set(), {}, {}, {}, {}, {}
        self.now, self.logged = {tier: {} for tier in VERSIONS}, 0
        self.log_commits()
        self.watch()

        def capture(*texts, rendering=None):
            before = {*self.ledger}
            for n, raw in chain.from_iterable(batch.items() for batch in texts):
                captured[n] = (self.own if part.detected else self.put)(raw.decode())
                self.ledger[captured[n]] = Entry(n, raw)
            if rendering is not None:
                word, source = INSERTED[rendering], (captured[sources[rendering]], 0)
                edit = {"insert_at": 0, "text": word + " ", "link_ref": source[0], "basis": "author context"}
                out = self.ok(self.mcp, "add_rendering", request_id=new_id(), of_revision=source[0], of_span=0,
                              edits=[dict(edit)], declarations=NONE)
                self.ledger[self.envelope(out)["result"]["revision_id"]] = Entry(
                    word, edit["text"].encode() + self.ledger[source[0]].text[:self.spans[source].end], source, edit)
            return self.ledger.keys() - before

        with phase("capture and index", records=sum(map(len, batches))):
            self.index("base", REBUILD, capture(*batches[:-3]), *VERSIONS)
            left = self.index("first append", APPEND, capture(batches[-3]), *VERSIONS)
            right = self.index("second append", APPEND, capture(batches[-2], rendering=0), *VERSIONS)
            self.waiting = capture(batches[-1], rendering=1)
            self.index("before deletion", APPEND, self.waiting, "E2")       # these wait for E1 alone
        doomed = {captured[n] for pair in gone for n in pair}
        for tier, found in self.now.items():
            self.assertGreaterEqual(sum(any(ref[0] in doomed for ref in members) for members in found.values()), 3,
                                    f"{tier}: deletions from three segments")
        self.held = [captured[n] for _, n in gone[:2]]
        with phase("delete and purge", records=len(doomed)):
            for revision in self.held:                      # behind their barriers, and no purge may start
                self.delete(revision)
                self.inst.purge._delay_retry("deletion", self.deletions[revision], 86_400)
            self.assertEqual(self.look("hold"), [], "a barrier published something")
            self.assertEqual({"serving_blocked"}, {self.state_of(self.deletions[ref]) for ref in self.held}, "not held")
            self.assertTrue({*self.held}.isdisjoint(span.revision for span in self.snap().spans), "no barrier yet")
            for tier, (revision, batch) in product(VERSIONS, zip(self.held, (left, right))):
                members, = batch[tier].values()
                self.assertLessEqual({ref for ref, record in self.records.items() if revision in (ref[0], record.citation[0])},
                                     members, f"{tier}: a merge input lacks spans of its held deletion")
            for revision in sorted(doomed - {*self.held}, key=lambda revision: self.ledger[revision].name):
                self.delete(revision)
                self.purge(revision, "before merge")
        for tier in VERSIONS:
            self.assertIsNotNone(self.build(MERGE, tier=tier))
            (at, retired, fresh), = self.look("after merge")
            self.assertEqual((at, retired), (tier, left[tier] | right[tier]), "a merge joins the two appended batches")
            self.assertEqual([*fresh.values()], [{ref for members in retired.values() for ref in members
                                                  if ref[0] not in self.lost}], f"{tier}: not exactly the surviving union")
        self.compare(part, plans, MERGE, phase)
        self.inst.purge._retry_after.clear()
        for revision in self.held:
            self.purge(revision, "before rebuild")
        with phase("rebuild"):
            for tier in VERSIONS:
                old = {**self.now[tier]}
                self.whole(REBUILD, tier)
                self.assertEqual({at for at, _, _ in self.look("after rebuild")}, {tier})
                self.assertFalse(old.keys() & self.now[tier].keys(), f"{tier}: an old segment is left")
                for identity, members in self.now[tier].items():
                    done = self.made[identity]              # by the segment's own job
                    self.assertLessEqual({(None, item) for ref in members for item in (
                        ref, ref[0], *([("fields", ref[0])] if tier == "E2" else []))}, done, f"{tier}: not all read and analysed afresh")
                    self.assertNotIn(index.POSTINGS, {last for *_, last in done}, f"{tier}: a rebuild opened an old index")
        self.compare(part, plans, REBUILD, phase)
        self.save("agreement")


class BordersOfARun(test_increment16c8a_db.FragmentCase):
    """What F-ENV has not: a redaction gap, a tag corrected later, and atoms that are fields of a record."""

    def test_T145_the_reference_knows_runs_signs_generations_gaps_and_kinds(self):
        texts = {name: pieces for name, *pieces in (
            ("whole", "Docker", "コンテナ", "の移行"), ("stale", "Docker", "コンテナ", "の移行"), ("split", "Docker", "コンテナ", "の移行"),
            ("stale end", "Docker", "コンテナ", "の移行"), ("split end", "Docker", "コンテナ", "の移行"),
            ("cut", "DockerX", "コンテナ", "の移行Y", "Redis"), ("sign", "a ticket #", "42 is open"), ("blank", "zebra ", "コンテナ"))}
        made = {name: self.put("".join(pieces), [(piece, *(("en", "Latn") if piece.isascii() else ("ja", "Kana")))
                                                 for piece in pieces]) for name, pieces in texts.items()}
        texts["cut"][0], texts["cut"][2] = "Docker", "の移行"
        second_cut = len("DockerXコンテナの移行".encode())
        made["cut"] = self.applied("redact", made["cut"], conn=self.owner,
                                   remove_spans=[{"byte_start": 6, "byte_end": 7},
                                                 {"byte_start": second_cut, "byte_end": second_cut + 1}])["revision_id"]
        for tier in VERSIONS:
            self.build(tier=tier)
        self.corrected(made["split"], "de")
        self.corrected(made["split end"], "de", span=2)       # the first span, or the last, is in another segment
        for tier in VERSIONS:
            self.build(APPEND, tier=tier)
        self.corrected(made["stale"], "de")
        self.corrected(made["stale end"], "de", span=2)
        waiting = ("stale", "split", "stale end", "split end")
        snapshot = self.snap({(revision, n) for name, revision in made.items() for n in range(len(texts[name]))})
        # "split" has its corrected span in a second segment, "stale" has it nowhere, and "cut" is three runs.
        recorded = set(made.values())
        self.assertEqual(sorted(sum(end - start for ref, ranges in segment.span_ranges.items() if ref in recorded
                                    for start, end in ranges) for segment in snapshot.segments),
                         [2, sum(map(len, texts.values()))])
        runs = []
        for name, pieces in texts.items():
            ends = list(accumulate(len(piece.encode()) for piece in pieces))
            members = [((made[name], n), start, end) for n, (start, end) in enumerate(pairwise([0, *ends]))]
            for run in (members[:1], members[1:3], members[3:]) if name == "cut" else (members,):
                runs.append(("".join(pieces).encode()[run[0][1]:run[-1][2]].decode(), run, name not in waiting))
        a, b = Phrase("docker コンテナ"), Phrase("dockerコンテナ")
        five = [(made[name], n) for name in ("whole", *waiting, "cut") for n in range(3)]
        docker, wait = {ref for ref in five if ref[1] == 0}, {ref for ref in five if ref[0] in {made[name] for name in waiting}}
        ticket, zebra = ({(made[name], n) for n in range(2)} for name in ("sign", "blank"))
        for predicate, atoms_found, left in (
                (b, {}, wait | {(made["whole"], 0), (made["whole"], 1)}),       # a sign that fits
                (a, {}, wait),                                                  # none has a blank there
                (Phrase("zebra コンテナ"), {}, wait | zebra),
                (Phrase("コンテナの移行"), {}, {ref for ref in five if ref[1]} | wait),      # also after the gap
                (Phrase("の移行redis"), {}, wait),                              # cannot cross the second gap either
                (Phrase("テナの移"), {}, {ref for ref in five if ref[1]} | wait),
                (Phrase("xテナの移"), {}, wait),
                (Phrase("xンテナの移"), {}, wait), (Phrase("dockerコンテx"), {}, wait),     # the fourth character tells
                (Not(b), {}, wait | {(made["whole"], 0), (made["whole"], 1)}),
                (Or((Term("docker"), b)), {Term("docker"): docker}, (wait | {(made["whole"], 1)}) - docker),
                (And((Term("docker"), b)), {Term("docker"): docker}, wait | {(made["whole"], 0)}),
                (Structural("issue", "#42"), {}, wait | ticket), (Structural("issue", "42"), {}, wait),
                (Structural("issue", "#43"), {}, wait), (Not(Structural("issue", "#42")), {}, wait | ticket),
                *((Structural(kind, value), {}, set()) for kind in ("tag", "key", "declared", "referent")
                  for value in ("dockerコンテナ", "#42"))):
            with self.subTest(predicate):
                self.assertEqual(open_spans(runs, predicate, lambda atom: atoms_found.get(atom, set())), left, "the reference")
                if isinstance(atoms(predicate)[0], Structural):
                    result = e2.evaluate(snapshot, e2.compile_plan(predicate, "und", None), self.jobs)
                    said = result.border_spans            # E2 still has to read the corrected span: another matter
                else:
                    result = self.jobs.evaluate(snapshot, lexical.compile_plan(predicate, "und", None))
                    said = {ref for ref, why in result.unevaluated_spans.items() if why == BORDER_REASON}
                self.assertEqual({*said}, left, "the product")

    def test_T145_comparison_identity_and_recorded_reference_at_a_border(self):
        pieces = (("a ticket #42 ", "次へ"), ("a ticket #", "42 is open"))
        recorded, crossing = [self.put("".join(pair), [
            (piece, "en", "Latn") if piece.isascii() else (piece, "ja", "Kana") for piece in pair]) for pair in pieces]
        atom = Structural("issue", "#42")
        refs = {(rev, n) for rev in (recorded, crossing) for n in (0, 1)}
        # The first publication deliberately uses an older comparison identity. The rebuild uses the current one.
        older_identity = [VERSIONS["E1"], regex.__version__, "14.0.0", 4]
        self.assertNotEqual(older_identity, borders.IDENTITY)
        with patch.object(borders, "IDENTITY", older_identity):
            self.build()
        self.build(tier="E2")
        for current in (False, True):
            if current:
                self.build()
                self.build(tier="E2")
            snap = self.snap(refs)
            spans = snap.spans
            for revision, pair in zip((recorded, crossing), pieces, strict=True):
                raw = [piece.encode() for piece in pair]
                cut, end = len(raw[0]), sum(map(len, raw))
                members = [((revision, 0), 0, cut), ((revision, 1), cut, end)]
                hits = {(revision, n): place for n, part in enumerate(raw)
                        for kind, value, place in _IDENTIFIERS(part) if (kind, value) == ("issue", "#42")}
                undecided = open_spans([(b"".join(raw).decode(), members, current)], atom, lambda _: hits)
                self.assertEqual(hits, {(recorded, 0): (9, 12)} if revision == recorded else {})
                self.assertEqual(undecided, ({(revision, 1)} if not current else set())
                                 if revision == recorded else {(crossing, 0), (crossing, 1)})
                snap.spans = tuple(span for span in spans if span.revision == revision)
                with self.subTest(current=current, recorded=revision == recorded):
                    result = e2.evaluate(snap, e2.compile_plan(atom, "und", None), self.jobs)
                    self.assertEqual(result.matches.keys(), hits.keys(), "only recorded reference hits")
                    self.assertEqual({ref: fact["match_range"] for ref, (fact,) in result.matches.items()}, hits)
                    self.assertEqual(result.unevaluated_spans, undecided, "exact reference uncertainty")
                    self.assertEqual(result.border_spans, undecided, "the border explains every undecided reference")
                    with self.only(revision):
                        envelope, body, rendered = self.search(self.owner, query_text=".",
                                                               routes={"structural": ["issue:#42"]})
                    self.assertIsNotNone(body, envelope)
                    self.assertEqual(set(body["groups"]["exact"]), {revision} if hits else set())
                    coverage = body["coverage"]
                    self.assertEqual(coverage["processing"].get("border_note"), BORDER_NOTICE if undecided else None)
                    self.assertEqual(rendered.count(BORDER_NOTICE), bool(undecided))
                    self.assertEqual([(row["reason"], row["spans"]) for row in coverage["execution"]["skipped"]
                                      if row["reason"] == BORDER_REASON], [(BORDER_REASON, len(undecided))] * bool(undecided))
