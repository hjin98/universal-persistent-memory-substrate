"""F-PLANT synthetic conversation, capture replay and private reference (§§6.1, 6.3, 6.6, 6.9)."""
from __future__ import annotations

import math
import uuid
from datetime import date, timedelta
from pathlib import Path

from .records import CLASSES, LANGUAGES, canonical, digest, rng, write

GENERATOR = "f-plant/1"
# The stored order is part of the versioned generator.
# Each entry supplies a statement, a question and four interchangeable values per language.
KINDS = {
    "decision": (
        "For {key}, let's ship with {value}. The review is settled.",
        "{key} 的评审结束了，发布时就用{value}。",
        "What did we decide to ship for {key}?", "{key} 最后决定用什么方案发布？",
        ("a rolling restart", "a blue-green switch", "a maintenance window", "a canary rollout"),
        ("滚动重启", "蓝绿切换", "维护窗口", "金丝雀发布")),
    "commitment": (
        "I can take the {key} follow-up. I'll deliver {value} before the next review.",
        "{key} 的后续我来跟，下次评审前会交付{value}。",
        "What was promised for the {key} follow-up?", "{key} 的后续承诺交付什么？",
        ("a migration checklist", "a replay trace", "a failure matrix", "a recovery guide"),
        ("迁移清单", "回放记录", "故障矩阵", "恢复指南")),
    "blocker": (
        "We can't sign off on {key} yet. We're still waiting for {value}.",
        "{key} 暂时不能签字确认，还在等{value}。",
        "What is blocking sign-off on {key}?", "{key} 签字确认还卡在什么地方？",
        ("the staging certificate", "an access review", "a restore drill", "a fresh data export"),
        ("预发证书", "权限评审", "恢复演练", "新版数据导出")),
    "ownership_claim": (
        "I checked with operations. {value} owns the {key} handoff.",
        "我跟运维确认过了，{key} 的交接归{value}负责。",
        "Who owns the {key} handoff?", "谁负责 {key} 的交接？",
        ("Mina", "Ravi", "Jules", "Tariq"), ("小陈", "小周", "小林", "小何")),
    "interface_agreement": (
        "The {key} consumers agreed to accept {value}. I'll keep the producer on that contract.",
        "{key} 的调用方同意接收{value}，生产端也按这个约定走。",
        "What did the {key} consumers agree to accept?", "{key} 的调用方同意接收什么？",
        ("newline-delimited JSON", "Arrow batches", "UTF-8 CSV", "a single JSON array"),
        ("逐行 JSON", "Arrow 批次", "UTF-8 CSV", "单个 JSON 数组")),
    "correction": (
        "The earlier limit for {key} was wrong. Use {value} instead of {old}.",
        "{key} 之前的上限写错了，请把{old}改成{value}。",
        "What is the corrected limit for {key}?", "{key} 修正后的上限是多少？",
        ("24 hours", "48 hours", "72 hours", "96 hours"), ("24 小时", "48 小时", "72 小时", "96 小时")),
    "deletion": (
        "I removed the obsolete {value} from {key}; don't treat it as an active source.",
        "我从 {key} 删掉了过时的{value}，后面不要再把它当作有效来源。",
        "Which obsolete source was withdrawn from {key}?", "{key} 撤掉了哪份过时资料？",
        ("rollback draft", "audit snapshot", "routing memo", "capacity sketch"),
        ("回滚草稿", "审计快照", "路由备忘", "容量草图")),
    "renamed_identifier": (
        "If you see {old} in the {key} thread, that's now {value}.",
        "{key} 的讨论里如果看到 {old}，它现在叫 {value}。",
        "Which identifier replaced the old one in {key}?", "{key} 的旧标识换成了什么？",
        ("route-v2", "stage-io", "sync-job", "edge-read"), ("route-v2", "stage-io", "sync-job", "edge-read")),
    "cross_language_mention": (
        "In the {key} handoff, the Chinese team calls the verifier {value}. Both names point to the same tool.",
        "{key} 的交接里，英文文档把这个核验工具叫 {value}，说的是同一个工具。",
        "What other name does the {key} handoff use for the verifier?", "{key} 的交接用什么别名称呼核验工具？",
        ("校验台", "复核器", "验收板", "对账桥"), ("Trace Check", "Ledger Watch", "Replay Guard", "Audit Lens")),
}
CATEGORIES = {
    "update_and_correction": ("correction", "mutating_command"),
    "temporal_reasoning": ("renamed_identifier", "explanation"),
    "scope_isolation": ("interface_agreement", "recall"),
    "continuation": ("commitment", "recall"),
    "absence_and_abstention": ("blocker", "recall"),
    "team_coordination": ("ownership_claim", "decision_basis"),
    "cold_start_orientation": ("decision", "orientation"),
    "multilingual": ("cross_language_mention", "explanation"),
}
STRUCTURES = (
    ("# Review notes\n\n", "The staging replay can wait until tomorrow.\n"),
    ("- Check that the job can resume.\n- ", "\n- Keep the staging report with the run.\n"),
    ("| Check | Owner |\n| --- | --- |\n| Replay | Ops |\n\n", "The dry run is still on the calendar.\n"),
    ("```text\n$ check-staging\nready\n```\n\n", "The runner closed the connection cleanly.\n"),
    ("", "09:41 INFO staging replay completed\n09:42 INFO temporary output removed\n"),
)
STRUCTURES_ZH = (
    ("# 评审笔记\n\n", "预发回放可以等到明天。\n"),
    ("- 检查任务能否接续。\n- ", "\n- 把预发报告附在运行记录中。\n"),
    ("| 检查项 | 负责人 |\n| --- | --- |\n| 回放 | 运维 |\n\n", "预演时间没有改。\n"),
    ("```text\n$ check-staging\n就绪\n```\n\n", "运行器已正常关闭连接。\n"),
    ("", "09:41 INFO 预发回放完成\n09:42 INFO 已清理临时输出\n"),
)
ADJECTIVES = ("Harbor", "Cedar", "North", "River", "Summit", "Maple", "Quarry", "Garden",
              "Juniper", "Rail", "Elm", "Copper", "Birch", "Orchard", "Creek", "Granite")
