# 露娜喵 · Windows 鼠标主题

**Luna Meow Cursors** · V1.0 · 非官方同人作品

[![下载安装包](https://img.shields.io/badge/下载-露娜喵鼠标主题-967BB6?style=for-the-badge)](https://github.com/prongs02/luna-meow-cursors/releases/latest)

Windows 10 / 11 · 17 种指针 · 一键安装与恢复

![17 种露娜喵指针总览](docs/overview.png)

- 17 种原生 `.cur` 指针。
- Windows 10 / 11，完全离线，一键安装及恢复；不需要安装 Python 或常驻程序。
- 保留系统操作定位符与热点；人物最长边为虚拟画布的 92%。
- 默认不修改 Windows 指针大小、不修改系统安全设置；仅操作当前用户配置。

## 安装与恢复

1. 从仓库下载 ZIP（Code → Download ZIP），或下载作者提供的发布压缩包；**完整解压**。
2. 双击根目录的 `Install.cmd`。脚本会复制本地 CUR 文件至 `%LOCALAPPDATA%\LunaCursorPack`，备份当前指针方案并尝试创建桌面快捷方式。
3. 双击 `PointerSize.cmd` 打开系统鼠标指针大小设置。建议从第 2–3 档试起；实际大小取决于系统 DPI、设置及应用行为。
4. 想恢复时双击 `Restore.cmd` 或桌面恢复快捷方式。重复安装不覆盖首次保存的备份；恢复自定义主题时，原光标文件需仍在原位置。手动修改的指针尺寸需自行调回。

如果 Windows 安全功能阻止脚本，**不要为主题关闭系统防护**。可将 `cursors/` 放在固定目录，按 `Win + R` → `main.cpl` → 指针 → 浏览，逐一选择相应文件，再另存为方案。恢复系统默认也可在此完成。安装入口对该次 PowerShell 进程使用 `-ExecutionPolicy Bypass`，不改变全局执行策略；执行前可阅读 `manage-cursors.ps1`。

## 常用场景

![日常三种指针](docs/daily-use.png)
![四向探头与移动](docs/resize-and-move.png)
![加载与等待](docs/loading.png)

配图由实际发布 CUR 图像合成；操作界面为场景示意，并非 Windows 实机截图。部分应用或游戏自带光标，不一定遵循系统主题。

## 状态映射

| Windows 状态 | 角色造型 | 文件 |
| --- | --- | --- |
| 正常选择 | 红温持刀露娜 | `normal_select.cur` |
| 帮助选择 | 疑惑露娜 | `help_select.cur` |
| 后台运行 | 跑路露娜 | `working_in_background.cur` |
| 忙 / 等待 | 大哭露娜 | `busy.cur` |
| 精确选择 | 射箭露娜 | `precision_select.cur` |
| 文本选择 | 射箭露娜 | `text_select.cur` |
| 手写 | 爱心露娜 | `handwriting.cur` |
| 不可用 | 气急败坏露娜 | `unavailable.cur` |
| 垂直调整 | 向上探头露娜 | `vertical_resize.cur` |
| 水平调整 | 向左探头露娜 | `horizontal_resize.cur` |
| 斜向调整 ↖↘ | 向左上探头露娜 | `diagonal_resize_nwse.cur` |
| 斜向调整 ↙↗ | 向右上探头露娜 | `diagonal_resize_nesw.cur` |
| 移动 | 星星眼露娜 | `move.cur` |
| 候选选择 | 得意露娜 | `alternate_select.cur` |
| 链接选择 | 非洲之心露娜 | `link_select.cur` |
| 位置选择 | 侦查露娜 | `location_select.cur` |
| 人员选择 | 星星眼露娜 | `person_select.cur` |

四向拉伸光标分别使用固定的探头朝向（上、左、左上、右上）；静态 CUR 不会根据实际拖动的正负方向实时翻转。

## 源码与二次配置

```text
luna-meow-cursors/
├── assets/artwork.png          # 12 格透明角色素材
├── cursors/                    # 17 个可直接安装的 CUR 文件
├── scripts/build_cursors.py    # 图像切分、方向、定位符和合成
├── scripts/cursor_format.py    # CUR 编码与解码
├── tests/test_cursors.py       # 映射、帧尺寸、热点、透明掩码检查
├── docs/                       # 总览与场景图
├── manifest.json               # 状态、素材、分辨率及热点
├── manage-cursors.ps1          # 当前用户安装/恢复逻辑
├── Install.cmd
├── Restore.cmd
├── PointerSize.cmd
└── requirements.txt
```

仅在修改素材或重新生成光标时，需要 Python 3.12（推荐）及 Pillow：

```powershell
python -m pip install -r requirements.txt
python scripts/build_cursors.py
python -m unittest discover -s tests -v
```

在 `scripts/build_cursors.py` 中修改 `CHARACTER_SCALE`（0.92）、`SYMBOL_SCALE`（1.0）、`MAPPING`（素材编号 1–12，从左到右、从上到下）或 `RESIZE_POSES`（方向）。生成后运行 `Install.cmd`。宣传图为发布版静态图片，自定义后不会自动更新。

## 验证与限制

本发布包的 17 个 CUR 文件与 V3 成品逐字节一致。已在本地验证所有 85 个尺寸帧的编码、透明掩码、热点及映射一致性。仓库附有 GitHub Actions 验证配置（包含 PowerShell 语法检查），尚未在 GitHub 上运行；本轮未进行真实 Windows 安装/恢复测试。

## 素材声明

非官方同人主题，与《三角洲行动》及其官方运营方无隶属或授权关系。原角色 IP 及相关第三方参考作品权利归相应权利人所有；角色贴纸为依据用户提供的参考图生成的同人素材。发布前请确认可公开分享的权利范围。当前未指定代码开源许可证，也未对素材授予再分发、商用等权利；如需开源，请由实际权利人明确选择代码许可证并单独说明素材使用范围。详见 [ASSET_NOTICE.md](ASSET_NOTICE.md)。
