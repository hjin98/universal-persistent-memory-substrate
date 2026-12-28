"""Pinned local E5 transformation and the two D4 §9.7 embedding versions."""
from __future__ import annotations

import hashlib
import os
from dataclasses import asdict, dataclass
from functools import cached_property
from pathlib import Path
from threading import Event, Lock, Thread
import time

import regex

from . import canonical
from .errors import UpmsError
from .instance_layout import TOKENIZER_SHA256

MODEL_REVISION = "614241f622f53c4eeff9890bdc4f31cfecc418b3"
MODEL_SHA256 = "ca456c06b3a9505ddfd9131408916dd79290368331e7d76bb621f1cba6bc8665"
PROCESSOR = f"upms.e5@{MODEL_SHA256}"
# The pilot has no accepted bindings for restriction tags on model inputs.
SATISFIED_TAGS = frozenset()
DIMENSIONS = 384
MODEL_LIMIT = 512
LABEL_THRESHOLD = 0.85
FOREGROUND_SECONDS = 1.0
_LEADING_WHITE = regex.compile(r"\p{White_Space}*+")
_TRAILING_WHITE = regex.compile(r"\p{White_Space}*+", regex.REVERSE)


@dataclass(frozen=True)
class Version:
    number: int
    chunker: str
    target: int
    maximum: int
    overlap: int
    passage_prefix: str
    header: str
    header_maximum: int
    renderings: bool
    model_revision: str = MODEL_REVISION
    model_hash: str = MODEL_SHA256
    tokenizer_hash: str = TOKENIZER_SHA256
    numeric: str = "float32"
    query_prefix: str = "query: "
    pooling: str = "p7_masked_mean_l2"
    text_basis: str = "source"

    @cached_property
    def identity(self):
        fields = asdict(self)
        if self.text_basis == "source":
            del fields["text_basis"]
        return f"e5-{self.number}-" + hashlib.sha256(canonical.dumps(
            {**fields, "checkpoint_reference_lists": "omitted"})).hexdigest()

    def body_bounds(self, text, start, end):
        if self.text_basis == "body" and start < end:
            if text[start].isspace():
                start = _LEADING_WHITE.match(text, start, end).end()
            if start < end and text[end - 1].isspace():
                end = _TRAILING_WHITE.match(text, start, end).start()
        return start, end

    def body(self, text):
        start, end = self.body_bounds(text, 0, len(text))
        return text[start:end]


VERSIONS = {
    1: Version(1, "span_windows", 256, 256, 32, "query: ", "none", 0, False),
    2: Version(2, "structural_regions_uax29_18", 200, 256, 32, "passage: ", "channel_heading_path", 48, True,
               text_basis="body"),
}
SERVED = VERSIONS[1]
# The version each tenant's instance serves under its retrieval configuration (D4 §9.7 item 6),
# registered by upmsd at start; readers that know only the tenant use it (F-I11A-01).
_SERVED_BY_TENANT: dict = {}


def serve(tenant, version):
    _SERVED_BY_TENANT[tenant] = version


def served(tenant):
    return _SERVED_BY_TENANT.get(tenant, SERVED)


def _verified(directory, name, expected):
    # Pass the verified bytes themselves to the parser, so a replaced path
    # cannot change the file between verification and loading.
    with (Path(directory) / name).open("rb") as source:
        data = source.read((512 << 20) + 1)
    if hashlib.sha256(data).hexdigest() != expected:
        raise UpmsError("payload_unavailable", reason="embedding_digest")
    return data


def _tokenizer(directory):
    """Use the same pinned tokenizer for admission without starting inference."""
    try:
        from tokenizers import Tokenizer

        tokenizer = _verified(directory, "tokenizer.json", TOKENIZER_SHA256)
        codec = Tokenizer.from_str(tokenizer.decode("utf-8"))
        codec.no_truncation()
        codec.no_padding()
        # The pinned Unigram model keeps a native cache of input pieces (default 10,000), which
        # would retain request text past its request (F-A16C8R-01). Capacity 0 stores nothing; the
        # output is unchanged. Done before the model is shared, so no request races it.
        codec.model._resize_cache(0)
        codec.model._clear_cache()
        return codec
    except UpmsError:
        raise
    except Exception:
        raise UpmsError("payload_unavailable", reason="embedding_model") from None


