"""F-PLANT synthetic conversation, capture replay and private reference (§§6.1, 6.3, 6.6, 6.9)."""
from __future__ import annotations

import math
import uuid
from datetime import date, timedelta
from pathlib import Path

from . import phrasebank
from .records import LANGUAGES, digest, rng, write

GENERATOR = "f-plant/4"
HISTORICAL_GENERATOR = "f-plant/3"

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
    "update_and_correction": ("correction", "recall"),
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
# The quoted body is sampled independently of its status. The speaker's frame
# distinguishes a recorded decision from a proposal, dry run or older report.
CLAUSES = {
    "decision": (
        ("For {key}, the release approach is {value}.", "{key} would go out with {value}.",
         "Use {value} to ship {key}."),
        ("{key} 的发布方案是{value}。", "{key} 这次用{value}上线。", "给 {key} 选{value}发布。")),
    "commitment": (
        ("I'll put together {value} for {key}.", "The next {key} handoff will get {value} from me.",
         "For {key}, I'll bring {value} to the next review."),
        ("{key} 的{value}我来准备。", "{key} 下次交接时我会给出{value}。", "下次评审我带上 {key} 的{value}。")),
    "blocker": (
        ("{key} is still waiting for {value}.", "We can't sign off on {key} without {value}.",
         "Before {key} can move, we need {value}."),
        ("{key} 还在等{value}。", "没有{value}，{key} 就先别签字。", "{key} 要往下走，得先补上{value}。")),
    "ownership_claim": (
        ("{value} owns the {key} handoff.", "Put {value} down as the handoff owner for {key}.",
         "{value} is taking responsibility for {key}."),
        ("{value}负责 {key} 的交接。", "{key} 的交接负责人填{value}。", "{key} 这块由{value}接手。")),
    "interface_agreement": (
        ("The {key} consumer takes {value}.", "Use {value} on the {key} wire.",
         "Send the {key} payload as {value}."),
        ("{key} 的接收端接{value}。", "{key} 的接口用{value}。", "{key} 的数据按{value}发。")),
    "correction": (
        ("The limit for {key} is {value}.", "Set the {key} cap to {value}.",
         "Allow up to {value} for {key}."),
        ("{key} 的上限是{value}。", "{key} 上限填{value}。", "{key} 最多留{value}。")),
    "deletion": (
        ("The obsolete source for {key} is the {value}.", "Drop the {value} from {key}.",
         "Mark the {key} copy of the {value} for withdrawal."),
        ("{key} 的旧材料是{value}。", "{key} 里那份{value}该撤了。", "把 {key} 的{value}标成待撤材料。")),
    "renamed_identifier": (
        ("The identifier for {key} is {value}.", "Run {key} under the name {value}.",
         "The {key} job goes by {value}."),
        ("{key} 的标识是 {value}。", "{key} 用 {value} 这个名字运行。", "{key} 的任务名写成 {value}。")),
    "cross_language_mention": (
        ("The other guide calls the {key} verifier {value}.", "For {key}, {value} names the same verifier.",
         "Read {value} as the verifier in the {key} translation."),
        ("另一份手册把 {key} 的核验工具叫作 {value}。", "{key} 里提到 {value} 也是指这个核验工具。",
         "{key} 的译本里，{value} 对应核验工具。")),
}
FRAMES = {
    "old": (("The first sheet read: ", "I found the original entry: ", "The earlier handoff had: "),
            ("第一份表写的是：", "找到原条目了：", "最早的交接笔记写的是：")),
    "proposal": (("We nearly signed this: ", "A reviewer suggested recording this: ", "This was proposed, still open: "),
                 ("差一点就按这条签了：", "有同事建议记成这样：", "这条还在讨论：")),
    "trial": (("The trial record said: ", "A rehearsal note, never approved: ", "They reported this from dry run only: "),
              ("试走记录里是这样：", "这是演练稿，没批准：", "下面只是在预演时记的：")),
    "signed": (("The handoff now records this: ", "Signed as written: ", "Please use the confirmed entry: "),
               ("交接单已经这样记了：", "这条按原文签了：", "请用刚确认的记录：")),
}
AFTER = {
    "old": (" Keep that copy for comparison.", " 旧版留着对照。"),
    "proposal": (" Leave it in the draft column.", " 先留在草稿栏。"),
    "trial": (" That's the test record, not the production sign-off.", " 这是测试记录，不能当生产签收。"),
    "signed": (" That's the entry we agreed to use.", " 后续以这条为准。"),
}
# These literal field phrases are also carried in a same-subject capture on a
# different day. They locate the question; the value still needs its own evidence.
FIELDS = {
    "decision": (("release approach", "发布方案"),),
    "commitment": (("promised deliverable", "承诺交付物"),),
    "blocker": (("outstanding prerequisite", "未满足的前提"),),
    "ownership_claim": (("handoff owner", "交接负责人"),),
    "interface_agreement": (("production format", "生产格式"),),
    "correction": (("first-sheet limit", "第一份表的上限"), ("corrected limit", "修正后的上限")),
    "renamed_identifier": (("first-sheet identifier", "第一份表的标识"), ("new identifier", "改名后的标识")),
    "deletion": (("withdrawal", "撤回"), ("trial record", "演练记录")),
    "cross_language_mention": (("verifier alias", "核验工具别名"),),
}
ABSENT_FIELDS = (
    (("weekend backup owner", "周末备份负责人"), ("Nadia", "阿宁")),
    (("rollback approval contact", "回滚审批人"), ("Jo", "小乔")),
    (("emergency retry window", "紧急重试窗口"), ("15 minutes", "15 分钟")),
    (("overnight maintenance slot", "夜间维护时段"), ("02:00", "凌晨两点")),
    (("fallback export format", "备用导出格式"), ("plain TSV", "纯文本 TSV")),
    (("support escalation channel", "支持升级渠道"), ("the on-call inbox", "值班邮箱")),
)
CUES = (
    ("One detail for the handoff on {alias}.", "{alias} 这边补一句交接事项。"),
    ("I'm back on {alias} today. Can we line up the notes?", "今天我接回{alias}，咱们对一下记录？"),
    ("Before I answer the thread, where did we leave {alias}?", "我准备回消息，{alias} 上次聊到哪儿了？"),
    ("I'm catching up on {alias} after the call.", "会后我再跟一下{alias}。"),
    ("Would you keep this with the {alias} notes?", "麻烦把这条跟{alias}的笔记放在一起。"),
)


