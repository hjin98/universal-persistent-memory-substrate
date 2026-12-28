"""F-PLANT synthetic conversation, capture replay and private reference (§§6.1, 6.3, 6.6, 6.9)."""
from __future__ import annotations

import math
import uuid
from datetime import date, timedelta
from pathlib import Path

from . import phrasebank
from .records import LANGUAGES, canonical, digest, rng, unique_index, write_bytes

GENERATOR = "f-plant/5"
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
ABSENCE = "absence_and_abstention"
# Evidence 1.90 §6.6: every absence question is absent; in each other category this share is, drawn independently.
ABSENT_PERCENT = 30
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


# Evidence 1.90 §6.6: every category draws its field, a column, from this one list. The notes of every subject name
# both columns and all their entries, so neither wording tells whether a column was filled. A question's
# entry name shares no word with a source label of the phrase bank, so its wording points at none.
COLUMNS = (("pilot column", "试点栏"), ("full rollout column", "全面上线栏"))
FIRST_ENTRY = ("first entry", "首次登记")
VALID_ENTRY = ("valid entry", "有效登记")


def _study_note(names, column, phase, loc, candidate):
    label, alias = names
    if loc:
        note = (f"\n\n{label} 也归在{alias}。交接目录有{COLUMNS[0][1]}和{COLUMNS[1][1]}，"
                f"每栏可放{FIRST_ENTRY[1]}、演练记录和{VALID_ENTRY[1]}。")
        if phase == "proposal":
            note += f"另有人提议把{candidate}填进{COLUMNS[1 - column][1]}，尚待核对。"
    else:
        note = (f"\n\n{label} is filed under {alias}. The handoff index has a {COLUMNS[0][0]} and a {COLUMNS[1][0]}. "
                f"Each has room for a {FIRST_ENTRY[0]}, a trial record and a {VALID_ENTRY[0]}.")
        if phase == "proposal":
            note += f" Someone floated {candidate} for the {COLUMNS[1 - column][0]} as well. It still needs review."
    return note


def _long_context(count, budget, note, names, loc, phase):
    """Follow-ups that hold the budget with the note. Given names, each paragraph names the subject."""
    subject = f" for {names[0]} ({names[1]})" if names and not loc else f"，{names[0]}，{names[1]}" if names else ""
    paragraphs, held = [], count(note.strip())
    while held < budget:
        offset = len(paragraphs)
        detail = phrasebank.DETAILS[(offset + phase) % len(phrasebank.DETAILS)][loc]
        paragraph = (f"交接补记（第{offset + 1}项{subject}）：" if loc else
                     f"Handoff follow-up {offset + 1}{subject}. ") + detail
        held += count(paragraph)
        paragraphs.append("\n\n" + paragraph)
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
        study = "column" in fact
        if study:
            field = COLUMNS[fact["column"]][loc]
        value = fact["prior"] if previous else fact["value"]
        key = {"part": number, "value": value, "bundles": [[evidence]],
               "subject": label, "locator_event": locator["event"]}
        if missing:
            if not study:
                field = ABSENT_FIELDS[fact["missing_slots"][slot]][0][loc]
            key.update(value=None, bundles=[], locator_event=fact["prior_span"]["event"],
                       near_miss_event=fact["proposal_event"])
        prompt = (f"记录里为{subject}定下的{field}是什么？" if loc else
                  f"What did the record establish as the {field} for {subject}?")
        entry = (FIRST_ENTRY if previous else VALID_ENTRY)[loc]
        if study:
            prompt = (f"记录在{field}里为{subject}定下的{entry}是什么？" if loc else
                      f"What did the record establish as the {entry} in the {field} for {subject}?")
        if category == "cold_start_orientation" and number == 1:
            prompt = ("我刚接手这个项目。" if loc else "I'm new to this project. ") + prompt
        elif category == "continuation" and number == 1:
            prompt = ("我回来接着交接。" if loc else "I'm picking up the handoff. ") + prompt
        parts.append({"part": number, "prompt": prompt, "subject_form": form,
                      "subject_phrase": phrase, "field_phrase": field, **({"entry_phrase": entry} if study else {})})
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
            field = (FIRST_ENTRY if "column" in fact else FIELDS[kind][0])[loc]
            text = (f"Correct the {field} for {subject} to {fact['value']}." if not loc else
                    f"把 {subject} {field}修正为{fact['value']}。")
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
    field_random = rng(seed, "study fields and prose")
    if study and ABSENCE in categories:
        # Any kind another category asks about, so that no kind of statement belongs to absent answers.
        kinds[categories.index(ABSENCE)] = field_random.choice([kind for kind in KINDS if kind != "deletion"])
    if qualification:
        kinds.extend(kind for kind in ("correction", "deletion") if kind not in kinds)
    missing = {j for i, category in enumerate(categories) if category in absent
               for j in (i, extras.get(category, i))}
    missing_slots = {}
    for i, category in enumerate(categories):
        if category in absent and not study:
            if category in extras:
                selected = randomizer.sample(range(len(ABSENT_FIELDS)), 2)
                missing_slots[i], missing_slots[extras[category]] = selected[:1], selected[1:]
            else:
                width = 2 if category in {"update_and_correction", "temporal_reasoning"} else 1
                missing_slots[i] = randomizer.sample(range(len(ABSENT_FIELDS)), width)
    columns = [field_random.randrange(2) for _ in range(count)] if study else []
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
                column = columns[i] ^ int(i in missing)
                field_label = COLUMNS[column][loc]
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
            # A bench target omits the subject's other name, which its paraphrase query uses.
            names = None if bench and phase == "signed" else (label, _aliases(subject)[locator_loc])
            if names:
                note = (_study_note(names, column, phase, locator_loc, value) if study else
                        _locator_note(subject, label, kind, phase, missing_slots.get(i, ()), locator_loc))
            if i in long_subjects:
                # The captures that name the subject share the required exposure.
                divisor = 3 if bench else 4
                note += _long_context(tokenizer.count, math.ceil(2 * context_budget / divisor),
                                      note, names, locator_loc, j)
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
                      "thread_spans": thread, "stages": seen,
                      "proposal_event": thread[seen.index("proposal")]["event"],
                      "trial_span": thread[seen.index("trial")],
                      **({"column": columns[i]} if study else {"missing_slots": missing_slots.get(i, [])})})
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


