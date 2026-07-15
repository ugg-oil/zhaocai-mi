# 招财咪

Mac 桌面悬浮宠物，像素风猫咪 + A 股实时行情。

## 功能

- 透明悬浮窗，始终高亮显示，可拖拽并记住位置
- 右键或双击打开菜单（切换股票/猫咪、退出等）
- 菜单栏控制：显示/隐藏、始终置顶、切换股票/猫咪
- 默认股票：三安光电（600703），默认猫咪：咪咪
- 盘中 3 秒刷新，休市 1 小时刷新，涨红跌绿

## 构建

```bash
chmod +x scripts/build_app.sh
./scripts/build_app.sh
open dist/招财咪.app
```

## 开发构建

```bash
python3 scripts/generate_sprites.py
swift build
.build/debug/ZhaocaiMi
```

## 权限说明

- 需要网络权限拉取行情

## 文档

- PRD: `docs/招财咪_PRD.docx`