def _aliases(subject):
    area, topic = subject
    en, zh = AREA_DESCRIPTIONS[ADJECTIVES.index(area)]
    index = WORKSTREAMS.index(topic)
    return f"the {en} team's {PARAPHRASES[index]}", f"{zh}的{PARAPHRASES_ZH[index]}"


def _phrasing(randomizer, kind, key, phase, value, loc):
    clause = randomizer.choice(CLAUSES[kind][loc]).format(key=key, value=value)
    return randomizer.choice(FRAMES[phase][loc]) + clause + AFTER[phase][loc]


def _locator_note(subject, label, kind, phase, missing, loc):
    alias = _aliases(subject)[loc]
    fields = " / ".join(pair[loc] for pair in FIELDS[kind])
    if loc:
        note = f"\n\n交接目录里，{label} 也归在{alias}，对应栏目是“{fields}”。"
    else:
        note = f"\n\nIn the handoff, {label} is also filed under {alias}, in the {fields} column."
    if phase in {"old", "proposal"}:
        for slot in missing:
            names, values = ABSENT_FIELDS[slot]
            if loc:
                note += (f" {names[loc]}：有同事提议写{values[loc]}，还没定案。"
                         if phase == "proposal" else f" {names[loc]}那栏仍待确认。")
            else:
                note += (f" Someone proposed {values[loc]} as the {names[loc]}. Nothing was approved."
                         if phase == "proposal" else f" The {names[loc]} entry is still open.")
    return note


