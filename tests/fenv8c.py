"""F-ENV's seeded generator (evidence 1.79 §2.1), copied unchanged from ``tests/fretrieval.py`` at
``80796a4`` (branch upms-increment-16c8b, Sol) so that 16c-8c does not edit that file. Keep the
two in step: same seed, sizes and text."""
from random import Random

F_ENV_SEED = 164_805
F_ENV_COUNT = 100_000
F_ENV_BYTES = 10 << 30
F_ENV_SMALL_COUNT = 10_000
F_MIX_TEXTS = ("请检查 Kubernetes 网络。", "请更新 Docker 文档。", "继续验证 Python 接口。")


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
        prefix += rng.choice(F_MIX_TEXTS) + "\n"
        size = small_bytes if ordinal < F_ENV_SMALL_COUNT else (
            big_bytes + (ordinal - F_ENV_SMALL_COUNT < remainder))
        if ordinal < first:
            continue
        raw = prefix.encode()
        yield ordinal, raw + b" " * (size - len(raw))