def study_episode_seed(seed, stream, split, index):
    return int(digest([seed, GENERATOR, stream, split, index]), 16)


def episodes(seed, *, development, held_out, category_minimum=0, bench=False, purpose="comparative",
             context_budget=None, tokenizer_path=None, historical_fixture=False):
    """Independent streams and a unique subject namespace for each purpose and episode."""
    if not isinstance(purpose, str) or not purpose.strip() or type(category_minimum) is not int or category_minimum < 0:
        raise ValueError("invalid generator purpose or category minimum")
    if type(seed) is not int or seed.bit_length() < 128 or seed < 0:
        raise ValueError("supply a nonnegative master seed with at least 128 random bits")
    if context_budget is None and not historical_fixture:
        raise ValueError("generation requires the declared context budget")
    if context_budget is not None:
        if historical_fixture:
            raise ValueError("historical fixtures cannot claim a study context budget")
        if category_minimum:
            raise ValueError("independent study draws cannot be quota-filled")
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
                private_seed = study_episode_seed(seed, stream, split, index)
                draw = rng(private_seed, "independent episode draw")
                group = sorted(draw.sample(categories, draw.randint(1, 3)))
                absent = {category for category in group
                          if category == ABSENCE or draw.randrange(100) < ABSENT_PERCENT}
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
    indexed = unique_index(generated, lambda row: row.get("episode"), "generated episode")
    if (set(b2_applicable) != indexed.keys()
            or any(type(value) is not bool for value in b2_applicable.values())):
        raise ValueError("supply the pre-results B2 fit decision for every development episode")
    return [{**row, "b2_applicable": b2_applicable[row["episode"]]} for row in generated]


def episode_pairs(pairs):
    indexed = unique_index(pairs, lambda pair: pair[0].get("episode"), "public episode")
    for episode, (public, oracle) in indexed.items():
        if episode != oracle.get("episode"):
            raise ValueError("public episode and oracle identities differ")
        yield public, oracle


def question_keys(questions, answers):
    """Reconcile question and part identities, in public question and part order."""
    public = unique_index(questions, lambda row: row.get("id"), "question")
    private = unique_index(answers, lambda row: row.get("question"), "answer key")
    if public.keys() != private.keys():
        raise ValueError("answer keys differ from the question inventory")
    for identity, question in public.items():
        key = private[identity]
        parts = unique_index(question["parts"], lambda row: row.get("part"), "question part")
        answer_parts = unique_index(key["parts"], lambda row: row.get("part"), "answer part")
        if not parts or parts.keys() != answer_parts.keys():
            raise ValueError("answer parts differ from the question part inventory")
        yield question, {**key, "parts": [answer_parts[part] for part in parts]}


def _episode_questions(public, oracle):
    questions = [*public["questions"], *public.get("commands", [])]
    unique_index(questions, lambda row: row.get("id"), "episode question")
    yield from question_keys(public["questions"], oracle["answers"])
    yield from question_keys(public.get("commands", []), oracle.get("command_keys", []))


