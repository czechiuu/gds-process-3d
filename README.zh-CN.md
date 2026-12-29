# GDS Process 3D · 从二维版图到可编辑的三维模型

**[上海交通大学 · 刘清坤课题组主页 ↗](https://www.microroboticsliu.com/)**

给 AI 助手一份 **GDSII 版图和图层表**，让它用 KLayout 核对几何，在 Blender 中把图层搭成独立零件。你可以隐藏某层看内部走线，拆开模型看层间关系，也可以根据工艺记录制作论文插图。

[English](README.md) · [看 25 秒演示（英文）](examples/gallery/demo.md) · [浏览示例与版图](examples/gallery/) · [MIT 许可](LICENSE)

[![悬臂梁保持在左上角，微齿轮、梳齿、微环、电感、柔性互连、微流道、微镜与倒装芯片从平面版图逐渐立起](examples/gallery/layout-to-model.webp)](examples/gallery/demo.md)

**一套技能，多种设计。** 想看线圈中心的引线如何从下方穿出，可以从[螺旋电感](examples/gallery/spiral/)开始。想看去除牺牲层后哪些结构还留在原处，可以打开[微悬臂梁](examples/cantilever/)。

## 安装并试用

安装 [Node.js](https://nodejs.org/) 后，在项目目录运行以下命令，按提示选择使用的 AI 助手。

```sh
npx skills add czechiuu/gds-process-3d
```

本地建模还需要单独安装 [KLayout](https://www.klayout.de/) 和 [Blender](https://www.blender.org/)。装好后，可以把下面这段话发给助手。

> 用 gds-process-3d 读取自带示例 examples/gallery/spiral 里的 spiral.gds 和 process_plan.json。找到线圈中心的过孔，沿着底层引线追踪到右下焊盘。用同一视角给我一张装配图和一张爆炸图，再保存可编辑的 Blender 模型。

[查看版图与层高表](examples/gallery/README.md) · [下载做好的悬臂梁模型](https://github.com/czechiuu/gds-process-3d/releases/download/mems-cantilever-v1/MEMS-Cantilever.zip)

<details>
<summary>手动安装到 Codex 或 Claude Code</summary>

在项目根目录选择一条命令。

```sh
# Codex
git clone https://github.com/czechiuu/gds-process-3d.git .agents/skills/gds-process-3d

# Claude Code
git clone https://github.com/czechiuu/gds-process-3d.git .claude/skills/gds-process-3d
```

也可以[下载仓库 ZIP](https://github.com/czechiuu/gds-process-3d/archive/refs/heads/main.zip)，解压后将文件夹改名为 `gds-process-3d`，放入对应的 skills 目录。确保 [SKILL.md](SKILL.md) 直接位于该文件夹中。

</details>

## 选一个接近你课题的结构

| 示例 | 在三维视图里看什么 |
| --- | --- |
| [微齿轮组](examples/gallery/gears/) · [梳齿驱动器](examples/gallery/comb/) · [扫描微镜](examples/gallery/mirror/) | 轮齿间隙、交错梳齿和两条正交转轴 |
| [微环谐振器](examples/gallery/ring/) · [螺旋电感](examples/gallery/spiral/) | 波导与微环的间隙、线圈下方的跨线 |
| [微流控混合器](examples/gallery/mixer/) · [柔性互连](examples/gallery/flex/) · [倒装芯片](examples/gallery/flip/) | 流道边界、蛇形桥和芯片下方的铜柱 |

[查看高清中文图集](examples/gallery/gallery-cn.webp)。示例均为合成版图，颜色和层高用于说明结构关系，器件分别取景。视频用动画演示建模过程，时长不代表实际计算耗时。

## 从同一个模型生成工艺图

![悬臂梁制作与释放过程，最后去除橙色牺牲层，保留锚点、金走线和梁端通孔](examples/GDS-Process.gif)

解压[悬臂梁独立示例包](https://github.com/czechiuu/gds-process-3d/releases/download/mems-cantilever-v1/MEMS-Cantilever.zip)，在 Blender 中打开 `output/cantilever.blend`。第 **1–4 帧**是加工与释放过程，第 **5 帧**是释放前的爆炸图。橙色牺牲层移除后，梁端的 20 个孔仍然贯通。用 Inkscape 打开 `output/overview.svg` 可以修改文字和箭头，请保留同目录的 PNG。

[重新生成悬臂梁](examples/cantilever/) · [二维版图](examples/cantilever/layout.svg) · [爆炸图](examples/cantilever/step-05.png) · [中文海报](examples/cantilever/poster.zh-CN.png)

## 换成自己的版图

| 提供的资料 | 可以让助手完成的工作 |
| --- | --- |
| GDSII 文件 | 检查顶层单元、图层与 datatype、孔洞及平面轮廓 |
| 再提供保留区域、材料、底面高度与厚度 | 建立可编辑的三维模型，生成装配图和爆炸图 |
| 再补充逐步新增、保留和移除的工艺记录 | 用同一视角生成各步渲染图和可编辑 SVG 标注 |

仅凭图层编号无法确定材料、掩模极性或工艺顺序。助手会先核对缺失信息，再根据你的设计建模。示例用于几何和工艺示意，不涉及器件性能仿真或可制造性验证。

**保护版图。** 随附脚本在本地运行。检查文件可能包含路径、文字和可重建的几何坐标。请勿将保密数据提交到公开仓库，使用 AI 助手前请确认其数据处理方式。

<details>
<summary>复现装配示例与运行测试</summary>

装配示例需要 Python 3.10 或以上版本、带内置 Python 的 KLayout 应用和 Blender。定位柱与框架使用相同的图层编号和不同的 datatype，最后一步仅移除定位柱。

```sh
python scripts/check_environment.py
python examples/run_demo.py --output demo-output
```

打开 `demo-output/fixture.blend` 或 `demo-output/overview.svg`。每次运行请选择新目录。没有 Blender 时，可以执行 `python examples/run_demo.py --no-render --output demo-output-audit`。若环境检测返回 `null`，可用 `KLAYOUT_BIN` 或 `BLENDER_BIN` 指定程序路径。

```sh
python scripts/test_validate_process.py
klayout -b -r scripts/test_inspect_gds.py
```

[图集示例检查](examples/gallery/) · [文件格式与命令](references/contracts.md) · [装配示例](references/synthetic-example.md) · [建模与渲染说明](references/model-and-render.md)

</details>

[反馈问题](https://github.com/czechiuu/gds-process-3d/issues) · [实验室主页](https://www.microroboticsliu.com/) · [MIT 许可](LICENSE) · © 2026 czechiuu
