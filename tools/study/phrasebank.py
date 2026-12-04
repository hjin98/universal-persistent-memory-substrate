"""Fixed bilingual phrase data and context notes for F-PLANT."""
from pathlib import Path

from .records import digest

BANK = {language: tuple((Path(__file__).with_name("phrases") / f"{language}.txt").read_text(
    encoding="utf-8").splitlines()) for language in ("en", "zh", "mixed")}
# Every neutral wrapper is available for every status. Provenance identifies its role.
RECORDS = {
    "old": (("the superseded sheet", "the earlier version", "the archived handoff"),
            ("作废的表", "之前那版", "旧交接单")),
    "proposal": (("the open proposal", "the options still on the table", "the unapproved draft"),
                 ("讨论中的提议", "待定选项", "还没批的草稿")),
    "trial": (("the rehearsal journal", "the trial notes", "the test team's log"),
              ("演练记录", "试走笔记", "测试组的日志")),
    "reported": (("the unverified account from the other shift", "the report nobody has confirmed",
                  "a colleague's account we still need to verify"),
                 ("另一班转述的未核实消息", "等复核的报告", "还待查证的同事说法")),
    "signed": (("the handoff we approved", "the current release ledger", "the accepted update"),
               ("通过的交接单", "现行发布簿", "采纳的更新")),
}

DETAILS = (
    ("I moved the screenshots to the access-controlled folder and checked that the links still work.",
     "我把截图移到有访问限制的目录了，顺手检查了一遍链接。"),
    ("Please leave the raw console output attached to the ticket so the next shift can compare the timestamps.",
     "请把控制台原始输出留在工单附件里，下一班还要对照时间。"),
    ("I put the verification checklist beside the annotated diagram, where we can reach both during handoff.",
     "核对清单放到有标注的图旁边了，交接时两份都能随手打开。"),
    ("We can collect the other comments in the morning instead of keeping everyone on the call.",
     "剩下的意见明早再收，今天不用让大家一直挂在电话上。"),
    ("The screen recording stops before the review, so use it for navigation and ask the shift for review notes.",
     "录屏到评审前就结束了，找页面可以看录屏，评审细节还要问当班同事。"),
    ("The old attachments are read-only now. I left the editable copies in the shared working folder.",
     "旧附件已经只读了，可以改的副本我留在共用工作目录里。"),
)

IDENTITY = digest([BANK, RECORDS, DETAILS])
