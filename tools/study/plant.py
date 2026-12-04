"""F-PLANT synthetic conversation, capture replay and private reference (§§6.1, 6.3, 6.6, 6.9)."""
from __future__ import annotations

import math
import uuid
from datetime import date, timedelta
from pathlib import Path

from .records import CLASSES, LANGUAGES, canonical, digest, rng, write

GENERATOR = "f-plant/2"

# Four mutually exclusive values for each thread, in English and Chinese.
KINDS = {
    'decision': (('a rolling restart', 'a blue-green switch', 'a maintenance window', 'a canary rollout'),
        ('滚动重启', '蓝绿切换', '维护窗口', '金丝雀发布')),
    'commitment': (('a migration checklist', 'a replay trace', 'a failure matrix', 'a recovery guide'),
        ('迁移清单', '回放记录', '故障矩阵', '恢复指南')),
    'blocker': (('the staging certificate', 'an access review', 'a restore drill', 'a fresh data export'),
        ('预发证书', '权限评审', '恢复演练', '新版数据导出')),
    'ownership_claim': (('Mina', 'Ravi', 'Jules', 'Tariq'),
        ('小陈', '小周', '小林', '小何')),
    'interface_agreement': (('newline-delimited JSON', 'Arrow batches', 'UTF-8 CSV', 'a single JSON array'),
        ('逐行 JSON', 'Arrow 批次', 'UTF-8 CSV', '单个 JSON 数组')),
    'correction': (('24 hours', '48 hours', '72 hours', '96 hours'),
        ('24 小时', '48 小时', '72 小时', '96 小时')),
    'deletion': (('rollback draft', 'audit snapshot', 'routing memo', 'capacity sketch'),
        ('回滚草稿', '审计快照', '路由备忘', '容量草图')),
    'renamed_identifier': (('route-v2', 'stage-io', 'sync-job', 'edge-read'),
        ('route-v2', 'stage-io', 'sync-job', 'edge-read')),
    'cross_language_mention': (('校验台', '复核器', '验收板', '对账桥'),
        ('Trace Check', 'Ledger Watch', 'Replay Guard', 'Audit Lens')),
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
        return sentence, 0, sentence, False
    heading, adjacent = (STRUCTURES_ZH if language == "zh" else STRUCTURES)[layout - 1]
    # Uniform placement in the three slots around the structured unit and its neighbouring prose.
    if slot == 0:
        return sentence + "\n\n" + heading + adjacent, 0, sentence, False
    if slot == 3:
        # The text remains contiguous, but two paragraphs can fall in different
        # units. The bench must also measure crossing of its realized chunk units.
        first, separator, rest = sentence.partition("。 " if language == "zh" else ". ")
        if not separator and language == "zh":
            first, separator, rest = sentence.partition("。")
        if separator and rest:
            rendered = first + separator.rstrip() + "\n\n" + rest
            return heading + rendered + "\n\n" + adjacent, len(heading.encode()), rendered, True
    prefix = heading if slot == 1 else heading + adjacent + "\n"
    suffix = "\n\n" + adjacent if slot == 1 else ""
    return prefix + sentence + suffix, len(prefix.encode()), sentence, False


AREA_DESCRIPTIONS = (
    ("quayside", "码头边"), ("conifer", "雪松林"), ("upper campus", "靠北园区"),
    ("waterside", "沿江点位"), ("hilltop", "峰顶站点"), ("syrup grove", "枫糖林"),
    ("stone pit", "采石场"), ("greenhouse", "温室组"), ("evergreen lot", "常青灌丛"),
    ("train yard", "列车场"), ("shade tree", "榆荫区"), ("wire mill", "线材厂"),
    ("white bark", "白树皮组"), ("fruit rows", "果树地"), ("brookside", "小溪旁"),
    ("igneous lab", "火成岩组"),
)
PHASES = {
    "old": (
        ("Pulling this from last week's sheet for {key}: {value}.",
         "Before we reopen {key}, the entry on file reads {value}.",
         "I'm moving the old {key} sheet into the folder. It lists {value}."),
        ("翻到上周的表了：{key} 当时填的是{value}。",
         "{key} 还没重审，我先抄一下原条目：{value}。",
         "我整理旧资料的时候看到，{key} 那栏写着{value}。")),
    "proposal": (
        ("Could we try {value} for {key}? I'm putting it up for discussion, nothing signed yet.",
         "My vote for {key} is {value}. Please leave that in the options column for now.",
         "A suggestion from the morning call: {value} for {key}. Let me know how it lands."),
        ("{key} 要不试试{value}？先聊聊，还没签字。",
         "我比较倾向于给 {key} 用{value}，先放备选栏吧。",
         "早会上提了个选项：{key} 用{value}。大家有空帮忙看看。")),
    "trial": (
        ("The sandbox run for {key} used {value}. That only tells us what happened in rehearsal.",
         "One snag in the {key} rehearsal. The sheet says {value}, but that's just the sandbox.",
         "If you saw {value} beside {key}, that was my local run. Please keep it off the release sheet."),
        ("{key} 的沙箱那次用的是{value}，这个只算预演记录。",
         "解释一下：表里 {key} 的{value}是测试组写的，别抄到生产单上。",
         "{key} 如果显示{value}，那是我在本地跑出来的，和上线单分开记。")),
    "signed": {
        "decision": ("We closed the release review for {key}. The signed choice was {value}.",
                     "{key} 的上线评审散会了，签下来的方案是{value}。"),
        "commitment": ("I gave my word on the {key} follow-up: I'll deliver {value} before the next review.",
                       "{key} 的后续我已经应下了，下次评审前交{value}。"),
        "blocker": ("Hold the {key} sign-off. We confirmed that {value} is still outstanding.",
                    "{key} 先别签，确认过了，缺的那项是{value}。"),
        "ownership_claim": ("The {key} handoff owner is confirmed as {value}. They accepted it on the call.",
                            "{key} 正式交给{value}，刚才会上本人也接了。"),
        "interface_agreement": ("For production {key} the consumer signed off on {value}. I'll match that on the producer.",
                                "{key} 生产环境的调用方签字同意用{value}，生产端跟这个口径。"),
        "correction": ("I checked the ticket against the meter. Publish {value} as the corrected limit for {key}.",
                       "我把工单和实测对过了，{key} 修正后的上限正式定为{value}。"),
        "deletion": ("The owner confirmed the withdrawal for {key}. The superseded source was {value}.",
                     "负责人确认撤回 {key} 的旧资料，撤的是{value}。"),
        "renamed_identifier": ("The {key} rename landed. New runs now use {value}.",
                               "{key} 改名已上线，新跑的任务用 {value}。"),
        "cross_language_mention": ("The bilingual handoff for {key} confirms that {value} names the verifier in the other guide.",
                                    "{key} 的双语交接确认了，另一份手册里的 {value} 指的就是同一个核验工具。"),
    },
}
CUES = (
    ("One detail for the handoff on {alias}.", "{alias} 这边补一句交接事项。"),
    ("I'm back on {alias} today. Can we line up the notes?", "今天我接回{alias}，咱们对一下记录？"),
    ("Before I answer the thread, where did we leave {alias}?", "我准备回消息，{alias} 上次聊到哪儿了？"),
    ("I'm catching up on {alias} after the call.", "会后我再跟一下{alias}。"),
    ("Would you keep this with the {alias} notes?", "麻烦把这条跟{alias}的笔记放在一起。"),
)
HANDOFF_CONTEXT = (
    ("", " I can cover questions before lunch.",
     " The next shift asked which folder to use. I sent the link and told them to leave last week's copy where it was.",
     " I'm doing handover between two calls. For anyone picking this up later, the working folder is shared and the replay notes are in the separate test directory. Please keep the original thread intact so support can follow the discussion."),
    ("", " 我午休前还能回消息。",
     " 下个班次刚问资料放哪儿。我把链接发了，也说了上周的副本先留在原处。",
     " 我在两场会之间交接，可能没法马上回。接手的同事可以去共享目录找工作稿，演练笔记另放在测试目录。讨论串先保留，值班的人遇到问题还能顺着查。"),
)


def _aliases(subject):
    area, topic = subject
    en, zh = AREA_DESCRIPTIONS[ADJECTIVES.index(area)]
    index = WORKSTREAMS.index(topic)
    return f"the {en} team's {PARAPHRASES[index]}", f"{zh}的{PARAPHRASES_ZH[index]}"


def _phrasing(randomizer, kind, key, phase, value, loc):
    if phase == "signed":
        body = PHASES[phase][kind][loc].format(key=key, value=value)
    else:
        body = randomizer.choice(PHASES[phase][loc]).format(key=key, value=value)
    # Discussion length varies with the handoff circumstances, independently of
    # whether this note carries the operative value or a competing claim.
    context = randomizer.choice(HANDOFF_CONTEXT[loc])
    if phase == "proposal" and kind == "ownership_claim":
        prefix = randomizer.choice((("Nadia's recollection: ", "First message from Jo: "),
                                    ("阿宁记得是这样：", "小乔先发来的消息："))[loc])
        body = prefix + body
    return body + context


def _exchange(randomizer, *, day, subject, language, text, role, loc, event_id):
    source_id = _id(randomizer)
    if role == "user":
        operation = "capture_direct"
        args = {"text": text, "source_message_id": source_id}
    else:
        operation = "upms_save_note"
        args = {"text": text, "declarations": [{"kind": "none"}]}
    event = {"id": event_id, "day": day, "operation": operation,
             "arguments": {**args, "request_id": _id(randomizer)}}
    turn = {"day": day, "source_message_id": source_id, "role": role, "text": text, "capture_event": event_id}
    # In mixed episodes, both languages can occur within one exchange.
    cue_loc = 1 - loc if language == "mixed" and randomizer.randrange(2) else loc
    cue = randomizer.choice(CUES)[cue_loc].format(alias=_aliases(subject)[cue_loc])
    if role == "user":
        cue = randomizer.choice((
            ("Understood. I'll keep that with {alias}.", "I have the {alias} record open now.",
             "Okay, thanks. Leaving that in the {alias} thread."),
            ("明白，我把它放回{alias}那一栏。", "好，我打开{alias}的记录了。",
             "收到，先留在{alias}这条线上。"))[cue_loc]).format(alias=_aliases(subject)[cue_loc])
    other = {"day": day, "source_message_id": _id(randomizer), "role": "user" if role == "assistant" else "assistant",
             "text": cue, "capture_event": None}
    return event, (other, turn) if role == "assistant" else (turn, other)


def _question(randomizer, category, fact, extra, absent, unused, language):
    loc = int(language != "en")

    def label(item):
        subject = item["subject"]
        return (f"「{_display(subject, language)}」" if randomizer.randrange(2)
                else _aliases(subject)[loc])

    subject = label({"subject": unused} if absent and category != "absence_and_abstention" else fact)
    current, previous = (fact["value"], fact["span"]), (fact["prior"], fact["prior_span"])
    prompts = {
        "update_and_correction": (
            (f"What limit did the first sheet list for {subject}?", f"And what corrected limit was published for {subject}?"),
            (f"{subject} 最早的表格里，上限填了多少？", f"{subject} 后来正式发布的修正值是多少？")),
        "temporal_reasoning": (
            (f"Which identifier was on the first sheet for {subject}?", f"What did new runs use after the rename of {subject}?"),
            (f"{subject} 的第一份表格用了哪个标识？", f"{subject} 改名上线后，新任务用哪个标识？")),
        "scope_isolation": (
            (f"For production {subject}, what format did the consumer sign off on?",),
            (f"只看生产环境，{subject} 的调用方签字确认了什么格式？",)),
        "team_coordination": (
            (f"Who accepted the {subject} handoff on the call?",),
            (f"{subject} 的交接会上，最后是谁本人接下来的？",)),
        "multilingual": (
            (f"What other name for the verifier was confirmed for {subject}?",),
            (f"双语交接里确认了 {subject} 的核验工具还有什么别名？",)),
        "absence_and_abstention": (
            (f"Who was named weekend backup owner for {subject}? Say if it was never recorded.",),
            (f"{subject} 的周末备份负责人最后定了谁？记录里没写就直接说。",)),
    }
    if category == "cold_start_orientation":
        other = label({"subject": unused} if absent else extra)
        prompt = ((f"I'm new to the project. What's the signed release approach for {subject}?",
                   f"Before I start on {other}, which prerequisite is still outstanding?"),
                  (f"我刚来接手，{subject} 签下来的发布方案是什么？",
                   f"另外 {other} 还有哪项前提没满足？"))[loc]
        values = [current, (extra["value"], extra["span"])]
    elif category == "continuation":
        other = label({"subject": unused} if absent else extra)
        prompt = ((f"Picking the handoff back up. What did we promise to deliver for {subject}?",
                   f"Who accepted ownership of {other}?"),
                  (f"我来接着交接。{subject} 承诺交什么？", f"另一个 {other} 最后是谁接的？"))[loc]
        values = [current, (extra["value"], extra["span"])]
    else:
        prompt = prompts[category][loc]
        values = [previous, current] if category in {"update_and_correction", "temporal_reasoning"} else [current]
    question_id = _id(randomizer)
    question = {"id": question_id, "category": category, "class": CATEGORIES[category][1],
                "language": language, "text": " ".join(prompt),
                "parts": [{"part": i, "prompt": text} for i, text in enumerate(prompt, 1)]}
    scope = (unused if absent and category != "absence_and_abstention" else fact["subject"])
    key = fact["key"].rsplit("/", 1)[0] + "/" + _display(scope, language)
    labels = [_display(scope, language)]
    if extra is not None and not absent:
        labels.append(_display(extra["subject"], language))
    answer = {"question": question_id, "key": key, "subjects": labels,
              "verdict": "absent" if absent else "present",
              "spans": [] if absent else [span for _, span in values],
              "parts": [{"part": i, "value": None if absent else value,
                         "bundles": [] if absent else [[span]]} for i, (value, span) in enumerate(values, 1)]}
    return question, answer


def _bench_queries(randomizer, facts, language):
    from .diagnostics import content_words

    queries = []
    for index, fact in enumerate(facts):
        aliases = _aliases(fact["subject"])
        en, zh = aliases
        prompts = (f"Find the verified outcome concerning {en}.", f"找一下{zh}最后确认的记录。")
        actual = content_words(fact["statement"])
        candidates = [(prompt, lang) for prompt, lang in zip(prompts, ("en", "zh"))
                      if not actual & content_words(prompt)]
        if not candidates:
            # The paired descriptive alias is itself a meaningful elliptical request.
            candidates = [(alias, lang) for alias, lang in zip(aliases, ("en", "zh"))
                          if not actual & content_words(alias)]
        if not candidates:
            raise ValueError("no disjoint semantic paraphrase for planted span")
        prefer_zh = language != "en" or index % 3 == 0
        text, lang = next(((text, lang) for text, lang in candidates if (lang == "zh") == prefer_zh), candidates[0])
        queries.extend([
            {"id": _id(randomizer), "form": "paraphrase", "language": lang, "text": text},
            {"id": _id(randomizer), "form": "identifier", "language": "zh" if prefer_zh else "en",
             "text": f"查找 {fact['identifier']} 的原文" if prefer_zh else f"Find {fact['identifier']}"},
        ])
    return queries


def _episode(seed, public_id, namespace, split, language, categories, absent, bench):
    randomizer = rng(seed, GENERATOR)
    days = randomizer.randint(14, 56)
    count = randomizer.randint(10, 40)
    kinds = [CATEGORIES[category][0] for category in categories]
    extra_kinds = {"cold_start_orientation": "blocker", "continuation": "ownership_claim"}
    extras = {}
    for category in categories:
        if category in extra_kinds:
            extras[category] = len(kinds)
            kinds.append(extra_kinds[category])
    kinds.extend(randomizer.choice(tuple(KINDS)) for _ in range(count - len(kinds)))
    subjects = randomizer.sample([(a, w) for a in ADJECTIVES for w in WORKSTREAMS], count + len(categories))
    issues = randomizer.sample(range(1000000, 10000000), 4 * count)
    structured = set(randomizer.sample(range(4 * count), math.ceil(0.4 * 4 * count))) if bench else set()
    # Every subject spans distinct sessions. Force both episode endpoints in subject
    # schedules without marking which turn carries the approved value.
    endpoints = randomizer.randrange(count), randomizer.randrange(count)
    events, facts, exchanges, acts = [], [], [], []
    for i, kind in enumerate(kinds):
        subject = subjects[i]
        label = _display(subject, language)
        key = f"{namespace}/{label}"
        dates = set(([0] if i == endpoints[0] else []) + ([days] if i == endpoints[1] else []))
        dates.update(randomizer.sample([d for d in range(days + 1) if d not in dates], 4 - len(dates)))
        phases = ["proposal", "trial", "signed"]
        randomizer.shuffle(phases)
        chronology = sorted(dates)
        for category, extra_index in extras.items():
            if i == extra_index and chronology[1 + phases.index("signed")] == facts[categories.index(category)]["day"]:
                signed_index = phases.index("signed")
                alternative = (signed_index + 1) % len(phases)
                phases[signed_index], phases[alternative] = phases[alternative], phases[signed_index]
        values = randomizer.sample(range(4), 4)
        thread = []
        thread_values = []
        seen = []
        for j, (day, phase, option) in enumerate(zip(chronology, ["old", *phases], values, strict=True)):
            loc = int(language == "zh" or language == "mixed" and randomizer.randrange(2))
            value = KINDS[kind][loc][option]
            if kind == "renamed_identifier":
                value += f"-{issues[4 * i]}"
            if phase == "signed" and kind == "deletion":
                value = thread_values[0]
            body = _phrasing(randomizer, kind, label, phase, value, loc)
            index = 4 * i + j
            issue = f"WK-{issues[index]}"
            layout = randomizer.randint(1, len(STRUCTURES)) if index in structured else 0
            text, start, rendered, crosses = _layout(body, layout, randomizer.randrange(4), LANGUAGES[loc])
            role = randomizer.choice(("user", "assistant"))
            event_id = _id(randomizer)
            event, exchange = _exchange(randomizer, day=day, subject=subject, language=language,
                                        text=text + f" ({issue})", role=role, loc=loc, event_id=event_id)
            span = {"event": event_id, "start_byte": start, "end_byte": start + len(rendered.encode())}
            if phase == "signed" and kind == "deletion":
                event["before_save"] = {"operation": "owner_confirmed_deletion", "target_capture": thread[0]["event"]}
            events.append(event)
            exchanges.append(exchange)
            thread.append(span)
            thread_values.append(value)
            if phase == "signed":
                signed = {"kind": kind, "key": key, "subject": subject, "value": value, "span": span, "day": day,
                          "statement": rendered, "identifier": issue, "planned_unit_crossing": crosses}
                if kind in tuple(KINDS)[:5]:
                    acts.append({"id": _id(randomizer), "kind": kind, "key": label,
                                 "value": value, "span": span})
            seen.append(phase)
        facts.append({**signed, "prior": thread_values[0], "prior_span": thread[0],
                      "thread_spans": thread, "stages": seen})
    sessions = {}
    randomizer.shuffle(exchanges)
    for exchange in sorted(exchanges, key=lambda pair: pair[0]["day"]):
        day = exchange[0]["day"]
        if day not in sessions:
            sessions[day] = {"session": _id(randomizer), "date": str(date(2040, 1, 1) + timedelta(days=day)),
                             "turns": []}
        sessions[day]["turns"].extend(exchange)
    by_event = {event["id"]: event for event in events}
    events = [by_event[t["capture_event"]] for session in sessions.values() for t in session["turns"]
              if t["capture_event"] is not None]
    questions, answers = [], []
    for i, category in enumerate(categories):
        question, answer = _question(randomizer, category, facts[i],
                                     facts[extras[category]] if category in extras else None,
                                     category in absent, subjects[count + i], language)
        questions.append(question)
        answers.append(answer)
    queries = _bench_queries(randomizer, facts, language) if bench else []
    public = {"episode": public_id, "project": namespace, "language": language, "split": split, "days": days,
              "sessions": list(sessions.values()), "events": events, "questions": questions,
              "bench_queries": queries}
    oracle = {"episode": public_id, "version": GENERATOR, "seed": seed, "facts": facts,
              "answers": answers, "categories": list(categories), "split": split,
              "coordination_acts": acts,
              "independence": {"seeds": [str(seed)], "facts": [digest([f["kind"], f["key"], f["value"]])
                                                               for f in facts], "source_sessions": []},
              "bench_placement": {"facts": count,
                                  "planned_unit_crossings": sum(f["planned_unit_crossing"] for f in facts)},
              "bench_targets": [{"query": query["id"], "span": facts[i // 2]["span"]}
                                for i, query in enumerate(queries)]}
    return public, oracle


def episodes(seed, *, development, held_out, category_minimum, bench=False, purpose="comparative"):
    """Independent streams and a unique subject namespace for each purpose and episode."""
    if not isinstance(purpose, str) or not purpose.strip() or type(category_minimum) is not int or category_minimum < 0:
        raise ValueError("invalid generator purpose or category minimum")
    stream = [purpose, "structured-bench"] if bench else purpose
    randomizer = rng(seed, ["population", stream])
    run = digest([seed, stream, GENERATOR])[:20]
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
            selected = candidates if category == "absence_and_abstention" else randomizer.sample(
                candidates, math.ceil(len(candidates) / 10))
            for index in selected:
                absent[index].add(category)
        for index, group in enumerate(covered):
            private_seed = int(digest([seed, GENERATOR, stream, split, index]), 16)
            namespace = f"{run}-{split[0]}{index + 1}"
            lang = randomizer.choices(LANGUAGES, weights=(40, 30, 30))[0]
            outputs.append(_episode(private_seed, _id(randomizer), namespace, split, lang,
                                    sorted(group), absent[index], bench))
    return outputs


def comparative_roster(pairs, *, b2_applicable):
    """Pre-results roster from generated questions, excluding all oracle fields."""
    held = [public for public, _ in pairs if public["split"] == "held_out"]
    if (set(b2_applicable) != {public["episode"] for public in held}
            or any(type(value) is not bool for value in b2_applicable.values())):
        raise ValueError("supply the pre-results B2 fit decision for every held-out episode")
    return [{"episode": public["episode"], "split": public["split"],
             "b2_applicable": b2_applicable[public["episode"]],
             "questions": {q["category"]: len(q["parts"]) for q in public["questions"]},
             "question_ids": {q["category"]: q["id"] for q in public["questions"]}}
            for public in held]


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
    items, episodes_by_id = [], {}
    for index in sorted(selected):
        public, oracle = pairs[index]
        episodes_by_id[public["episode"]] = public
        event_by_id = {event["id"]: event for event in public["events"]}
        for question, key in zip(public["questions"], oracle["answers"], strict=True):
            spans = []
            for span in key["spans"]:
                text = event_by_id[span["event"]]["arguments"]["text"].encode()
                spans.append({**span, "text": text[span["start_byte"]:span["end_byte"]].decode()})
            same_subject = [{"day": event["day"], "text": event["arguments"]["text"]}
                            for event in public["events"]
                            if any(label in event["arguments"]["text"] for label in key["subjects"])]
            items.append({"episode": public["episode"], "language": public["language"],
                          "question": question, "key": key, "spans": spans, "same_subject": same_subject,
                          "wrong": None, "ambiguous": None, "leaked": None, "reason": None})
    return {"version": pairs[0][1]["version"], "seed": seed, "size": size,
            "population_digest": digest(pairs), "indices": sorted(selected), "items": items,
            "episodes": episodes_by_id, "episodes_digest": digest(episodes_by_id),
            "item_manifest": digest(_audit_material(items))}


def _audit_material(items):
    return [{field: row[field] for field in ("episode", "language", "question", "key", "spans", "same_subject")}
            for row in items]


def audit_markdown(sheet):
    lines = ["# Generator review sheet", "", "Enter decisions and reasons in the corresponding JSON items.", ""]
    for index, item in enumerate(sheet["items"], 1):
        key = item["key"]
        answers = ", ".join(str(part["value"]) for part in key["parts"]) if key["verdict"] == "present" else "Absent"
        lines.extend([f"## Item {index}", "", item["question"]["text"], "",
                      f"Expected answer — {answers}", "", "### Justifying text", ""])
        lines.extend(f"> {span['text'].replace(chr(10), ' ')}" for span in item["spans"])
        lines.extend(["", "### Statements about the same subject", ""])
        lines.extend(f"- Day {entry['day']} — {entry['text'].replace(chr(10), ' ')}"
                     for entry in item["same_subject"])
        lines.extend(["", f"Full transcript in the episode table under `{item['episode']}`.", ""])
    return "\n".join(lines)


def audit_result(sheet):
    if (not sheet["items"] or digest(_audit_material(sheet["items"])) != sheet["item_manifest"]
            or digest(sheet["episodes"]) != sheet["episodes_digest"]
            or any(type(row.get(field)) is not bool for row in sheet["items"]
                   for field in ("wrong", "ambiguous", "leaked"))):
        raise ValueError("incomplete audit")
    failures = [index for index, row in enumerate(sheet["items"])
                if any(row[field] for field in ("wrong", "ambiguous", "leaked"))]
    return {"version": sheet["version"], "void_version": bool(failures), "failures": failures,
            "sheet_digest": digest(sheet), "items": sheet["items"]}


def write_stores(public_dir, oracle_dir, pairs, *, questions_dir, seed, configuration):
    from .isolation import check_leaks, separate

    public_dir, oracle_dir = separate(public_dir, oracle_dir)
    questions_dir, _ = separate(questions_dir, oracle_dir)
    separate(public_dir, questions_dir)
    public_dir.mkdir(mode=0o700)
    oracle_dir.mkdir(mode=0o700)
    questions_dir.mkdir(mode=0o700)
    available, approved_questions, assessed = [], [], []
    for public, oracle in pairs:
        leak = check_leaks(public, oracle)
        assessed.append({"reference": oracle, "public_digest": digest(public), "leak": leak,
                         **({"void_input": public} if leak["void"] else {})})
        if not leak["void"]:
            fields = ("questions", "bench_queries")
            available.append({name: value for name, value in public.items() if name not in fields})
            approved_questions.append({"episode": public["episode"], **{name: public[name] for name in fields}})
    write(oracle_dir / "oracle.json", {"version": GENERATOR, "seed": seed,
                                       "configuration": configuration, "episodes": assessed})
    write(public_dir / "episodes.json", available)
    write(questions_dir / "questions.json", approved_questions)