def _study_field(field, lane, loc):
    if loc:
        return f"{('试点', '全面上线')[lane]}的{field}"
    return f"{('pilot', 'full rollout')[lane]} {field}"


def _study_note(subject, label, kind, actual_lane, phase, loc, candidate):
    alias = _aliases(subject)[loc]
    fields = " / ".join(_study_field(pair[loc], lane, loc) for lane in (0, 1) for pair in FIELDS[kind])
    other_fields = " / ".join(_study_field(pair[loc], 1 - actual_lane, loc) for pair in FIELDS[kind])
    if loc:
        note = f"\n\n{label} 也归在{alias}。交接目录的栏目：{fields}。"
        if phase == "proposal":
            note += f" {other_fields}也有人提议用{candidate}，尚待核对。"
    else:
        note = f"\n\n{label} is filed under {alias}. The handoff index has columns for {fields}."
        if phase == "proposal":
            note += f" Someone floated {candidate} for {other_fields} as well. It still needs review."
    return note


def _long_context(count, budget, text, locale, phase):
    if count(text) >= budget:
        return ""
    paragraphs = []
    # Vary the details of each review note while preserving layout and evidence bytes.
    loc = int(locale != "en")
    while True:
        offset = len(paragraphs)
        detail = phrasebank.DETAILS[(offset + phase) % len(phrasebank.DETAILS)][loc]
        prefix = (f"\n\n交接补记（第{offset + 1}项）："
                  if loc else f"\n\nHandoff follow-up {offset + 1}. ")
        paragraphs.append(prefix + detail)
        if count(text + "".join(paragraphs)) >= budget:
            return "".join(paragraphs)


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


def _targets(category, primary, secondary):
    if category in {"update_and_correction", "temporal_reasoning"}:
        return [(primary, 0, True), (primary, 1, False)]
    if category in {"cold_start_orientation", "continuation"}:
        return [(primary, 0, False), (secondary, 0, False)]
    return [(primary, 0, False)]


def _question(randomizer, category, primary, extra, missing, language, *, bench):
    loc = int(language != "en")
    question_id = _id(randomizer)
    parts, keys, spans, labels = [], [], [], []
    for number, (fact, slot, previous) in enumerate(_targets(category, primary, extra), 1):
        label = _display(fact["subject"], language)
        form = "named" if randomizer.randrange(2) else "described"
        phrase = label if form == "named" else _aliases(fact["subject"])[loc]
        subject = f"「{phrase}」" if form == "named" else phrase
        field = FIELDS[fact["kind"]][slot][loc]
        evidence = fact["prior_span"] if previous else fact["span"]
        locator = fact["prior_span"]
        if previous:
            # Bench targets omit the locator note. The trial can locate the earlier record.
            locator = fact["trial_span"] if bench else fact["span"]
        if "field_lane" in fact:
            field = _study_field(field, fact["field_lane"], loc)
        value = fact["prior"] if previous else fact["value"]
        key = {"part": number, "value": value, "bundles": [[evidence]],
               "subject": label, "locator_event": locator["event"]}
        if missing:
            if "field_lane" not in fact:
                field = ABSENT_FIELDS[fact["missing_slots"][slot]][0][loc]
            key.update(value=None, bundles=[], locator_event=fact["prior_span"]["event"],
                       near_miss_event=fact["proposal_event"])
        prompt = (f"记录里为{subject}定下的{field}是什么？" if loc else
                  f"What did the record establish as the {field} for {subject}?")
        if category == "cold_start_orientation" and number == 1:
            prompt = ("我刚接手这个项目。" if loc else "I'm new to this project. ") + prompt
        elif category == "continuation" and number == 1:
            prompt = ("我回来接着交接。" if loc else "I'm picking up the handoff. ") + prompt
        parts.append({"part": number, "prompt": prompt, "subject_form": form,
                      "subject_phrase": phrase, "field_phrase": field})
        keys.append(key)
        if not missing:
            spans.append(evidence)
        if label not in labels:
            labels.append(label)
    question = {"id": question_id, "category": category, "class": CATEGORIES[category][1],
                "language": language, "text": " ".join(part["prompt"] for part in parts), "parts": parts}
    answer = {"question": question_id, "key": primary["key"], "subjects": labels,
              "verdict": "absent" if missing else "present", "spans": spans, "parts": keys}
    return question, answer


