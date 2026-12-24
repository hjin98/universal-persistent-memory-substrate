"""Version 1 synthetic fixtures for evidence 1.79 §2.1."""
from dataclasses import dataclass
from random import Random

F_ENV_SEED = 164_805
F_ENV_COUNT = 100_000
F_ENV_BYTES = 10 << 30
F_ENV_SMALL_COUNT = 10_000


@dataclass(frozen=True)
class ExpectedSpan:
    text: str
    language: str
    script: str
    terms: tuple[str, ...]


@dataclass(frozen=True)
class Mixed:
    kind: str
    parts: tuple[ExpectedSpan, ...]

    @property
    def text(self):
        return "".join(part.text for part in self.parts)

    @property
    def spans(self):
        start = 0
        out = []
        for part in self.parts:
            end = start + len(part.text.encode("utf-8"))
            out.append((start, end, part.language, part.script))
            start = end
        return tuple(out)


F_MIX = (
    Mixed("note", (ExpectedSpan("请检查 ", "zh", "Hans", ("检查",)),
                   ExpectedSpan("Kubernetes ", "und", "Latn", ("kubernetes",)),
                   ExpectedSpan("网络。", "zh", "Hans", ("网络",)))),
    Mixed("coordination", (ExpectedSpan("请更新 ", "zh", "Hans", ("请更",)),
                           ExpectedSpan("Docker ", "und", "Latn", ("docker",)),
                           ExpectedSpan("文档。", "zh", "Hans", ("文档",)))),
    Mixed("checkpoint", (ExpectedSpan("继续验证 ", "zh", "Hans", ("继续",)),
                         ExpectedSpan("Python ", "und", "Latn", ("python",)),
                         ExpectedSpan("接口。", "zh", "Hani", ("接口。",)))),
)


@dataclass(frozen=True)
class Tagged:
    text: str = "Synthetic embargo source for deferred detection."
    note: str = "Synthetic authored observation from the embargoed source."
    tag: str = "embargo"


F_TAG = Tagged()


def f_env(*, limit=F_ENV_COUNT, seed=F_ENV_SEED, first=0):
    """Yield (ordinal, payload) lazily. The full corpus occupies exactly 10 GiB. A run below full size can
    take ``limit`` records from ordinal ``first`` on; they are the same records as in the full corpus."""
    small_bytes = 512
    big_bytes, remainder = divmod(F_ENV_BYTES - F_ENV_SMALL_COUNT * small_bytes,
                                  F_ENV_COUNT - F_ENV_SMALL_COUNT)
    rng = Random(seed)
    for ordinal in range(first + limit):
        topic = rng.choice(("alpha", "bravo", "charlie", "delta"))
        prefix = f"# Topic {topic}\nFixture {ordinal} checks src/{topic}.py and issue #{ordinal + 1}.\n"
        prefix += rng.choice([entry.text for entry in F_MIX]) + "\n"
        size = small_bytes if ordinal < F_ENV_SMALL_COUNT else (
            big_bytes + (ordinal - F_ENV_SMALL_COUNT < remainder))
        if ordinal < first:
            continue
        raw = prefix.encode()
        yield ordinal, raw + b" " * (size - len(raw))