def validate_question_locators(public, oracle):
    """Check each locator in its prompt and on a distinct, captured day in the transcript."""
    events = unique_index(public["events"], lambda row: row.get("id"), "capture event")
    transcript = unique_index((turn for session in public["sessions"] for turn in session["turns"]
                               if turn.get("capture_event")), lambda row: row["capture_event"], "transcript capture")
    checked = 0
    for question, answer in _episode_questions(public, oracle):
        for part, key in zip(question["parts"], answer["parts"], strict=True):
            locator = events[key["locator_event"]]
            origin = (key["near_miss_event"] if key["value"] is None
                      else key["bundles"][0][0]["event"])
            phrases = [part[name] for name in ("subject_phrase", "field_phrase", "entry_phrase") if name in part]
            text = locator["arguments"]["text"]
            if (key["subject"] not in text or locator["day"] == events[origin]["day"]
                    or transcript.get(locator["id"], {}).get("text") != text
                    or any(phrase not in part["prompt"] or phrase not in text for phrase in phrases)):
                raise ValueError("a question part lacks distinct captured locator evidence in the transcript")
            if key["value"] is None:
                near_miss = events[origin]["arguments"]["text"]
                if (part["field_phrase"] not in near_miss or key["subject"] not in near_miss
                        or transcript.get(origin, {}).get("text") != near_miss):
                    raise ValueError("an absence part lacks its captured near miss")
            checked += 1
    return checked


def audit_sheet(pairs, *, seed, size):
    """A random episode sample with minimum per-class and language coverage."""
    pairs = list(episode_pairs(pairs))
    randomizer = rng(seed, "plant audit")
    if len({oracle["version"] for _, oracle in pairs}) != 1:
        raise ValueError("audit each generator version separately")
    population = []
    for public, oracle in pairs:
        classes = {q["class"] for q, _ in _episode_questions(public, oracle)}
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
        event_by_id = unique_index(public["events"], lambda row: row.get("id"), "audit event")
        for question, key in _episode_questions(public, oracle):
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
    reviewed = unique_index(sheet["items"], lambda row: (row["episode"], row["question"]["id"]), "audit item")
    if any(episode != public["episode"] for episode, public in sheet["episodes"].items()):
        raise ValueError("audit episode key differs from the public episode identity")
    expected = unique_index(
        ((episode, question) for episode, public in sheet["episodes"].items()
         for question in [*public["questions"], *public.get("commands", [])]),
        lambda pair: (pair[0], pair[1]["id"]), "audit source question")
    if (reviewed.keys() != expected.keys() or len(sheet["episodes"]) != sheet["size"]
            or any(row["question"] != expected[key][1] or row["key"]["question"] != key[1]
                   or row["language"] != sheet["episodes"][key[0]]["language"]
                   for key, row in reviewed.items())):
        raise ValueError("audit items differ from the sampled episode inventory")
    if ({row["language"] for row in reviewed.values()} != set(LANGUAGES)
            or not {cls for _, cls in CATEGORIES.values()} <= {row["question"]["class"] for row in reviewed.values()}):
        raise ValueError("audit is missing required language or class coverage")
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
    questions = list(question_keys(public["questions"], oracle["answers"]))
    unique_index(public["questions"], lambda row: row.get("category"), "episode category")
    return {"episode": public["episode"], "split": public["split"],
            "independence": oracle["independence"], "language": public["language"], "void": void,
            "questions": {q["category"]: len(q["parts"]) for q in public["questions"]},
            "question_ids": {q["category"]: q["id"] for q in public["questions"]},
            "absent_categories": [q["category"] for q, answer in questions
                                  if answer["verdict"] == "absent"]}


def write_stores(public_dir, oracle_dir, pairs, *, questions_dir, seed, configuration):
    from .isolation import check_leaks, separate

    pairs = list(episode_pairs(pairs))
    public_dir, oracle_dir = separate(public_dir, oracle_dir)
    questions_dir, _ = separate(questions_dir, oracle_dir)
    separate(public_dir, questions_dir)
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
    stores = {oracle_dir / "oracle.json": {"version": versions.pop(), "seed": seed,
                                          "configuration": configuration, "episodes": assessed,
                                          "roster_source": roster},
              public_dir / "episodes.json": available,
              questions_dir / "questions.json": approved_questions}
    payloads = {path: canonical(value) + b"\n" for path, value in stores.items()}
    created = []
    try:
        for path in payloads:
            path.parent.mkdir(mode=0o700)
            created.append(path.parent)
    except OSError:
        for directory in reversed(created):
            directory.rmdir()
        raise
    for path, raw in payloads.items():
        write_bytes(path, raw)
