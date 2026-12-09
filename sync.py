#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
把腾讯文档表格「同步知识库」同步为 MkDocs 的 Markdown 页面。

设计要点：
- 只读取指定的 file_id / sheet_id，不做任何范围外的访问。
- 每次按表格当前内容整份重建页面（表格删行，页面也跟着删）。
- 表格与页面内容一致时不改动文件，避免产生空的 commit。
- 只用 Python 标准库，Actions 里不需要额外 pip install。
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

# ----------------------------------------------------------------------------
# 配置
# ----------------------------------------------------------------------------
FILE_ID = "GLzAgyPqsxsr"      # 表格 file_id
SHEET_ID = "BB08J2"           # 工作表 sheet_id
MAX_ROW = 200
MAX_COL = 26

# 输出位置：MkDocs 项目默认读 docs/ 目录
REPO_ROOT = Path(__file__).resolve().parent
OUTPUT = REPO_ROOT / "docs" / "knowledge.md"

PAGE_TITLE = "同步知识库"

# 表格列顺序（第 0 列表头必须是「编号」，否则视为表头错位）
EXPECTED_FIRST_HEADER = "编号"

# 每行 md 的字段展示顺序：(表格列名, md 中的标签)
FIELD_ORDER = [
    ("名称", "名称"),
    ("类别", "类别"),
    ("子类别（有则填）", "子类别"),
    ("概要", "概要"),
    ("链接", "链接"),
    ("创建人", "创建人"),
    ("创建日期", "创建日期"),
    ("推荐度（10分记）", "推荐度"),
    ("备注", "备注"),
]


def log(msg: str) -> None:
    print(f"[sync] {msg}", file=sys.stderr)


def die(msg: str, code: int = 1) -> "NoReturn":  # type: ignore[valid-type]
    log(f"ERROR: {msg}")
    sys.exit(code)


# ----------------------------------------------------------------------------
# 通过 mcporter 读取表格
# ----------------------------------------------------------------------------
def find_mcporter() -> str:
    """定位 mcporter 可执行文件（兼容 Windows 的 .cmd / .exe）。"""
    candidates = ["mcporter"]
    if os.name == "nt":
        candidates += ["mcporter.cmd", "mcporter.exe", "mcporter.bat"]

    for name in candidates:
        found = shutil.which(name)
        if found:
            return found

    die("找不到 mcporter 命令，请确认已 npm install -g mcporter@0.8.1")
    raise AssertionError("unreachable")


def call_mcporter(tool: str, args: dict) -> dict:
    """调用 mcporter，返回解析后的 JSON。"""
    cfg = Path.home() / ".mcporter" / "mcporter.json"
    if not cfg.exists():
        die(f"未找到 mcporter 配置：{cfg}（请先在 workflow 里执行 mcporter config add）")

    cmd = [
        find_mcporter(),
        "call",
        "tencent-docs",
        tool,
        "--args",
        json.dumps(args, ensure_ascii=False),
    ]
    log(f"calling {tool} {json.dumps(args, ensure_ascii=False)}")

    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=180,
        )
    except FileNotFoundError:
        die("找不到 mcporter 命令，请确认已 npm install -g mcporter@0.8.1")
    except subprocess.TimeoutExpired:
        die(f"调用 {tool} 超时（180s）")

    combined = (proc.stdout or "") + (proc.stderr or "")

    # Token 过期 / 鉴权失败：明确报出来，让 job 失败并触发 GitHub 通知
    if "400006" in combined:
        die("Token 鉴权失败（400006），腾讯文档 Token 可能已过期，请更新 TENCENT_DOCS_TOKEN")
    if "400007" in combined:
        die("VIP 权限不足（400007）")
    if "400008" in combined:
        die("积分不足（400008）")

    if proc.returncode != 0:
        die(f"{tool} 调用失败 (exit={proc.returncode})\n{combined[:2000]}")

    # mcporter 的 stdout 是 JSON
    text = (proc.stdout or "").strip()
    if not text:
        die(f"{tool} 没有返回内容\n{combined[:2000]}")
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        die(f"{tool} 返回的不是合法 JSON：{exc}\n{text[:2000]}")