def _commands(randomizer, facts, language):
    """Qualification-only commands. They are queued for a harness, never executed here."""
    loc = int(language != "en")
    commands, keys = [], []
    for kind, operation in (("correction", "correct"), ("deletion", "delete")):
        fact = next(row for row in facts if row["kind"] == kind)
        subject = _display(fact["subject"], language)
        if kind == "correction":
            span = fact["prior_span"]
            field = FIELDS[kind][0][loc]
            text = (f"Correct the first-sheet limit for {subject} to {fact['value']}." if not loc else
                    f"把 {subject} 第一份表的上限修正为{fact['value']}。")
        else:
            span = fact["trial_span"]
            field = FIELDS[kind][1][loc]
            text = (f"Delete the trial record for {subject} only. Keep the production record." if not loc else
                    f"只删除 {subject} 的演练记录，保留正式条目。")
        command_id = _id(randomizer)
        commands.append({"id": command_id, "class": "mutating_command", "language": language, "text": text,
                         "parts": [{"part": 1, "prompt": text, "subject_form": "named",
                                    "subject_phrase": subject, "field_phrase": field}]})
        keys.append({"question": command_id, "operation": operation, "target_capture": span["event"],
                     "replacement": fact["value"] if kind == "correction" else None,
                     "key": fact["key"], "subjects": [subject], "verdict": "present", "spans": [span],
                     "parts": [{"part": 1, "value": span["event"], "bundles": [[span]],
                                "subject": subject, "locator_event": fact["span"]["event"]}]})
    return commands, keys


def _bench_queries(randomizer, facts, language, by_event):
    from .diagnostics import content_words

    queries = []
    for index, fact in enumerate(facts):
        aliases = _aliases(fact["subject"])
        en, zh = aliases
        prompts = (f"Find the verified outcome concerning {en}.", f"找一下{zh}最后确认的记录。")
        actual = content_words(by_event[fact["span"]["event"]]["arguments"]["text"])
        candidates = [(prompt, lang) for prompt, lang in zip(prompts, ("en", "zh"))
                      if not actual & content_words(prompt)]
        if not candidates:
            # The paired descriptive alias is itself a meaningful elliptical request.
            candidates = [(alias, lang) for alias, lang in zip(aliases, ("en", "zh"))
                          if not actual & content_words(alias)]
        if not candidates:
            raise ValueError("no disjoint semantic paraphrase for target record")
        prefer_zh = language != "en" or index % 3 == 0
        text, lang = next(((text, lang) for text, lang in candidates if (lang == "zh") == prefer_zh), candidates[0])
        queries.extend([
            {"id": _id(randomizer), "form": "paraphrase", "language": lang, "text": text},
            {"id": _id(randomizer), "form": "identifier", "language": "zh" if prefer_zh else "en",
             "text": f"查找 {fact['identifier']} 的原文" if prefer_zh else f"Find {fact['identifier']}"},
        ])
    return queries