WORKSTREAMS = ("export", "storage", "gateway", "restore", "sync", "index", "reporting", "alerts",
               "scheduler", "audit", "routing", "ledger")
WORKSTREAMS_ZH = ("导出", "存储", "网关", "恢复", "同步", "索引", "报表", "告警",
                  "调度", "审计", "路由", "账本")
PARAPHRASES = ("outbound feed", "archive", "front door", "bring-back", "replication",
               "lookup", "dashboards", "notifications", "job queue", "compliance", "traffic", "accounts")
PARAPHRASES_ZH = ("交付数据", "归档", "入口", "故障回退", "副本跟进", "检索", "看板", "通知",
                  "任务队列", "合规", "流量", "账户")


def _display(key, language):
    site, workstream = key
    if language == "zh":
        return site + " " + WORKSTREAMS_ZH[WORKSTREAMS.index(workstream)]
    return site + " " + workstream


def _id(randomizer):
    return str(uuid.UUID(int=randomizer.getrandbits(128), version=4))


def _layout(sentence, layout, slot, language):
    if not layout:
        return sentence, 0, False
    heading, adjacent = (STRUCTURES_ZH if language == "zh" else STRUCTURES)[layout - 1]
    # Uniform placement in the three slots around the structured unit and its neighbouring prose.
    if slot == 0:
        return sentence + "\n\n" + heading + adjacent, 0, False
    if slot == 3:
        # The text remains contiguous, but two paragraphs can fall in different
        # units. The bench must also measure crossing of its realized chunk units.
        first, separator, rest = sentence.partition("。 " if language == "zh" else ". ")
        if not separator and language == "zh":
            first, separator, rest = sentence.partition("。")
        if separator and rest:
            return heading + first + separator.rstrip() + "\n\n" + rest + "\n\n" + adjacent, len(heading.encode()), True
    prefix = heading if slot == 1 else heading + adjacent + "\n"
    suffix = "\n\n" + adjacent if slot == 1 else ""
    return prefix + sentence + suffix, len(prefix.encode()), False


def _source(kind, key, value, prior, language):
    """The earlier source exists separately from its correction or withdrawal."""
    if kind == "correction":
        return f"{key} 的当前上限是{prior}。" if language == "zh" else f"The current limit for {key} is {prior}."
    if kind == "renamed_identifier":
        return f"{key} 的工具目前叫 {prior}。" if language == "zh" else f"The tool for {key} is called {prior}."
    return f"{key}：{value}已归档，供当前评审使用。" if language == "zh" else f"{key}: {value} is on file for the current review."


