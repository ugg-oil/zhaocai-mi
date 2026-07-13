#!/usr/bin/env python3
"""Generate 招财咪 vs PanBar competitor analysis Word document."""

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from pathlib import Path


def set_cell_shading(cell, color_hex: str):
    shading = cell._element.get_or_add_tcPr()
    shd = shading.makeelement(
        qn("w:shd"),
        {qn("w:fill"): color_hex, qn("w:val"): "clear"},
    )
    shading.append(shd)


def add_heading(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.name = "PingFang SC"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "PingFang SC")
    return h


def add_para(doc, text, bold=False, size=11):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.font.name = "PingFang SC"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "PingFang SC")
    run.bold = bold
    return p


def add_bullet(doc, text):
    p = doc.add_paragraph(text, style="List Bullet")
    for run in p.runs:
        run.font.size = Pt(11)
        run.font.name = "PingFang SC"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "PingFang SC")
    return p


def add_table(doc, headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = h
        set_cell_shading(hdr[i], "E8F4FD")
        for p in hdr[i].paragraphs:
            for run in p.runs:
                run.bold = True
                run.font.size = Pt(10)
                run.font.name = "PingFang SC"
                run._element.rPr.rFonts.set(qn("w:eastAsia"), "PingFang SC")
    for ri, row in enumerate(rows):
        cells = table.rows[ri + 1].cells
        for ci, val in enumerate(row):
            cells[ci].text = str(val)
            for p in cells[ci].paragraphs:
                for run in p.runs:
                    run.font.size = Pt(10)
                    run.font.name = "PingFang SC"
                    run._element.rPr.rFonts.set(qn("w:eastAsia"), "PingFang SC")
    if col_widths:
        for i, w in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = Inches(w)
    doc.add_paragraph()
    return table


def main():
    doc = Document()

    title = doc.add_heading("招财咪 vs PanBar 竞品分析报告", 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in title.runs:
        run.font.name = "PingFang SC"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "PingFang SC")

    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for text in ["版本：v1.0", "日期：2026-07-13", "分析对象：招财咪（本项目） vs PanBar"]:
        run = meta.add_run(text + "    ")
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
        run.font.name = "PingFang SC"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "PingFang SC")
    doc.add_paragraph()

    # 1
    add_heading(doc, "1. 报告摘要", 1)
    add_para(
        doc,
        "PanBar 是一款 macOS 菜单栏轻量盯盘工具，将 A / 港 / 美三市行情以滚动 ticker 形式展示，"
        "支持持仓盈亏、大盘指数、价格预警等功能，强调「不抢屏幕、完全本地、无广告」。"
        "招财咪同样是 macOS 原生 A 股行情工具，但以桌面像素猫咪为载体，"
        "聚焦单只股票的情感化展示，涨跌与猫咪动画联动。"
    )
    add_para(doc, "核心结论：", bold=True)
    add_bullet(doc, "两者同属 macOS 轻量盯盘赛道，技术栈均为 Swift 原生，目标用户高度重叠（A 股个人投资者）")
    add_bullet(doc, "PanBar 在功能完整度、多市场支持、预警、持仓管理上全面领先，是「专业轻量盯盘」代表")
    add_bullet(doc, "招财咪在情感化体验、桌面宠物形态、单股聚焦上形成差异化，是「情感化盯盘宠物」代表")
    add_bullet(doc, "两者存在功能替代可能：若用户只需看行情，PanBar 更实用；若用户想要「有温度的盯盘」，招财咪更独特")
    add_bullet(doc, "招财咪不应在功能广度上与 PanBar 竞争，应强化宠物 + 单股情感反馈的垂直定位")

    # 2
    add_heading(doc, "2. 竞品基本信息", 1)
    add_table(
        doc,
        ["维度", "招财咪", "PanBar"],
        [
            ["产品名称", "招财咪", "PanBar"],
            ["仓库/主页", "zhaocai-mi（个人项目）", "github.com/TNT-Likely/PanBar"],
            ["开源协议", "待定（计划可能开源）", "MIT"],
            ["平台", "macOS 13+（Apple Silicon 为主）", "macOS 13+"],
            ["技术栈", "Swift + SwiftUI + AppKit", "Swift 5.9+ + AppKit"],
            ["交付形态", ".app 本地打包", "DMG（Apple 公证）/ 源码构建"],
            ["UI 形态", "桌面悬浮窗 + 菜单栏", "菜单栏 ticker + 下拉面板"],
            ["核心定位", "情感化 A 股单股盯盘宠物", "多市场轻量菜单栏盯盘"],
            ["目标用户", "盯一只票的 personal 投资者", "有自选股/持仓的 Mac 投资者"],
            ["当前成熟度", "MVP v1.0（个人试用）", "正式版，CI/CD，有 Release"],
            ["社区/下载", "个人使用", "GitHub Release + 下载统计"],
        ],
        col_widths=[1.5, 2.25, 2.25],
    )

    # 3
    add_heading(doc, "3. 产品定位对比", 1)
    add_heading(doc, "3.1 招财咪定位", 2)
    add_para(
        doc,
        "招财咪 = 桌面像素猫 + 单只 A 股行情。用户选定一只股票，猫咪旁边常驻显示名称、现价、涨跌幅；"
        "涨则猫咪开心，跌则难过。默认半透明点击穿透，需要时再激活操作。"
        "适合「我只盯这一只票，想要一点陪伴感」的场景。"
    )
    add_heading(doc, "3.2 PanBar 定位", 2)
    add_para(
        doc,
        "PanBar = 菜单栏滚动 ticker + 紧凑面板。把 A / 港 / 美三市自选股价格塞进菜单栏一行文字，"
        "点开面板看持仓盈亏、大盘指数、价格预警。强调极致轻量、完全本地、隐私优先、无广告。"
        "适合「我有若干自选股/持仓，需要随时扫一眼」的场景。"
    )
    add_heading(doc, "3.3 定位差异", 2)
    add_table(
        doc,
        ["维度", "招财咪", "PanBar"],
        [
            ["产品隐喻", "我的桌面招财猫帮我盯票", "菜单栏行情滚动条"],
            ["信息密度", "低（单股 3 字段）", "高（多股 + 盈亏 + 指数）"],
            ["情感化", "强（猫咪 + 涨跌动画）", "无（纯数据）"],
            ["屏幕占用", "桌面悬浮区域", "仅菜单栏（几乎零占用）"],
            ["市场范围", "A 股", "A / 港 / 美"],
        ],
        col_widths=[1.5, 2.25, 2.25],
    )

    # 4
    add_heading(doc, "4. 功能对比矩阵", 1)
    add_table(
        doc,
        ["功能模块", "招财咪", "PanBar", "对比说明"],
        [
            ["A 股实时行情", "✅ 单股", "✅ 多股", "PanBar 支持自选股列表"],
            ["港股 / 美股", "❌", "✅", "PanBar 多市场"],
            ["涨跌幅展示", "✅ 涨红跌绿", "✅ 可配置配色", "均支持 A 股惯例"],
            ["持仓盈亏", "❌", "✅", "PanBar 核心功能"],
            ["大盘指数", "❌", "✅ 8 个预置", "PanBar 独有"],
            ["价格预警", "❌", "✅ 多条件", "PanBar 独有"],
            ["股票搜索", "✅ 代码/名称", "✅ 中文/拼音/代码", "PanBar 更完善"],
            ["数据源", "新浪 / 东财", "腾讯 / 东财 / Yahoo / Finnhub", "PanBar 可配置"],
            ["刷新策略", "盘中 3s / 休市 1h", "实时滚动", "PanBar 更及时"],
            ["桌面宠物", "✅ 像素猫", "❌", "招财咪独有"],
            ["涨跌情感动画", "✅", "❌", "招财咪独有"],
            ["菜单栏 ticker", "❌", "✅ 滚动", "PanBar 核心 UI"],
            ["悬浮窗", "✅", "❌", "招财咪独有"],
            ["点击穿透", "✅", "—", "招财咪桌面特性"],
            ["隐私模式", "❌", "✅ 录屏自动遮蔽", "PanBar 独有"],
            ["数据备份", "UserDefaults", "✅ JSON 全量备份", "PanBar 更完善"],
            ["多语言", "中文", "✅ 中/英", "PanBar 更完善"],
            ["快捷键", "❌", "✅ 可自定义", "PanBar 独有"],
            ["Apple 公证", "❌", "✅", "PanBar 安装体验更好"],
            ["完全本地/无埋点", "✅", "✅ SQLite 本地", "均强调隐私"],
        ],
        col_widths=[1.3, 0.85, 0.85, 2.5],
    )

    # 5
    add_heading(doc, "5. 技术架构对比", 1)
    add_table(
        doc,
        ["技术维度", "招财咪", "PanBar"],
        [
            ["语言", "Swift 6", "Swift 5.9+"],
            ["UI", "SwiftUI + AppKit", "AppKit（菜单栏 + 面板）"],
            ["窗口", "KeyablePanel 透明悬浮", "NSStatusBar + 下拉面板"],
            ["动画", "PNG 精灵帧 + Timer", "无（纯数据 UI）"],
            ["数据存储", "UserDefaults", "SQLite"],
            ["行情接口", "新浪 hq.sinajs.cn / 东财 suggest", "腾讯 smartbox / 东财 / Yahoo / Finnhub"],
            ["构建", "SwiftPM + build_app.sh", "XcodeGen + Makefile"],
            ["CI/CD", "无", "GitHub Actions"],
            ["代码签名", "无", "Apple Developer ID 公证"],
        ],
        col_widths=[1.5, 2.25, 2.25],
    )
    add_para(doc, "技术评价：", bold=True)
    add_bullet(doc, "PanBar 工程化更成熟：CI、公证 DMG、SQLite、多数据源降级")
    add_bullet(doc, "招财咪技术复杂度在透明窗口交互（点击穿透、焦点、面板），而非行情业务")
    add_bullet(doc, "两者均选 Swift 原生，性能和系统集成优于 Web/Electron 方案")

    # 6
    add_heading(doc, "6. 用户体验对比", 1)
    add_table(
        doc,
        ["体验维度", "招财咪", "PanBar", "优势方"],
        [
            ["屏幕占用", "桌面一块悬浮区域", "仅菜单栏一行", "PanBar"],
            ["信息获取效率", "低（单股）", "高（多股滚动）", "PanBar"],
            ["情感/趣味", "高（猫咪动画）", "无", "招财咪"],
            ["上手难度", "低", "中（功能多）", "招财咪"],
            ["安装信任度", "需手动允许", "Apple 公证", "PanBar"],
            ["盯一只票", "✅ 专注", "需配置自选", "招财咪"],
            ["管理持仓", "❌", "✅", "PanBar"],
            ["跨市场", "❌", "✅", "PanBar"],
            ["录屏/共享隐私", "无处理", "自动遮蔽", "PanBar"],
            ["长期维护信心", "个人项目", "开源 + Release", "PanBar"],
        ],
        col_widths=[1.3, 1.7, 1.7, 1.0],
    )

    # 7
    add_heading(doc, "7. SWOT 分析", 1)
    add_heading(doc, "7.1 招财咪 SWOT（相对 PanBar）", 2)
    add_para(doc, "优势（S）", bold=True)
    add_bullet(doc, "桌面宠物 + 行情的独特组合，PanBar 完全没有")
    add_bullet(doc, "涨跌情感动画，降低盯盘焦虑、增加趣味")
    add_bullet(doc, "单股聚焦，对「只盯一只票」用户更纯粹")
    add_bullet(doc, "悬浮窗可拖拽，视觉存在感强于菜单栏文字")
    add_para(doc, "劣势（W）", bold=True)
    add_bullet(doc, "行情功能全面性远逊于 PanBar（无持仓、预警、多市场）")
    add_bullet(doc, "占用桌面空间，PanBar 几乎零占用")
    add_bullet(doc, "数据源单一，无降级与可配置")
    add_bullet(doc, "无 Apple 公证，安装与信任度弱")
    add_bullet(doc, "工程成熟度、CI、文档、社区均落后")
    add_para(doc, "机会（O）", bold=True)
    add_bullet(doc, "PanBar 用户中可能有「想要更多情感化」的子群体")
    add_bullet(doc, "可定位为 PanBar 的「情感化补充」而非替代")
    add_bullet(doc, "A 股散户对「招财猫」文化符号有天然好感")
    add_para(doc, "威胁（T）", bold=True)
    add_bullet(doc, "PanBar 功能太强，用户若只需盯盘会优先选 PanBar")
    add_bullet(doc, "PanBar 若加皮肤/宠物模块，会直接竞争")
    add_bullet(doc, "PanBar 开源 MIT + 活跃维护，生态优势大")

    add_heading(doc, "7.2 PanBar SWOT（简要）", 2)
    add_bullet(doc, "优势：功能完整、多市场、预警、隐私、公证、开源活跃")
    add_bullet(doc, "劣势：无情感化、无桌面宠物、信息密度高但缺少「温度」")
    add_bullet(doc, "对招财咪威胁：在「实用盯盘」维度全面压制")

    # 8
    add_heading(doc, "8. 目标用户与使用场景", 1)
    add_table(
        doc,
        ["场景", "招财咪", "PanBar"],
        [
            ["只盯一只票（如三安光电）", "✅ 最佳", "可用但过重"],
            ["管理 5–20 只自选股", "❌", "✅ 最佳"],
            ["查看持仓盈亏", "❌", "✅ 最佳"],
            ["港美股同时关注", "❌", "✅ 最佳"],
            ["价格到点提醒", "❌", "✅ 最佳"],
            ["办公时不想占菜单栏", "✅ 悬浮可穿透", "—"],
            ["想要桌面「陪伴感」", "✅ 最佳", "❌"],
            ["录屏/开会时隐藏行情", "❌", "✅ 隐私模式"],
            ["快速扫一眼大盘", "❌", "✅ 指数 ticker"],
        ],
        col_widths=[2.2, 1.5, 1.5],
    )
    add_para(doc, "用户重叠度评估：约 50%–60%（均为 Mac + A 股 + 轻量工具用户），但核心使用场景分化明显。")

    # 9
    add_heading(doc, "9. 竞争策略建议（招财咪）", 1)
    add_heading(doc, "9.1 应强化的差异化", 2)
    add_bullet(doc, "坚持「单股 + 宠物」定位，不做成功能版 PanBar")
    add_bullet(doc, "强化涨跌情感反馈：动画、音效（v2）、涨跌停特殊表现")
    add_bullet(doc, "优化猫咪精灵图，形成视觉 IP（咪咪 / 一一）")
    add_bullet(doc, "保持低打扰：穿透、虚化、可隐藏")
    add_bullet(doc, "中文 A 股文化：招财猫、涨红跌绿、已收盘提示")

    add_heading(doc, "9.2 可适度借鉴 PanBar", 2)
    add_bullet(doc, "多数据源降级（腾讯 smartbox 作备选）")
    add_bullet(doc, "更准确的 A 股交易日历与休市逻辑")
    add_bullet(doc, "Apple Developer 公证，改善安装体验")
    add_bullet(doc, "GitHub Actions CI + Release 流程")
    add_bullet(doc, "隐私模式（录屏时自动隐藏）")

    add_heading(doc, "9.3 不建议正面竞争的功能", 2)
    add_bullet(doc, "多股自选列表、持仓管理——PanBar 已做得很好")
    add_bullet(doc, "港美股、大盘指数、价格预警——偏离宠物定位")
    add_bullet(doc, "菜单栏 ticker——与悬浮宠物 UI 形态冲突")

    add_heading(doc, "9.4 潜在合作/共存策略", 2)
    add_bullet(doc, "用户可同时安装：PanBar 管组合，招财咪盯重点票")
    add_bullet(doc, "开源后可注明「与 PanBar 互补」的定位，避免社区误解为抄袭")
    add_bullet(doc, "未来可考虑读取 PanBar 导出 JSON 中的重点股票（需授权与协议对齐）")

    # 10
    add_heading(doc, "10. 综合评分（5 分制）", 1)
    add_table(
        doc,
        ["评估维度", "招财咪", "PanBar"],
        [
            ["A 股行情能力", "3.0", "4.8"],
            ["多市场/持仓/预警", "0.5", "4.8"],
            ["情感化/宠物体验", "4.0", "0"],
            ["屏幕占用控制", "3.0", "4.8"],
            ["隐私与本地", "3.5", "4.8"],
            ["安装与信任", "2.0", "4.5"],
            ["工程成熟度", "2.0", "4.5"],
            ["上手简单（单股）", "4.5", "3.5"],
            ["综合（各自赛道）", "3.8（情感盯盘）", "4.6（轻量盯盘）"],
        ],
        col_widths=[2.0, 1.5, 1.5],
    )

    # 11
    add_heading(doc, "11. 结论", 1)
    add_para(
        doc,
        "PanBar 是 macOS 上 A 股轻量盯盘的标杆产品，功能完整、工程成熟、隐私友好，"
        "在「实用盯盘」维度对招财咪形成全面压制。招财咪不应试图在功能列表上追赶 PanBar，"
        "而应明确自身为「情感化单股桌面宠物」：用像素猫和涨跌动画，"
        "服务那些「只盯一只票、想要一点温度和陪伴」的用户。"
    )
    add_para(
        doc,
        "两者关系更接近「互补」而非「替代」：PanBar 像专业的菜单栏行情终端，"
        "招财咪像桌面上的招财猫摆件。若招财咪未来开源，建议在 README 中明确与 PanBar 的差异化，"
        "并借鉴其工程实践（CI、公证、多数据源），在宠物体验上建立 PanBar 难以复制的护城河。"
    )

    add_heading(doc, "附录：参考链接", 1)
    add_bullet(doc, "PanBar GitHub: https://github.com/TNT-Likely/PanBar")
    add_bullet(doc, "PanBar Release: https://github.com/TNT-Likely/PanBar/releases")
    add_bullet(doc, "招财咪 PRD: docs/招财咪_PRD.docx")
    add_bullet(doc, "招财咪 vs Nyang: docs/招财咪_vs_Nyang_竞品分析.docx")

    out_dir = Path(__file__).resolve().parent.parent / "docs"
    out_dir.mkdir(exist_ok=True)
    out_path = out_dir / "招财咪_vs_PanBar_竞品分析.docx"
    doc.save(str(out_path))
    print(f"Generated: {out_path}")


if __name__ == "__main__":
    main()