class Model:
    def __init__(self, directory):
        os.environ["ORT_DISABLE_TELEMETRY"] = "1"
        os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
        try:
            model = _verified(directory, "model.onnx", MODEL_SHA256)
            self.tokenizer = _tokenizer(directory)
            import onnxruntime as ort

            ort.disable_telemetry_events()
            options = ort.SessionOptions()
            options.intra_op_num_threads = 1
            options.inter_op_num_threads = 1
            options.log_severity_level = 4
            self.session = ort.InferenceSession(model, options, providers=["CPUExecutionProvider"])
            self.inputs = {item.name for item in self.session.get_inputs()}
            self.run_options = ort.RunOptions
        except UpmsError:
            raise
        except Exception:
            # Native exceptions can carry paths or input diagnostics.
            raise UpmsError("payload_unavailable", reason="embedding_model") from None

    def count(self, text):
        return len(self.tokenizer.encode(text, add_special_tokens=False).ids)

    def offsets(self, text):
        return self.tokenizer.encode(text, add_special_tokens=False).offsets

    def embed(self, text, *, options=None):
        import numpy as np

        try:
            encoded = self.tokenizer.encode(text)
            if len(encoded.ids) > MODEL_LIMIT:
                raise UpmsError("payload_unavailable", reason="embedding_input_too_long")
            ids = np.asarray([encoded.ids], dtype=np.int64)
            mask = np.asarray([encoded.attention_mask], dtype=np.int64)
            feeds = {"input_ids": ids, "attention_mask": mask}
            if "token_type_ids" in self.inputs:
                feeds["token_type_ids"] = np.zeros_like(ids)
            hidden = self.session.run(None, feeds, options)[0]
            mean = (hidden * mask[..., None]).sum(1) / mask.sum(1, keepdims=True)
            vector = (mean / np.linalg.norm(mean, axis=1, keepdims=True))[0].astype("<f4")
            if vector.shape != (DIMENSIONS,) or not np.isfinite(vector).all():
                raise ValueError("invalid embedding")
            return vector
        except UpmsError:
            raise
        except Exception:
            raise UpmsError("payload_unavailable", reason="embedding_inference") from None

    def query(self, text, version=SERVED, *, options=None):
        return self.embed(version.query_prefix + text, options=options)

    def passage_input(self, text, channel, headings, version):
        header = make_header(self, channel, headings, version.header_maximum) + "\n" if version.header_maximum else ""
        return version.passage_prefix + header + version.body(text)

    def passage(self, text, channel, headings, version):
        return self.embed(self.passage_input(text, channel, headings, version))


def make_header(tokenizer, channel, headings, maximum):
    parts = [heading.text for heading in headings]
    while parts:
        result = channel + " | " + " > ".join(parts)
        if tokenizer.count(result) <= maximum:
            return result
        if len(parts) == 1:
            # Keep the deepest heading's rightmost suffix when it alone is long.
            offsets = tokenizer.offsets(parts[0])
            for start, _ in offsets[max(0, len(offsets) - maximum):]:
                result = channel + " | " + parts[0][start:]
                if tokenizer.count(result) <= maximum:
                    return result
        parts.pop(0)
    return channel


class LocalModel:
    """A configured model is loaded lazily once per process."""
    def __init__(self, directory):
        self.directory = directory
        self.model = None
        self.lock = Lock()

    def count(self, text):
        if self.directory is None:
            raise UpmsError("processor_ineligible")
        if self.model is not None:
            return self.model.count(text)
        return len(_tokenizer(self.directory).encode(text, add_special_tokens=False).ids)

    def get(self):
        if self.directory is None:
            raise UpmsError("processor_ineligible")
        with self.lock:
            if self.model is None:
                self.model = Model(self.directory)
            return self.model


def policy(conn, tenant, scope):
    """Return the policy revision only where the exact local processor is eligible."""
    row = conn.execute(
        "SELECT c.revision_no FROM canonical.scope s JOIN canonical.scope_config c"
        " ON (s.tenant_id, s.scope_id, s.config_revision) = (c.tenant_id, c.scope_id, c.revision_no)"
        " WHERE s.tenant_id = %s AND s.scope_id = %s AND s.containment IS NULL"
        " AND c.eligible_processors ? %s", (tenant, scope, PROCESSOR)).fetchone()
    return row[0] if row else None


def allowed_since(conn, tenant, scope):
    """Since when the scope has allowed the processor without a break. A restore's review ends a containment."""
    return conn.execute(
        "SELECT min(c.committed_at) FROM canonical.scope_config c WHERE c.tenant_id = %s AND c.scope_id = %s"
        " AND c.revision_no >= coalesce((SELECT max(o.revision_no + (NOT o.eligible_processors ? %s)::int)"
        " FROM canonical.scope_config o WHERE o.tenant_id = c.tenant_id AND o.scope_id = c.scope_id"
        " AND (o.restore_ref IS NOT NULL OR NOT o.eligible_processors ? %s)), 0)",
        (tenant, scope, PROCESSOR, PROCESSOR)).fetchone()[0]


def request_vector(local_model, processing, label, version=None, remaining=None):
    """Admit a request outside the committer and cancel native inference at the deadline: the
    foreground limit, or less when the caller's own deadline leaves less (``remaining`` seconds)."""
    model = local_model.get()  # Daemon startup has already loaded the model.
    options = model.run_options()
    done = Event()
    result = []
    processing.enter("ordinary")
    started = time.monotonic()

    def infer():
        try:
            result.append(model.query(label, options=options) if version is None
                          else model.query(label, version, options=options))
        except Exception as error:
            result.append(UpmsError(error.code, **error.fields) if isinstance(error, UpmsError)
                          else UpmsError("payload_unavailable", reason="embedding_inference"))
        finally:
            processing.leave("ordinary", time.monotonic() - started)
            done.set()

    thread = Thread(target=infer, daemon=True)
    try:
        thread.start()
    except RuntimeError:
        processing.leave("ordinary", time.monotonic() - started)
        raise UpmsError("processing_deferred", reason="worker_saturated") from None
    limit = FOREGROUND_SECONDS if remaining is None else max(0.0, min(FOREGROUND_SECONDS, remaining))
    if not done.wait(limit):
        options.terminate = True
        raise UpmsError("processing_deferred", reason="embedding_timeout")
    if isinstance(result[0], UpmsError):
        raise result[0]
    return result[0]


class Labels:
    """Invocation-local label embeddings, discarded with the comparison."""
    def __init__(self, model):
        self.model = model
        self.vectors = {}

    def vector(self, text):
        if text not in self.vectors:
            self.vectors[text] = self.model.get().query(text)
        return self.vectors[text]

    def score(self, left, right):
        return float(self.vector(left) @ self.vector(right))