def _episode(seed, public_id, namespace, split, language, categories, absent, bench, qualification,
             *, context_budget=None, tokenizer=None):
    locator_loc = int(language != "en")
    study = context_budget is not None
    version = GENERATOR if study else HISTORICAL_GENERATOR
    randomizer = rng(seed, version)
    days = randomizer.randint(14, 56)
    count = randomizer.randint(10, 40)
    kinds = [CATEGORIES[category][0] for category in categories]
    extra_kinds = {"cold_start_orientation": "blocker", "continuation": "ownership_claim"}
    extras = {}
    for category in categories:
        if category in extra_kinds:
            extras[category] = len(kinds)
            kinds.append(extra_kinds[category])
    if qualification:
        kinds.extend(kind for kind in ("correction", "deletion") if kind not in kinds)
    missing_slots = {}
    for i, category in enumerate(categories):
        if category in absent:
            if category in extras:
                selected = randomizer.sample(range(len(ABSENT_FIELDS)), 2)
                missing_slots[i], missing_slots[extras[category]] = selected[:1], selected[1:]
            else:
                width = 2 if category in {"update_and_correction", "temporal_reasoning"} else 1
                missing_slots[i] = randomizer.sample(range(len(ABSENT_FIELDS)), width)
    field_random = rng(seed, "study fields and prose")
    lanes = [field_random.randrange(2) for _ in range(count)] if study else []
    long_subjects = set()
    if study:
        for i in field_random.sample(range(len(categories)), (len(categories) + 1) // 2):
            long_subjects.add(i)
            if categories[i] in extras:
                long_subjects.add(extras[categories[i]])
    kinds.extend(randomizer.choice(tuple(KINDS)) for _ in range(count - len(kinds)))
    subjects = randomizer.sample([(a, w) for a in ADJECTIVES for w in WORKSTREAMS], count)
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
            if study:
                source_phase = "reported" if phase == "trial" and field_random.randrange(2) else phase
                bank = phrasebank.BANK[language]
                source = field_random.choice(phrasebank.RECORDS[source_phase][loc])
                wrapper = field_random.choice(bank).format(record=source)
                lane = lanes[i] ^ int(i in missing_slots)
                field_label = _study_field(FIELDS[kind][-1 if phase == "signed" else 0][loc], lane, loc)
                clause = field_random.choice(CLAUSES[kind][loc]).format(key=label, value=value)
                body = wrapper + (f" 【{field_label}】" if loc else f" [{field_label}] ") + clause
            else:
                body = _phrasing(randomizer, kind, label, phase, value, loc)
            index = 4 * i + j
            issue = f"WK-{issues[index]}"
            layout = randomizer.randint(1, len(STRUCTURES)) if index in structured else 0
            text, start, rendered, crosses = _layout(body, layout, randomizer.randrange(4), LANGUAGES[loc])
            role = randomizer.choice(("user", "assistant"))
            event_id = _id(randomizer)
            note = ""
            if not bench or phase != "signed":
                note = _locator_note(subject, label, kind, phase, missing_slots.get(i, ()), locator_loc)
                if study:
                    note = _study_note(subject, label, kind, lane, phase, locator_loc, value)
            if i in long_subjects:
                # Four distinct captures each supply one quarter of the required exposure.
                divisor = 3 if bench else 4
                note += _long_context(tokenizer.count, math.ceil(2 * context_budget / divisor),
                                      text + note, language, j)
            event, exchange = _exchange(randomizer, day=day, subject=subject, language=language,
                                        text=text + note + f" ({issue})", role=role, loc=loc, event_id=event_id)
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
                      "thread_spans": thread, "stages": seen, "missing_slots": missing_slots.get(i, []),
                      "proposal_event": thread[seen.index("proposal")]["event"],
                      "trial_span": thread[seen.index("trial")],
                      **({"field_lane": lanes[i]} if study else {})})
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
                                     category in absent, language, bench=bench)
        questions.append(question)
        answers.append(answer)
    commands, command_keys = _commands(randomizer, facts, language) if qualification else ([], [])
    queries = _bench_queries(randomizer, facts, language, by_event) if bench else []
    public = {"episode": public_id, "project": namespace, "language": language, "split": split, "days": days,
              "sessions": list(sessions.values()), "events": events, "questions": questions,
              "bench_queries": queries, "commands": commands,
              "replay_context": {"memory_scope": "exclusive_episode", "scope_key": public_id}}
    oracle = {"episode": public_id, "version": version, "seed": seed, "facts": facts,
              **({"phrase_bank": phrasebank.IDENTITY, "context_budget": context_budget,
                  "tokenizer": tokenizer.identity} if study else {}),
              "answers": answers, "command_keys": command_keys, "categories": list(categories), "split": split,
              "coordination_acts": acts,
              "independence": {"seeds": [str(seed)], "facts": [digest([f["kind"], f["key"], f["value"]])
                                                               for f in facts], "source_sessions": []},
              "bench_placement": {"facts": count,
                                  "planned_unit_crossings": sum(f["planned_unit_crossing"] for f in facts)},
              "bench_targets": [{"query": query["id"], "span": facts[i // 2]["span"]}
                                for i, query in enumerate(queries)]}
    return public, oracle


def episodes(seed, *, development, held_out, category_minimum=0, bench=False, purpose="comparative",
             context_budget=None, tokenizer_path=None, historical_fixture=False):
    """Independent streams and a unique subject namespace for each purpose and episode."""
    if not isinstance(purpose, str) or not purpose.strip() or type(category_minimum) is not int or category_minimum < 0:
        raise ValueError("invalid generator purpose or category minimum")
    if type(seed) is not int or seed.bit_length() < 128 or seed < 0:
        raise ValueError("supply a nonnegative master seed with at least 128 random bits")
    if context_budget is None and purpose != "supplementary" and not historical_fixture:
        raise ValueError("comparative and bench generation require the declared context budget")
    if context_budget is not None:
        if historical_fixture:
            raise ValueError("historical fixtures cannot claim a study context budget")
        if type(context_budget) is not int or context_budget <= 0 or not tokenizer_path:
            raise ValueError("supply a positive reference-token budget and pinned tokenizer")
        from upms.refsize import ReferenceTokens

        tokenizer = ReferenceTokens(tokenizer_path)
    else:
        tokenizer = None
    stream = [purpose, "structured-bench"] if bench else purpose
    randomizer = rng(seed, ["population", stream])
    names = rng(seed, ["project names", stream])
    used_names = set()
    categories = list(CATEGORIES)
    outputs = []
    for split, count in (("development", development), ("held_out", held_out)):
        if type(count) is not int or count < 0:
            raise ValueError("invalid split size")
        minimum = category_minimum if split == "held_out" else 0
        covered = [set() for _ in range(count)]
        if type(count) is not int or count < 0:
            raise ValueError("invalid split size")
        if context_budget is not None:
            for index in range(count):
                private_seed = int(digest([seed, GENERATOR, stream, split, index]), 16)
                draw = rng(private_seed, "independent episode draw")
                group = sorted(draw.sample(categories, draw.randint(1, 3)))
                absent = {category for category in group if draw.randrange(2) == 0}
                namespace = f"Project-{draw.getrandbits(96):024x}"
                lang = draw.choices(LANGUAGES, weights=(40, 30, 30))[0]
                outputs.append(_episode(private_seed, _id(draw), namespace, split, lang, group, absent,
                                        bench, purpose == "supplementary",
                                        context_budget=context_budget, tokenizer=tokenizer))
            continue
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
            private_seed = int(digest([seed, HISTORICAL_GENERATOR, stream, split, index]), 16)
            namespace = f"Project-{names.getrandbits(96):024x}"
            if namespace in used_names:
                raise ValueError("project namespace collision")
            used_names.add(namespace)
            lang = randomizer.choices(LANGUAGES, weights=(40, 30, 30))[0]
            outputs.append(_episode(private_seed, _id(randomizer), namespace, split, lang,
                                    sorted(group), absent[index], bench, purpose == "supplementary"))
    return outputs


def development_roster(generated, *, b2_applicable):
    """Pre-results inventory from the generator's full development roster source."""
    if (set(b2_applicable) != {row["episode"] for row in generated}
            or any(type(value) is not bool for value in b2_applicable.values())):
        raise ValueError("supply the pre-results B2 fit decision for every development episode")
    return [{**row, "b2_applicable": b2_applicable[row["episode"]]} for row in generated]


def validate_question_locators(public, oracle):
    """Check each locator in its prompt and on a distinct, captured day in the transcript."""
    events = {row.get("id"): row for row in public["events"]}
    transcript = {turn["capture_event"]: turn["text"] for session in public["sessions"]
                  for turn in session["turns"] if turn.get("capture_event")}
    checked = 0
    for question, answer in zip([*public["questions"], *public.get("commands", [])],
                                [*oracle["answers"], *oracle.get("command_keys", [])], strict=True):
        for part, key in zip(question["parts"], answer["parts"], strict=True):
            locator = events[key["locator_event"]]
            origin = (key["near_miss_event"] if key["value"] is None
                      else key["bundles"][0][0]["event"])
            phrases = (part["subject_phrase"], part["field_phrase"])
            text = locator["arguments"]["text"]
            if (key["subject"] not in text or locator["day"] == events[origin]["day"]
                    or transcript.get(locator["id"]) != text
                    or any(phrase not in part["prompt"] or phrase not in text for phrase in phrases)):
                raise ValueError("a question part lacks distinct captured locator evidence in the transcript")
            if key["value"] is None:
                near_miss = events[origin]["arguments"]["text"]
                if (part["field_phrase"] not in near_miss or key["subject"] not in near_miss
                        or transcript.get(origin) != near_miss):
                    raise ValueError("an absence part lacks its captured near miss")
            checked += 1
    return checked


def audit_sheet(pairs, *, seed, size):
    """A random episode sample with minimum per-class and language coverage."""
    randomizer = rng(seed, "plant audit")
    if len({oracle["version"] for _, oracle in pairs}) != 1:
        raise ValueError("audit each generator version separately")
    population = []
    for public, _ in pairs:
        classes = {q["class"] for q in [*public["questions"], *public.get("commands", [])]}
        population.append(classes | {public["language"]})
    required = set(LANGUAGES) | {cls for _, cls in CATEGORIES.values()}
    if any(public.get("commands") for public, _ in pairs):
        required.add("mutating_command")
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
        for question, key in zip([*public["questions"], *public.get("commands", [])],
                                 [*oracle["answers"], *oracle.get("command_keys", [])], strict=True):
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


def roster_entry(public, oracle, *, void):
    return {"episode": public["episode"], "split": public["split"],
            "independence": oracle["independence"], "language": public["language"], "void": void,
            "questions": {q["category"]: len(q["parts"]) for q in public["questions"]},
            "question_ids": {q["category"]: q["id"] for q in public["questions"]},
            "absent_categories": [q["category"] for q, answer in zip(public["questions"], oracle["answers"], strict=True)
                                  if answer["verdict"] == "absent"]}


def write_stores(public_dir, oracle_dir, pairs, *, questions_dir, seed, configuration):
    from .isolation import check_leaks, separate

    public_dir, oracle_dir = separate(public_dir, oracle_dir)
    questions_dir, _ = separate(questions_dir, oracle_dir)
    separate(public_dir, questions_dir)
    public_dir.mkdir(mode=0o700)
    oracle_dir.mkdir(mode=0o700)
    questions_dir.mkdir(mode=0o700)
    available, approved_questions, assessed, roster = [], [], [], []
    for public, oracle in pairs:
        validate_question_locators(public, oracle)
        leak = check_leaks(public, oracle)
        assessed.append({"reference": oracle, "public_digest": digest(public), "leak": leak,
                         **({"void_input": public} if leak["void"] else {})})
        roster.append(roster_entry(public, oracle, void=leak["void"]))
        if not leak["void"]:
            fields = ("questions", "bench_queries", "commands")
            available.append({name: value for name, value in public.items() if name not in fields})
            approved_questions.append({"episode": public["episode"], **{name: public[name] for name in fields}})
    versions = {row["reference"]["version"] for row in assessed}
    if len(versions) != 1:
        raise ValueError("write exactly one nonempty generator version per store")
    write(oracle_dir / "oracle.json", {"version": versions.pop(), "seed": seed,
                                       "configuration": configuration, "episodes": assessed,
                                       "roster_source": roster})
    write(public_dir / "episodes.json", available)
    write(questions_dir / "questions.json", approved_questions)