def fetch_rows() -> list[list[str]]:
    """读取整张表，返回二维字符串数组。"""
    data = call_mcporter(
        "sheet.get_cell_data",
        {
            "file_id": FILE_ID,
            "sheet_id": SHEET_ID,
            "end_row": MAX_ROW,
            "end_col": MAX_COL,
            "include_formula": True,
        },
    )

    err = data.get("error")
    if err:
        die(f"表格接口返回错误：{err}")

    cells = data.get("cells") or []
    if not cells:
        die("表格没有任何单元格数据")

    max_row = max(int(c.get("row", 0)) for c in cells)
    max_col = max(int(c.get("col", 0)) for c in cells)

    grid = [["" for _ in range(max_col + 1)] for _ in range(max_row + 1)]
    for c in cells:
        r = int(c.get("row", 0))
        col = int(c.get("col", 0))
        value = c.get("string_value") or ""
        if not value:
            num = c.get("number_value") or ""
            if num:
                # 整数显示为整数，避免 1.0 这种
                try:
                    f = float(num)
                    value = str(int(f)) if f.is_integer() else str(f)
                except (TypeError, ValueError):
                    value = str(num)
        grid[r][col] = str(value).strip()

    return grid


# ----------------------------------------------------------------------------
# 生成 Markdown
# ----------------------------------------------------------------------------
def render(grid: list[list[str]]) -> str:
    if not grid:
        die("表格为空")

    header = grid[0]
    if not header or header[0] != EXPECTED_FIRST_HEADER:
        die(f"表头首列应为「{EXPECTED_FIRST_HEADER}」，实际为「{header[0] if header else ''}」，"
            f"表格结构可能已变更，请检查 FIELD_ORDER")

    # 列名 -> 列索引
    col_index: dict[str, int] = {}
    for i, name in enumerate(header):
        if name and name not in col_index:
            col_index[name] = i

    for col_name, _label in FIELD_ORDER:
        if col_name not in col_index:
            log(f"WARN: 表格中找不到列「{col_name}」，该字段将留空")

    id_col = col_index.get("编号", 0)

    entries: list[list[str]] = []
    for row in grid[1:]:
        if not any(str(v).strip() for v in row):
            continue  # 跳过空行
        entries.append(row)

    out: list[str] = []
    out.append(f"# {PAGE_TITLE}")
    out.append("")
    out.append(f"共 **{len(entries)}** 条记录。")
    out.append("")
    out.append(
        "> 本页面由 GitHub Actions 从腾讯文档表格自动生成，请勿手工编辑——"
        "下次同步会被覆盖。"
    )
    out.append("")

    if not entries:
        out.append("_暂无记录。_")
        out.append("")
        return "\n".join(out)

    for row in entries:
        entry_id = str(row[id_col]).strip() if id_col < len(row) else ""
        title = entry_id or "未命名"
        out.append(f"## {title}")
        out.append("")
        for col_name, label in FIELD_ORDER:
            idx = col_index.get(col_name)
            if idx is None or idx >= len(row):
                continue
            value = str(row[idx]).strip()
            if not value:
                continue
            # 链接列：如果本身就是 URL，用 Markdown 链接语法
            if col_name == "链接" and value.startswith(("http://", "https://")):
                out.append(f"- **{label}**：[{value}]({value})")
            else:
                # 内容里的换行统一成空格，避免破坏列表结构
                value = value.replace("\r\n", " ").replace("\n", " ").strip()
                out.append(f"- **{label}**：{value}")
        out.append("")

    return "\n".join(out).rstrip() + "\n"


# ----------------------------------------------------------------------------
# 主流程
# ----------------------------------------------------------------------------
def main() -> int:
    grid = fetch_rows()
    content = render(grid)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    old = None
    if OUTPUT.exists():
        old = OUTPUT.read_text(encoding="utf-8")

    if old == content:
        log(f"{OUTPUT} 内容无变化，跳过写入")
        return 0

    OUTPUT.write_text(content, encoding="utf-8", newline="\n")
    log(f"已写入 {OUTPUT}（{len(content)} 字节）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
