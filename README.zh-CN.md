# 从 GDS 版图到三维微纳加工工艺图

[English](README.md) · [悬臂梁示例](examples/cantilever/) · [下载独立示例包（7.83 MB）](https://github.com/czechiuu/gds-process-3d/releases/download/mems-cantilever-v1/MEMS-Cantilever.zip) · [MIT 许可](LICENSE)

给 AI 助手一份 **GDS 版图、图层映射表和工艺记录**，让它用 KLayout 检查图形和孔洞，在 Blender 中按工序搭建模型。各步沿用同一套几何和相机位置，方便你对照论文中的加工步骤。模型可以继续修改，图里的文字和箭头也可以在 SVG 中单独编辑。

![同一份 GDS 版图对应四步工艺，依次展示锚点和牺牲层、带孔悬臂梁、金走线与释放后的结构](examples/GDS-Process.gif)

**看最后两帧的橙色牺牲层。** 去除它后，左侧锚点仍然固定，梁端的 20 个孔和金走线保持原位。这是一份合成版图，厚度经过夸张。示意图假设释放后悬臂梁保持平直，未模拟实际形变。

[看二维版图](examples/cantilever/layout.svg) · [看爆炸图](examples/cantilever/step-05.png) · [下载 GDS](https://github.com/czechiuu/gds-process-3d/raw/refs/heads/main/examples/cantilever/cantilever.gds) · [下载 Blender 模型](https://github.com/czechiuu/gds-process-3d/raw/refs/heads/main/examples/cantilever/cantilever.blend) · [中文海报](examples/cantilever/poster.zh-CN.png)

## 安装 Skill

已安装 Node.js 的用户可以在项目根目录运行以下命令，再选择使用的 AI 助手。

```sh
npx skills add czechiuu/gds-process-3d
```

这条命令安装 Skill 和示例。要在本地生成三维图，还需单独安装 [KLayout](https://www.klayout.de/) 和 [Blender](https://www.blender.org/)。也可以先[查看四步工艺图](examples/cantilever/overview.png)。

<details>
<summary>手动安装到 Codex 或 Claude Code</summary>

在项目根目录选择一条命令。

```sh
# Codex
git clone https://github.com/czechiuu/gds-process-3d.git .agents/skills/gds-process-3d

# Claude Code
git clone https://github.com/czechiuu/gds-process-3d.git .claude/skills/gds-process-3d
```

如果通过 ZIP 下载，解压后将文件夹改名为 `gds-process-3d`，放在对应的 skills 目录，确保 [SKILL.md](SKILL.md) 直接位于该文件夹中。

</details>

## 不用自己的版图也可以试

### 示例一 · MEMS 悬臂梁

[下载仓库 ZIP](https://github.com/czechiuu/gds-process-3d/archive/refs/heads/main.zip) 并解压，进入 [examples/cantilever](examples/cantilever/)。

- 用 KLayout 打开 `cantilever.gds`，检查 5 个图层和梁端的 20 个孔。
- 用 Blender 打开 `cantilever.blend`，第 1–4 帧是四步工艺，第 5 帧是释放前的爆炸图。
- 用 Inkscape 打开 `overview.svg` 修改文字和箭头。请把四张引用的 PNG 与 SVG 放在同一个目录。

在仓库根目录运行以下命令可重新生成示例。此处使用独立的 KLayout Python 包，测试环境为 Linux、Python 3.12 和 Blender 4.3.2。

```sh
python -m pip install klayout==0.30.12
python examples/cantilever/prepare.py build/cantilever
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python examples/cantilever/render.py -- build/cantilever
```

只检查几何和工艺状态时，执行前两条即可。想先快速预览，可在第三条命令末尾追加 `--draft`。每次重新生成请选择新目录。

### 示例二 · 装配与移除

![定位柱和框架属于同一个 GDS 层的不同 datatype，最后只移除定位柱](examples/preview.png)

定位柱和框架使用同一图层编号和不同的 datatype。最后一步移除橙色定位柱，保留框架和导向环。这个示例需要 Python 3.10 或以上版本、带内置 Python 的 KLayout 应用和 Blender。

```sh
python scripts/check_environment.py
python examples/run_demo.py --output demo-output
```

缺少 Blender 时，可用 `python examples/run_demo.py --no-render --output demo-output-audit` 运行几何和工艺检查。若环境检测返回 `null`，可通过 `KLAYOUT_BIN` 或 `BLENDER_BIN` 指定程序完整路径。

## 用自己的 GDS 画图

提供版图、图层映射和工艺说明后，可以直接向助手提出以下要求。

> 先检查顶层单元、图层与 datatype、孔洞及套准关系。根据工艺记录列出每一步新增、保留和移除的结构。缺失的材料、掩模极性和工艺顺序请先向我确认。先给出统一视角的低分辨率预览，再输出可编辑的 Blender 模型、无标注渲染图和带可编辑文字与箭头的 SVG，并注明哪些厚度经过夸张。

只有 GDS 时，可以检查几何和预览图层。材料、掩模极性与工艺顺序需要从工艺记录中确认。两个示例的渲染脚本都针对各自的结构编写，换用其他器件时，助手需要根据实际版图重新建模。

**版图保密。** 几何检查、状态验证和渲染脚本在本地运行。检查结果可能包含文件路径、版图文字和可重建的几何坐标。请勿把保密版图和生成文件提交到公开仓库，使用 AI 助手前请确认其数据处理方式。

[文件格式与命令](references/contracts.md) · [建模与渲染说明](references/model-and-render.md) · [反馈问题](https://github.com/czechiuu/gds-process-3d/issues) · [实验室主页](https://www.microroboticsliu.com/)

如果这套流程帮你完成了工艺图，欢迎给项目点一颗 Star。
