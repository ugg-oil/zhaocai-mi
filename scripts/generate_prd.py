#!/usr/bin/env python3
"""Generate 招财咪 PRD Word document."""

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
        {
            qn("w:fill"): color_hex,
            qn("w:val"): "clear",
        },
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


def add_bullet(doc, text, level=0):
    p = doc.add_paragraph(text, style="List Bullet")
    p.paragraph_format.left_indent = Inches(0.25 * (level + 1))
    for run in p.runs:
        run.font.size = Pt(11)
        run.font.name = "PingFang SC"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "PingFang SC")
    return p


def add_table(doc, headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = h
        set_cell_shading(hdr_cells[i], "E8F4FD")
        for p in hdr_cells[i].paragraphs:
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

    # Title
    title = doc.add_heading("招财咪 — 产品需求文档（PRD）", 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in title.runs:
        run.font.name = "PingFang SC"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "PingFang SC")

    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for text in ["版本：v1.0", "日期：2026-07-10", "状态：已确认，待开发"]:
        run = meta.add_run(text + "    ")
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
        run.font.name = "PingFang SC"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "PingFang SC")

    doc.add_paragraph()

    # 1. 产品概述
    add_heading(doc, "1. 产品概述", 1)
    add_para(
        doc,
        "招财咪是一款面向个人用户的 macOS 桌面悬浮宠物应用。应用以透明无边框窗口形式"
        "常驻桌面，展示像素风格猫咪形象，并在猫咪旁边实时显示 A 股单只股票行情。"
        "用户可通过拖拽移动宠物位置，通过菜单栏或小面板切换股票与猫咪形象，"
        "在不影响日常桌面操作的前提下，轻量关注自选股票走势。",
    )
    add_para(doc, "产品名称：招财咪", bold=True)
    add_para(doc, "目标平台：macOS（Apple Silicon M3）")
    add_para(doc, "交付形态：打包为 .app，双击即可运行")
    add_para(doc, "使用范围：当前仅个人本机试用，后续可能开源")
    add_para(doc, "默认猫咪：咪咪（胖嘟嘟蓝白英短）")
    add_para(doc, "默认股票：三安光电（600703）")

    # 2. 产品目标
    add_heading(doc, "2. 产品目标", 1)
    add_bullet(doc, "提供轻量、不打扰的桌面股票关注方式")
    add_bullet(doc, "以可爱像素猫咪形象增强使用趣味性与情感连接")
    add_bullet(doc, "支持两只猫咪形象切换，满足个性化偏好")
    add_bullet(doc, "原生 macOS 体验：透明悬浮、点击穿透、菜单栏控制")
    add_bullet(doc, "无需 API Key，个人使用，接受非官方行情数据源")

    # 3. 用户与场景
    add_heading(doc, "3. 用户与使用场景", 1)
    add_para(doc, "目标用户：个人投资者（开发者本人），在 Mac 上日常办公时使用。")
    add_para(doc, "典型场景：", bold=True)
    add_bullet(doc, "办公时在桌面角落放置招财咪，偶尔瞥一眼关注的 A 股走势")
    add_bullet(doc, "需要操作时单击激活宠物，拖拽调整位置或切换股票/猫咪")
    add_bullet(doc, "非操作时保持半透明与点击穿透，不影响其他软件操作")
    add_bullet(doc, "通过菜单栏快速显示/隐藏、切换置顶状态")

    # 4. 功能需求
    add_heading(doc, "4. 功能需求", 1)

    add_heading(doc, "4.1 窗口与桌面行为", 2)
    add_table(
        doc,
        ["需求项", "规格说明"],
        [
            ["窗口形态", "无边框透明悬浮窗，仅显示猫咪精灵与行情文字"],
            ["位置", "可拖拽至任意位置，关闭后记住上次位置"],
            ["自主移动", "不支持，宠物不会自行在桌面走动"],
            ["始终置顶", "可选功能，通过菜单栏开关控制"],
            ["开机自启", "不需要，第一版不支持"],
            ["显示时段", "全天显示，不仅限于 A 股交易时段"],
        ],
        col_widths=[1.5, 4.5],
    )

    add_heading(doc, "4.2 交互状态", 2)
    add_table(
        doc,
        ["状态", "视觉表现", "鼠标行为"],
        [
            ["默认（虚化）", "整体略透明、颜色偏淡", "点击穿透，不影响其他软件"],
            ["激活", "不透明、颜色加深", "可拖拽、可响应单击与右键"],
            ["恢复虚化", "—", "点击桌面空白处，或 10 秒无操作自动恢复"],
        ],
        col_widths=[1.3, 2.2, 2.5],
    )
    add_para(doc, "交互操作：", bold=True)
    add_bullet(doc, "单击猫咪或行情文字：进入激活状态")
    add_bullet(doc, "拖拽：激活状态下移动窗口位置")
    add_bullet(doc, "双击右键：弹出小菜单（切换猫咪 / 切换股票 / 设置等）")
    add_bullet(doc, "菜单栏：主控制入口（见 4.6）")

    add_heading(doc, "4.3 行情展示", 2)
    add_table(
        doc,
        ["需求项", "规格说明"],
        [
            ["展示字段", "股票名称、最新价、涨跌幅（%）"],
            ["布局", "文字显示在猫咪旁边"],
            ["颜色规则", "涨红跌绿（A 股惯例）"],
            ["盘中刷新", "每 3 秒刷新一次"],
            ["休市刷新", "每 1 小时刷新一次，显示收盘价"],
            ["交易时段", "上午 9:30–11:30，下午 13:00–15:00"],
            ["交易日历", "按 A 股交易日与日期判断；法定节假日按休市处理"],
            ["切换股票", "支持搜索股票代码或名称，无需收藏/自选列表"],
            ["切换界面", "在猫咪旁边弹出小面板"],
        ],
        col_widths=[1.5, 4.5],
    )

    add_heading(doc, "4.4 猫咪形象", 2)
    add_table(
        doc,
        ["猫咪", "特征描述", "默认"],
        [
            ["咪咪", "胖嘟嘟蓝白英短，圆脸、蓝灰+白胸、琥珀圆眼", "是"],
            ["一一", "瘦瘦金渐层英短，修长、金渐层毛色、大绿眼", "否"],
        ],
        col_widths=[1.0, 3.5, 1.0],
    )
    add_para(doc, "视觉风格：像素风，体量参考 Codex 桌面宠物。")
    add_para(doc, "素材来源：基于用户提供的真实猫咪参考照片生成像素精灵图。")
    add_para(doc, "切换方式：通过小面板或双击右键菜单切换，默认启动为咪咪。")

    add_heading(doc, "4.5 动画（第一版 MVP）", 2)
    add_table(
        doc,
        ["动画类型", "触发条件", "版本"],
        [
            ["趴着待机", "默认循环播放", "v1.0"],
            ["开心（涨）", "股价上涨（红色）时播放", "v1.0"],
            ["难过（跌）", "股价下跌（绿色）时播放", "v1.0"],
            ["睡觉", "—", "v2.0（后续）"],
            ["吃饭", "—", "v2.0（后续）"],
        ],
        col_widths=[1.5, 2.5, 1.5],
    )
    add_para(doc, "涨跌动画规则：", bold=True)
    add_bullet(doc, "每次刷新时，若涨跌幅方向或数值发生变化，播放对应动画")
    add_bullet(doc, "设置 10 秒冷却时间，避免 3 秒刷新频率导致动画频繁重复播放")
    add_bullet(doc, "第一版不包含音效")

    add_heading(doc, "4.6 菜单栏功能", 2)
    add_table(
        doc,
        ["菜单项", "功能说明"],
        [
            ["显示 / 隐藏宠物", "控制桌面宠物窗口可见性"],
            ["始终置顶", "开关窗口置顶，不被其他窗口遮挡"],
            ["切换股票", "打开搜索小面板，按代码或名称搜索"],
            ["切换猫咪", "打开小面板，在咪咪 / 一一之间切换"],
            ["关于", "显示应用名称与版本信息"],
            ["退出", "退出应用"],
        ],
        col_widths=[2.0, 4.0],
    )

    # 5. 非功能需求
    add_heading(doc, "5. 非功能需求", 1)
    add_table(
        doc,
        ["类别", "要求"],
        [
            ["平台", "macOS，Apple Silicon（M3）"],
            ["性能", "常驻运行，内存与 CPU 占用低"],
            ["数据源", "非官方公开 A 股行情接口，无需 API Key"],
            ["容错", "接口失败时保留上次数据并提示，不阻塞宠物显示"],
            ["持久化", "保存窗口位置、当前猫咪、当前股票、置顶开关等配置"],
            ["打包", "可打包为 .app，双击即可使用"],
        ],
        col_widths=[1.5, 4.5],
    )

    # 6. 技术方案
    add_heading(doc, "6. 技术方案建议", 1)

    add_heading(doc, "6.1 技术选型", 2)
    add_table(
        doc,
        ["层级", "选型", "说明"],
        [
            ["语言 / 框架", "Swift + SwiftUI + AppKit", "原生 macOS，轻量高效"],
            ["悬浮窗", "NSPanel", "支持透明、无边框、置顶"],
            ["点击穿透", "ignoresMouseEvents", "可动态切换穿透状态"],
            ["菜单栏", "MenuBarExtra（SwiftUI）", "系统原生菜单栏图标"],
            ["行情数据", "新浪 / 东方财富等公开接口", "无需鉴权，个人使用"],
            ["配置存储", "UserDefaults 或本地 JSON", "轻量持久化"],
        ],
        col_widths=[1.5, 2.0, 2.5],
    )

    add_heading(doc, "6.2 项目结构（预览）", 2)
    add_para(doc, "zhaocai-mi/", bold=True)
    add_bullet(doc, "ZhaocaiMi.xcodeproj")
    add_bullet(doc, "ZhaocaiMi/App/ — 入口、菜单栏")
    add_bullet(doc, "ZhaocaiMi/Views/ — 悬浮窗、行情文字、面板")
    add_bullet(doc, "ZhaocaiMi/Models/ — 股票、猫咪、配置")
    add_bullet(doc, "ZhaocaiMi/Services/StockService.swift — 行情拉取与刷新策略")
    add_bullet(doc, "ZhaocaiMi/Services/TradingCalendar.swift — 交易时段判断")
    add_bullet(doc, "ZhaocaiMi/Animation/ — 精灵帧播放")
    add_bullet(doc, "ZhaocaiMi/Resources/Mimi/ — 咪咪精灵图")
    add_bullet(doc, "ZhaocaiMi/Resources/Yiyi/ — 一一精灵图")

    add_heading(doc, "6.3 刷新策略", 2)
    add_bullet(doc, "判断当前是否为 A 股交易日且在交易时段内")
    add_bullet(doc, "交易时段：Timer 每 3 秒拉取行情")
    add_bullet(doc, "非交易时段：Timer 每 1 小时拉取，展示收盘价")
    add_bullet(doc, "接口异常：重试并显示「获取失败，稍后重试」")

    # 7. 界面示意
    add_heading(doc, "7. 界面结构示意", 1)
    add_para(doc, "桌面悬浮区域（透明背景）：", bold=True)
    add_para(
        doc,
        "┌──────────────────┐\n"
        "│ 三安光电          │  ← 股票名称\n"
        "│  12.34   +1.23%  │  ← 最新价 + 涨跌幅（涨红跌绿）\n"
        "│                  │\n"
        "│    [像素猫精灵]   │  ← 趴着待机 / 涨跌动画\n"
        "└──────────────────┘",
        size=10,
    )
    add_para(doc, "双击右键弹出菜单：切换猫咪 · 切换股票 · 设置")

    # 8. 像素素材规格
    add_heading(doc, "8. 像素素材规格", 1)
    add_table(
        doc,
        ["资源", "咪咪", "一一"],
        [
            ["体型", "圆胖、蓝灰+白胸", "修长、金渐层+白胸"],
            ["眼睛", "琥珀色圆眼", "绿色大眼"],
            ["趴着待机", "4–6 帧循环", "4–6 帧循环"],
            ["开心（涨）", "3–4 帧", "3–4 帧"],
            ["难过（跌）", "3–4 帧", "3–4 帧"],
        ],
        col_widths=[1.5, 2.0, 2.0],
    )
    add_para(doc, "单帧尺寸：约 64×64 ~ 96×96 像素；整体窗口约 120×160 逻辑像素（含文字）。")

    # 9. 版本规划
    add_heading(doc, "9. 版本规划", 1)

    add_heading(doc, "9.1 v1.0（MVP）交付清单", 2)
    items_v1 = [
        "透明悬浮窗 + 拖拽 + 位置记忆",
        "虚化 / 激活 / 点击穿透 / 10 秒自动恢复",
        "始终置顶（菜单栏开关）",
        "菜单栏完整入口",
        "咪咪 + 一一切换（小面板）",
        "单只股票：名称 + 现价 + 涨跌幅",
        "默认股票：三安光电（600703）",
        "盘中 3 秒 / 休市 1 小时刷新",
        "搜索切换股票（小面板）",
        "趴着待机 + 涨跌动画（10 秒冷却）",
        "涨红跌绿",
        "打包为 .app 可双击运行",
    ]
    for item in items_v1:
        add_bullet(doc, item)

    add_heading(doc, "9.2 v2.0（后续）", 2)
    add_bullet(doc, "睡觉、吃饭等额外待机动画")
    add_bullet(doc, "更精确的 A 股节假日交易日历")
    add_bullet(doc, "开源与文档完善")

    add_heading(doc, "9.3 明确不做（第一版）", 2)
    add_bullet(doc, "开机自启")
    add_bullet(doc, "自选股票列表 / 收藏")
    add_bullet(doc, "宠物自主走动")
    add_bullet(doc, "音效")
    add_bullet(doc, "多只股票同时展示")

    # 10. 确认记录
    add_heading(doc, "10. 需求确认记录", 1)
    add_table(
        doc,
        ["确认项", "结论"],
        [
            ["应用名称", "招财咪"],
            ["默认猫咪", "咪咪"],
            ["默认股票", "三安光电（600703）"],
            ["技术栈", "无偏好，推荐 Swift 原生"],
            ["数据源", "非官方接口，个人使用，无 API Key"],
            ["交互方案", "双击右键弹出菜单（方案 A）"],
            ["切换界面", "猫咪旁小面板"],
            ["动画范围", "第一版：趴着待机 + 涨跌反应"],
            ["颜色惯例", "涨红跌绿"],
            ["PRD 状态", "已确认，待开发"],
        ],
        col_widths=[2.0, 4.0],
    )

    # Save
    out_dir = Path(__file__).resolve().parent.parent / "docs"
    out_dir.mkdir(exist_ok=True)
    out_path = out_dir / "招财咪_PRD.docx"
    doc.save(str(out_path))
    print(f"Generated: {out_path}")


if __name__ == "__main__":
    main()