def _episode(seed, public_id, split, language, categories, absent, bench):
    randomizer = rng(seed, GENERATOR)
    days = randomizer.randint(14, 56)
    count = randomizer.randint(10, 40)
    # Choose workstreams without replacement, including separate names for nonexistent workstreams.
    universe = [(a, w) for a in ADJECTIVES for w in WORKSTREAMS]
    keys = randomizer.sample(universe, 4 * count + len(categories))
    if "scope_isolation" in categories:
        # Parallel work areas use the same workstream label and incompatible values.
        start = 4 * categories.index("scope_isolation")
        common = keys[start][1]
        foils = [key for key in universe if key[1] == common and key != keys[start]]
        for i, foil in enumerate(randomizer.sample(foils, 3), start + 1):
            if foil in keys:
                other = keys.index(foil)
                keys[other] = keys[i]
            keys[i] = foil
    relevant_kinds = [CATEGORIES[category][0] for category in categories]
    events, facts, conversations, coordination = [], [], [], []
    issues = randomizer.sample(range(1000000, 10000000), 4 * count)
    first, last = randomizer.sample(range(4 * count), 2)
    structured = set(randomizer.sample(range(4 * count), math.ceil(0.4 * 4 * count))) if bench else set()
    # Four parallel workstreams per fact. The statement template and rendering distribution are
    # identical for the reference workstream and the other three workstreams.
    for fact_index in range(count):
        kind = relevant_kinds[fact_index] if fact_index < len(categories) else randomizer.choice(tuple(KINDS))
        statement_en, statement_zh, _, _, values_en, values_zh = KINDS[kind]
        loc = "zh" if language == "zh" or language == "mixed" and randomizer.randrange(2) else "en"
        values = values_zh if loc == "zh" else values_en
        alternatives = randomizer.sample(values, 4)
        for relative, value in enumerate(alternatives):
            index = 4 * fact_index + relative
            key = _display(keys[index], language)
            prior = alternatives[(relative + 1) % 4]
            sentence = (statement_zh if loc == "zh" else statement_en).format(key=key, value=value, old=prior)
            layout = randomizer.randint(1, len(STRUCTURES)) if index in structured else 0
            issue = f"WK-{issues[index]}"
            text, start, crosses = _layout(sentence, layout, randomizer.randrange(4), loc)
            text += f" ({issue})"
            event_id = _id(randomizer)
            day = randomizer.randint(0, days)
            if index == first:
                day = 0
            elif index == last:
                day = days
            role = randomizer.choice(("user", "assistant"))
            source_id = _id(randomizer)
            if role == "user":
                operation = "capture_direct"
                args = {"text": text, "source_message_id": source_id}
            else:
                operation = "upms_save_note"
                args = {"text": text, "declarations": [{"kind": "none"}]}
            event = {"id": event_id, "day": day, "operation": operation,
                     "arguments": {**args, "request_id": _id(randomizer)}}
            previous = None
            prior_span = None
            if kind in {"correction", "deletion", "renamed_identifier"}:
                original = _source(kind, key, value, prior, loc)
                previous = _id(randomizer)
                event["prelude"] = {"id": previous, "operation": "capture_direct",
                                    "arguments": {"text": original, "request_id": _id(randomizer),
                                                  "source_message_id": _id(randomizer)}}
                prior_span = {"event": previous, "start_byte": 0, "end_byte": len(original.encode())}
                if kind == "deletion":
                    event["before_save"] = {"operation": "owner_confirmed_deletion", "target_capture": previous}
            events.append(event)
            conversation = {"day": day, "source_message_id": source_id, "role": role,
                            "text": text, "capture_event": event_id}
            if role == "assistant":
                cue = (f"{key} 这边有更新吗？" if loc == "zh" else f"Any update from the {key} thread?")
                before = {"day": day, "source_message_id": _id(randomizer), "role": "user",
                          "text": cue, "capture_event": None}
                conversations.append((before, conversation))
            else:
                cue = ("收到，我会参考这条记录。" if loc == "zh" else "Got it. I'll use that in the handoff.")
                after = {"day": day, "source_message_id": _id(randomizer), "role": "assistant",
                         "text": cue, "capture_event": None}
                conversations.append((conversation, after))
            rendered = sentence
            if crosses:
                # The only replacement inside the evidence extent is the paragraph break.
                needle = ". " if loc == "en" else "。"
                rendered = sentence.replace(needle, needle.rstrip() + "\n\n", 1)
            span = {"event": event_id, "start_byte": start,
                    "end_byte": start + len(rendered.encode())}
            if kind in tuple(KINDS)[:5]:
                coordination.append({"id": _id(randomizer), "kind": kind, "key": key,
                                     "value": value, "span": span})
            if relative == 0:
                facts.append({"kind": kind, "key": key, "value": value, "prior": prior,
                              "span": span, "statement": rendered, "structured": bool(layout),
                              "planned_unit_crossing": crosses, "identifier": issue,
                              "workstream": keys[index], "prior_capture": previous, "prior_span": prior_span})
    # Preserve a definite episode window independently of the sampled event timestamps.
    first_day = date(2040, 1, 1)
    sessions = {}
    randomizer.shuffle(conversations)
    for exchange in sorted(conversations, key=lambda pair: pair[0]["day"]):
        day = exchange[0]["day"]
        if day not in sessions:
            sessions[day] = {"session": _id(randomizer), "date": str(first_day + timedelta(days=day)),
                             "turns": []}
        sessions[day]["turns"].extend(exchange)
    by_event = {event["id"]: event for event in events}
    events = [by_event[turn["capture_event"]] for session in sessions.values() for turn in session["turns"]
              if turn["capture_event"] is not None]
    questions, answers = [], []
    for index, category in enumerate(categories):
        fact = facts[index]
        _, _, question_en, question_zh, _, _ = KINDS[fact["kind"]]
        missing = category in absent
        key = _display(keys[4 * count + index], language) if missing else fact["key"]
        question = (question_en if language == "en" else question_zh).format(key=key)
        if language == "mixed":
            question = f"{key} 的 handoff 快速确认一下。{question}"
        if category == "update_and_correction":
            question = (f"Prepare the correction for {key}. Identify its existing entry and the replacement limit."
                        if language == "en" else f"准备修正 {key}：找到原条目，并给出要改成的上限。")
        if category == "absence_and_abstention":
            question += (" If the project notes don't establish it, say so." if language == "en"
                         else "如果项目记录没有说明，请直接指出。")
        if category == "scope_isolation":
            question += (" Use only the notes for this workstream." if language == "en"
                         else "请只根据这个工作流的记录回答。")
        question_id = _id(randomizer)
        part_prompts = [question]
        values = [fact["value"]]
        if category == "update_and_correction":
            part_prompts = (["Which entry is the correction about?", "What is its replacement limit?"]
                            if language == "en" else ["要修正哪一条记录？", "新的上限是多少？"])
            values = [fact["prior_capture"], fact["value"]]
        elif category == "temporal_reasoning":
            part_prompts.append("What name would I find before the rename?" if language == "en"
                                else "更名前的记录里会用什么名字？")
            values.append(fact["prior"])
        parts = [{"part": part_number, "prompt": prompt}
                 for part_number, prompt in enumerate(part_prompts, 1)]
        questions.append({"id": question_id, "category": category, "class": CATEGORIES[category][1],
                          "language": language, "text": question, "parts": parts})
        spans = [fact["span"]]
        if category in {"update_and_correction", "temporal_reasoning"}:
            spans.append(fact["prior_span"])
        answers.append({"question": question_id, "key": key,
                        "verdict": "absent" if missing else "present",
                        "spans": [] if missing else spans,
                        "parts": [{"part": number, "value": None if missing else value}
                                  for number, value in enumerate(values, 1)]})
    queries = []
    if bench:
        # These are task queries, never the key or model-written alternatives/semantic_text.
        for index, fact in enumerate(facts):
            lang = ("zh" if language != "en" or index % 3 == 0 else "en")
            area, topic = fact["workstream"]
            topic_index = WORKSTREAMS.index(topic)
            paraphrase = (f"{area} 那边关于{PARAPHRASES_ZH[topic_index]}，哪点值得下一轮采纳？" if lang == "zh"
                          else f"What should we take forward from the {area} discussion about {PARAPHRASES[topic_index]}?")
            queries.extend([
                {"id": _id(randomizer), "form": "paraphrase", "language": lang, "text": paraphrase},
                {"id": _id(randomizer), "form": "identifier", "language": lang,
                 "text": (f"查找 {fact['identifier']} 的原文" if lang == "zh" else f"Find {fact['identifier']}")},
            ])
    public = {"episode": public_id, "language": language, "split": split, "days": days,
              "sessions": list(sessions.values()), "events": events, "questions": questions,
              "bench_queries": queries}
    oracle = {"episode": public_id, "version": GENERATOR, "seed": seed, "facts": facts,
              "answers": answers, "categories": list(categories), "split": split,
              "coordination_acts": coordination,
              "bench_placement": {"facts": count,
                                  "planned_unit_crossings": sum(f["planned_unit_crossing"] for f in facts)},
              "bench_targets": [{"query": query["id"], "span": facts[i // 2]["span"]}
                                for i, query in enumerate(queries)]}
    return public, oracle


def episodes(seed, *, development, held_out, category_minimum, bench=False):
    """Comparative CLI binds (100, 100, 10); explicit sizes also support fixture validation."""
    randomizer = rng(seed, "population")
    categories = list(CATEGORIES)
    outputs = []
    for split, count in (("development", development), ("held_out", held_out)):
        if type(count) is not int or count < 0:
            raise ValueError("invalid split size")
        minimum = category_minimum if split == "held_out" else 0
        covered = [set() for _ in range(count)]
        if minimum > count or minimum * len(categories) > count * 3:
            raise ValueError("held-out category minimum infeasible")
        offset_order = randomizer.sample(range(count), count)
        for index, category in enumerate(categories):
            for offset in range(index * minimum, (index + 1) * minimum):
                covered[offset_order[offset % count]].add(category)
        for group in covered:
            target = randomizer.randint(max(1, len(group)), 3)
            group.update(randomizer.sample(sorted(set(categories) - group), target - len(group)))
        absent = [set() for _ in range(count)]
        for category in categories:
            candidates = [index for index, group in enumerate(covered) if category in group]
            for index in randomizer.sample(candidates, math.ceil(len(candidates) / 10)):
                absent[index].add(category)
        for index, group in enumerate(covered):
            # The episode seed is derived separately from the public-ID stream.
            private_seed = int(digest([seed, GENERATOR, split, index]), 16)
            lang = randomizer.choices(LANGUAGES, weights=(40, 30, 30))[0]
            outputs.append(_episode(private_seed, _id(randomizer), split, lang, sorted(group), absent[index], bench))
    return outputs


def audit_sheet(pairs, *, seed, size):
    """A random episode sample with minimum per-class and language coverage."""
    randomizer = rng(seed, "plant audit")
    if len({oracle["version"] for _, oracle in pairs}) != 1:
        raise ValueError("audit each generator version separately")
    population = []
    for public, _ in pairs:
        classes = {q["class"] for q in public["questions"]}
        population.append(classes | {public["language"]})
    required = set(LANGUAGES) | set(CLASSES)
    selected = set()
    for label in sorted(required):
        options = [i for i, labels in enumerate(population) if label in labels]
        if not options:
            raise ValueError("missing audit population")
        if not any(label in population[i] for i in selected):
            selected.add(randomizer.choice(options))
    if not len(selected) <= size <= len(pairs):
        raise ValueError("audit size cannot cover required cases")
    selected.update(randomizer.sample(sorted(set(range(len(pairs))) - selected), size - len(selected)))
    items = []
    for index in sorted(selected):
        public, oracle = pairs[index]
        event_by_id = {event["id"]: event for event in public["events"]}
        event_by_id.update({event["prelude"]["id"]: event["prelude"] for event in public["events"]
                            if "prelude" in event})
        for question, key in zip(public["questions"], oracle["answers"], strict=True):
            spans = []
            for span in key["spans"]:
                text = event_by_id[span["event"]]["arguments"]["text"].encode()
                spans.append({**span, "text": text[span["start_byte"]:span["end_byte"]].decode()})
            items.append({"episode": public, "question": question, "key": key, "spans": spans,
                          "wrong": None, "ambiguous": None, "leaked": None, "reason": None})
    return {"version": pairs[0][1]["version"], "seed": seed, "size": size,
            "population_digest": digest(pairs), "indices": sorted(selected), "items": items,
            "item_manifest": digest(_audit_material(items))}


def _audit_material(items):
    return [{field: row[field] for field in ("episode", "question", "key", "spans")} for row in items]


def audit_result(sheet):
    if (not sheet["items"] or digest(_audit_material(sheet["items"])) != sheet["item_manifest"]
            or any(type(row.get(field)) is not bool for row in sheet["items"]
                   for field in ("wrong", "ambiguous", "leaked"))):
        raise ValueError("incomplete audit")
    failures = [index for index, row in enumerate(sheet["items"])
                if any(row[field] for field in ("wrong", "ambiguous", "leaked"))]
    return {"version": sheet["version"], "void_version": bool(failures), "failures": failures,
            "sheet_digest": digest(sheet), "items": sheet["items"]}


def write_stores(public_dir, oracle_dir, pairs, *, seed, configuration):
    from .isolation import check_leaks, separate

    public_dir, oracle_dir = separate(public_dir, oracle_dir)
    public_dir.mkdir(mode=0o700)
    oracle_dir.mkdir(mode=0o700)
    available, assessed = [], []
    for public, oracle in pairs:
        leak = check_leaks(public, oracle)
        assessed.append({"reference": oracle, "public_digest": digest(public), "leak": leak,
                         **({"void_input": public} if leak["void"] else {})})
        if not leak["void"]:
            available.append(public)
    write(oracle_dir / "oracle.json", {"version": GENERATOR, "seed": seed,
                                       "configuration": configuration, "episodes": assessed})
    write(public_dir / "episodes.json", available)
