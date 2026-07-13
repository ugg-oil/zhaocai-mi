#!/usr/bin/env python3
"""Generate 招财咪 vs Nyang competitor analysis Word document."""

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

    title = doc.add_heading("招财咪 vs Nyang 竞品分析报告", 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in title.runs:
        run.font.name = "PingFang SC"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "PingFang SC")

    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for text in ["版本：v1.0", "日期：2026-07-13", "分析对象：招财咪（本项目） vs Nyang"]:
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
        "Nyang 是一款面向 macOS 的像素风桌面猫咪陪伴应用，强调自主行为、环境感知与 AI 对话，"
        "定位为「桌面生活伴侣 + 轻量生产力助手」。招财咪同样是 macOS 原生像素风桌面猫咪，"
        "但核心差异在于将 A 股单只股票行情作为产品主功能，猫咪涨跌表情与行情联动，"
        "定位为「情感化 A 股桌面盯盘宠物」。"
    )
    add_para(doc, "核心结论：", bold=True)
    add_bullet(doc, "两者在技术路线（Swift 原生、透明悬浮窗、菜单栏、点击穿透）上高度相似，属于同赛道产品")
    add_bullet(doc, "Nyang 在陪伴深度、AI 能力、自主行为上明显领先；招财咪在 A 股盯盘垂直场景上形成差异化")
    add_bullet(doc, "两者并非完全替代关系：Nyang 服务「想要猫陪伴的 Mac 用户」，招财咪服务「想轻量盯一只 A 股的个人投资者」")
    add_bullet(doc, "招财咪应避免与 Nyang 在 AI 聊天、自主走动等方向正面竞争，应强化「单股盯盘 + 涨跌情感反馈」护城河")

    # 2
    add_heading(doc, "2. 竞品基本信息", 1)
    add_table(
        doc,
        ["维度", "招财咪", "Nyang"],
        [
            ["产品名称", "招财咪", "Nyang"],
            ["仓库/主页", "zhaocai-mi（个人项目）", "github.com/ghostiee-11/nyang"],
            ["开源协议", "待定（计划可能开源）", "MIT"],
            ["平台", "macOS（Apple Silicon M3 为主）", "macOS 14+（Apple Silicon / Intel）"],
            ["技术栈", "Swift + SwiftUI + AppKit", "Swift 6 + AppKit + SpriteKit + SwiftUI"],
            ["交付形态", ".app 本地打包", ".app（DMG / 源码构建）"],
            ["菜单栏入口", "有（无 Dock 图标）", "有（无 Dock 图标）"],
            ["核心定位", "A 股单股桌面盯盘 + 像素猫", "桌面陪伴 + AI 助手 + 生产力"],
            ["目标用户", "个人 A 股投资者", "Mac 重度用户 / 开发者 / 需要陪伴感用户"],
            ["当前成熟度", "MVP v1.0（个人试用）", "v1.0 已发布，功能较完整"],
        ],
        col_widths=[1.5, 2.25, 2.25],
    )

    # 3
    add_heading(doc, "3. 产品定位对比", 1)
    add_heading(doc, "3.1 招财咪定位", 2)
    add_para(
        doc,
        "招财咪是一只常驻桌面的像素猫咪，旁边实时显示用户选定的一只 A 股股票（名称、现价、涨跌幅）。"
        "用户通过菜单栏或小面板切换股票与猫咪形象（咪咪 / 一一），股价涨跌时猫咪呈现开心或难过动画。"
        "产品追求「不打扰的轻量盯盘」：默认半透明 + 点击穿透，需要操作时再激活。"
    )
    add_heading(doc, "3.2 Nyang 定位", 2)
    add_para(
        doc,
        "Nyang 是一只会自主走动、睡觉、跟随光标、对用户打字和编码行为做出反应的像素猫。"
        "除陪伴外，还提供 AI 聊天（Groq / Claude / Gemini）、番茄钟、提醒、便签、"
        "对 Cursor/Codex 等 Agent 工具的状态反应。定位为全能型桌面伴侣，而非垂直工具。"
    )
    add_heading(doc, "3.3 定位差异图示（文字描述）", 2)
    add_para(doc, "招财咪：情感化 × 盯盘工具（垂直）")
    add_para(doc, "Nyang：情感化 × 通用陪伴 + AI（水平）")
    add_para(doc, "重叠区域：像素猫、透明悬浮、菜单栏控制、点击穿透、macOS 原生体验")

    # 4
    add_heading(doc, "4. 功能对比矩阵", 1)
    add_table(
        doc,
        ["功能模块", "招财咪", "Nyang", "对比说明"],
        [
            ["透明悬浮窗", "✅", "✅", "均支持无边框透明窗口"],
            ["始终置顶", "✅ 可选", "✅", "均支持置顶显示"],
            ["点击穿透", "✅ 默认开启", "✅ 默认开启", "均支持非交互时不挡操作"],
            ["拖拽移动", "✅ 激活后可拖", "✅ 拖拽有果冻效果", "Nyang 交互更丰富"],
            ["自主走动", "❌", "✅", "招财咪明确不做自主移动"],
            ["眼睛跟随光标", "❌", "✅", "Nyang 独有"],
            ["打字/编码反应", "❌", "✅", "Nyang 需辅助功能权限"],
            ["AI 聊天", "❌", "✅", "Nyang 支持多 LLM Provider"],
            ["番茄钟/提醒", "❌", "✅", "Nyang 偏生产力"],
            ["Agent 工具联动", "❌", "✅", "Nyang 可感知 Codex/Claude 运行"],
            ["A 股实时行情", "✅ 核心", "❌", "招财咪核心差异化"],
            ["涨跌幅颜色", "✅ 涨红跌绿", "—", "A 股惯例"],
            ["涨跌猫咪动画", "✅", "—", "招财咪独有"],
            ["切换股票", "✅ 搜索代码/名称", "—", "招财咪独有"],
            ["多猫咪形象", "✅ 2 只", "✅ 毛色/尺寸", "Nyang 可定制性更强"],
            ["菜单栏控制", "✅", "✅", "均完整"],
            ["开机自启", "❌", "✅", "招财咪 v1 不做"],
            ["音效", "❌", "🔜 规划中", "均非重点"],
            ["开源", "待定", "✅ MIT", "Nyang 社区友好"],
        ],
        col_widths=[1.3, 0.9, 0.9, 2.4],
    )

    # 5
    add_heading(doc, "5. 技术架构对比", 1)
    add_table(
        doc,
        ["技术维度", "招财咪", "Nyang"],
        [
            ["语言版本", "Swift 6", "Swift 6"],
            ["UI 框架", "SwiftUI + AppKit", "SwiftUI + AppKit"],
            ["动画引擎", "SwiftUI Timer + PNG 精灵帧", "SpriteKit 场景渲染"],
            ["窗口实现", "KeyablePanel（NSPanel）", "NSWindow 透明 overlay"],
            ["状态管理", "AppState + ObservableObject", "FSM 行为机 + Needs 系统"],
            ["数据源", "新浪 / 东方财富公开接口", "AI API（Groq/Claude/Gemini）"],
            ["本地存储", "UserDefaults", "本地配置 + Key 存储"],
            ["传感器", "全局鼠标监听", "键盘/滚动/前台 App/Agent"],
            ["打包方式", "SwiftPM + build_app.sh", "build-app.sh / build-share.sh"],
            ["最低系统", "macOS 13", "macOS 14"],
        ],
        col_widths=[1.5, 2.25, 2.25],
    )
    add_para(doc, "技术评价：", bold=True)
    add_bullet(doc, "Nyang 架构更成熟：SpriteKit 适合复杂像素动画，行为 FSM 支持丰富状态")
    add_bullet(doc, "招财咪架构更轻：聚焦行情刷新 + 面板交互，适合个人维护")
    add_bullet(doc, "两者均选择 Swift 原生路线，性能和系统集成优于 Electron 类桌宠")

    # 6
    add_heading(doc, "6. 用户体验对比", 1)
    add_table(
        doc,
        ["体验维度", "招财咪", "Nyang", "优势方"],
        [
            ["首次上手", "菜单栏打开即可，默认显示股票", "需引导姓名与权限", "招财咪更简单"],
            ["日常打扰度", "低（单股信息 + 可选穿透）", "中（猫会走动、说话）", "招财咪"],
            ["情感连接", "涨跌反应 + 猫咪形象", "丰富行为 + AI 人格", "Nyang"],
            ["实用价值", "盯盘", "聊天/提醒/番茄钟", "场景不同"],
            ["权限要求", "辅助功能（点击空白恢复）", "辅助功能 + 输入监控", "招财咪更少"],
            ["网络依赖", "行情接口（无需 Key）", "AI 需 API Key（可选）", "招财咪更低门槛"],
            ["中文本地化", "完整中文", "英文为主", "招财咪"],
            ["A 股场景适配", "原生支持", "不支持", "招财咪"],
        ],
        col_widths=[1.3, 1.7, 1.7, 1.0],
    )

    # 7
    add_heading(doc, "7. SWOT 分析", 1)
    add_heading(doc, "7.1 招财咪 SWOT", 2)
    add_para(doc, "优势（S）", bold=True)
    add_bullet(doc, "A 股单股盯盘垂直场景，竞品稀少")
    add_bullet(doc, "涨跌幅与猫咪表情联动，情感化看盘体验独特")
    add_bullet(doc, "无需 API Key，个人使用门槛低")
    add_bullet(doc, "中文体验完整，符合 A 股用户习惯（涨红跌绿）")
    add_para(doc, "劣势（W）", bold=True)
    add_bullet(doc, "功能广度远少于 Nyang，陪伴感较弱")
    add_bullet(doc, "精灵图与动画仍属 MVP 占位级别")
    add_bullet(doc, "依赖非官方行情接口，稳定性有限")
    add_bullet(doc, "项目成熟度、文档、社区均为早期")
    add_para(doc, "机会（O）", bold=True)
    add_bullet(doc, "A 股散户群体大，轻量盯盘需求真实存在")
    add_bullet(doc, "可与 Nyang 形成互补而非替代，吸引不同用户群")
    add_bullet(doc, "开源后可吸引中文社区贡献行情日历、精灵图等")
    add_para(doc, "威胁（T）", bold=True)
    add_bullet(doc, "Nyang 若增加股票卡片/插件，会侵蚀差异化")
    add_bullet(doc, "PanBar 等专业盯盘工具功能更强")
    add_bullet(doc, "非官方接口可能限流或变更")

    add_heading(doc, "7.2 Nyang SWOT（简要）", 2)
    add_bullet(doc, "优势：功能完整、AI 能力强、社区开源、动画与交互领先")
    add_bullet(doc, "劣势：非 A 股场景、英文为主、需权限较多、AI 需 Key")
    add_bullet(doc, "对招财咪威胁：若用户只需「猫」而非「盯盘」，会优先选 Nyang")

    # 8
    add_heading(doc, "8. 目标用户重叠分析", 1)
    add_table(
        doc,
        ["用户画像", "更倾向招财咪", "更倾向 Nyang"],
        [
            ["A 股个人投资者", "✅", "—"],
            ["Mac 开发者想要桌面猫", "—", "✅"],
            ["需要 AI 聊天陪伴", "—", "✅"],
            ["只想盯一只股票、不想开炒股软件", "✅", "—"],
            ["喜欢猫在桌面走来走去", "—", "✅"],
            ["重视中文与 A 股配色习惯", "✅", "—"],
            ["重视隐私、不想配 API Key", "✅", "部分"],
        ],
        col_widths=[2.0, 1.5, 1.5],
    )
    add_para(doc, "用户重叠度评估：约 20%–30%（均使用 Mac、均喜欢像素桌面猫），但核心需求差异明显。")

    # 9
    add_heading(doc, "9. 竞争策略建议（招财咪）", 1)
    add_heading(doc, "9.1 应强化的差异化（建议做）", 2)
    add_bullet(doc, "深耕 A 股：更准确的交易日历、停牌/复牌提示、分时异动提醒")
    add_bullet(doc, "强化涨跌情感反馈：更多表情动画、涨跌停特殊动画")
    add_bullet(doc, "保持轻量：坚持单股聚焦，不做成炒股软件")
    add_bullet(doc, "优化精灵图：用真实猫咪参考图替换程序化占位图")
    add_bullet(doc, "中文社区运营：README、文档、开源协议明确")

    add_heading(doc, "9.2 不建议正面竞争（建议不做或延后）", 2)
    add_bullet(doc, "自主走动、眼睛跟随、打字反应——Nyang 已做得很好")
    add_bullet(doc, "AI 聊天大功能——偏离盯盘定位，开发成本高")
    add_bullet(doc, "番茄钟/提醒等通用工具——与定位无关")
    add_bullet(doc, "多 Provider AI 集成——非核心用户需求")

    add_heading(doc, "9.3 可借鉴 Nyang 的优点", 2)
    add_bullet(doc, "SpriteKit 渲染管线，提升动画流畅度")
    add_bullet(doc, "行为状态机设计，便于扩展睡觉/吃饭等 v2 动画")
    add_bullet(doc, "build-share.sh 一键分享构建流程")
    add_bullet(doc, "首次启动引导与权限说明体验")
    add_bullet(doc, "MIT 开源 + CONTRIBUTING 规范")

    # 10
    add_heading(doc, "10. 综合评分（5 分制）", 1)
    add_table(
        doc,
        ["评估维度", "招财咪", "Nyang"],
        [
            ["桌面宠物体验", "2.5", "4.5"],
            ["A 股盯盘能力", "4.0", "0"],
            ["交互丰富度", "2.5", "4.5"],
            ["AI / 智能能力", "0", "4.0"],
            ["上手门槛", "4.0", "3.0"],
            ["中文/A 股适配", "4.5", "1.5"],
            ["技术成熟度", "2.5", "4.0"],
            ["开源与社区", "1.5", "3.5"],
            ["综合（各自赛道）", "3.5（盯盘宠物）", "4.2（桌面伴侣）"],
        ],
        col_widths=[2.0, 1.5, 1.5],
    )

    # 11
    add_heading(doc, "11. 结论", 1)
    add_para(
        doc,
        "招财咪与 Nyang 属于「同技术形态、不同核心价值」的竞品关系。Nyang 是成熟的通用桌面猫咪伴侣，"
        "在动画、行为、AI 和生产力工具上全面领先；招财咪的价值不在打败 Nyang，"
        "而在于占据「A 股情感化轻量盯盘」这一 Nyang 未覆盖的垂直空白。"
    )
    add_para(
        doc,
        "对招财咪而言，最优策略是：保持 Mac 原生轻量体验，持续打磨行情稳定性与猫咪情感反馈，"
        "明确拒绝功能膨胀，在中文 A 股用户群中建立「我的桌面招财猫帮我盯这只票」的认知。"
        "若未来开源，可将自身定位为 Nyang 的「行情插件型姊妹项目」，而非全面替代品。"
    )

    add_heading(doc, "附录：参考链接", 1)
    add_bullet(doc, "Nyang GitHub: https://github.com/ghostiee-11/nyang")
    add_bullet(doc, "招财咪 PRD: docs/招财咪_PRD.docx")
    add_bullet(doc, "招财咪仓库: zhaocai-mi")

    out_dir = Path(__file__).resolve().parent.parent / "docs"
    out_dir.mkdir(exist_ok=True)
    out_path = out_dir / "招财咪_vs_Nyang_竞品分析.docx"
    doc.save(str(out_path))
    print(f"Generated: {out_path}")


if __name__ == "__main__":
    main()
