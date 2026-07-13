# 招财咪

Mac 桌面悬浮宠物，像素风猫咪 + A 股实时行情。

## 功能

- 透明悬浮窗，可拖拽并记住位置
- 默认虚化 + 点击穿透，单击激活，10 秒无操作或点击别处恢复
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
- 「点击桌面空白处取消激活」需辅助功能权限（系统设置 → 隐私与安全性 → 辅助功能）

## 文档

- PRD: `docs/招财咪_PRD.docx`
