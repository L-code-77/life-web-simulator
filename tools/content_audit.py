# -*- coding: utf-8 -*-
"""内容审计 CLI： python -X utf8 tools/content_audit.py [--json]

退出码 0 表示没有 error；warn 不影响退出码。
"""
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "backend"))

from content.audit import run_audit  # noqa: E402


def main():
    report = run_audit()
    if "--json" in sys.argv:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        counts = report["counts"]
        print("事件：主池 %d / 阶段 %d / 体系兜底 %d" %
              (counts["main"], counts["stage"], counts["fallback"]))
        print("错误：%d    警告：%d" % (len(report["errors"]), len(report["warnings"])))
        for item in report["errors"][:50]:
            print("  [ERROR] %s  %s" % (item["event"], item["message"]))
        for item in report["warnings"][:20]:
            print("  [WARN ] %s  %s" % (item["event"], item["message"]))
        if len(report["errors"]) > 50:
            print("  ... 其余 %d 条错误" % (len(report["errors"]) - 50))
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
