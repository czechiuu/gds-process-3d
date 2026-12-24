# From layout to model · 从版图到三维结构

[Project home](../../README.md) · [中文主页](../../README.zh-CN.md) · [25-second film](demo.md) · [中文图集](gallery-cn.webp)

![Rendered models of a perforated beam, gears, electrodes, waveguides, a winding, interconnects, channels, a mirror and a packaged chip](gallery-en.webp)

## Pick a design · 选择示例

Open a GDS file in KLayout. Each plan maps a layer/datatype pair to a named part, a base elevation and a display thickness in µm.

用 KLayout 查看版图，再打开同一行的图层表。表中每个零件都对应一个图层与 datatype 组合，并注明底面高度和显示厚度，单位为 µm。

| Design · 器件 | Layout | Layer map · 图层表 | Detail to inspect · 观察重点 |
| --- | --- | --- | --- |
| Cantilever · 微悬臂梁 | [GDS](../cantilever/cantilever.gds) | [Plan](../cantilever/process_plan.json) | 20 holes in the beam · 梁端通孔 |
| Microgears · 微齿轮组 | [GDS](gears/gears.gds) | [Plan](gears/process_plan.json) | Mesh and axle clearances · 轮齿和轮轴间隙 |
| Comb drive · 梳齿驱动器 | [GDS](comb/comb.gds) | [Plan](comb/process_plan.json) | Interleaved fingers · 交错梳齿 |
| Ring resonator · 微环谐振器 | [GDS](ring/ring.gds) | [Plan](ring/process_plan.json) | Two bus waveguides · 双总线波导 |
| Spiral inductor · 螺旋电感 | [GDS](spiral/spiral.gds) | [Plan](spiral/process_plan.json) | Via and underpass · 过孔与底层跨线 |
| Stretchable interconnects · 柔性互连 | [GDS](flex/flex.gds) | [Plan](flex/process_plan.json) | Serpentine bridges · 蛇形桥 |
| Micromixer · 微流控混合器 | [GDS](mixer/mixer.gds) | [Plan](mixer/process_plan.json) | Two inlets and a winding channel · 双入口与弯曲流道 |
| Scanning micromirror · 扫描微镜 | [GDS](mirror/mirror.gds) | [Plan](mirror/process_plan.json) | Gimbal and hinges · 万向环与铰链 |
| Flip chip · 倒装芯片 | [GDS](flip/flip.gds) | [Plan](flip/process_plan.json) | Copper pillar array · 铜柱阵列 |

## Build the spiral inductor · 复现螺旋电感

Run from the repository root with Python 3.12 in a virtual environment and Blender 4.3.2 on your path. The first two commands also work without Blender. Use a fresh output folder each time.

在仓库根目录运行以下命令。建议使用 Python 3.12 虚拟环境，并将 Blender 4.3.2 加入系统路径。只核对几何和图层时运行前两条即可。每次使用新的输出目录。

```sh
python -m pip install klayout==0.30.12
python examples/gallery/prepare.py spiral build/spiral
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python examples/gallery/export.py -- build/spiral
```

Open `build/spiral/spiral.blend` in Blender. Hide **Copper winding** in the **Device** collection. Follow **Crossover feed** from the center via to the lower pad. Toggle the winding back on to see how the feed passes underneath. You can also rotate `build/spiral/spiral.glb` in a glTF viewer.

在 Blender 打开 `build/spiral/spiral.blend`。展开 **Device**，隐藏 **Copper winding**，就能沿 **Crossover feed** 从中心过孔看到右下角的焊盘。重新显示线圈，观察引线如何从下方穿过。也可以在 glTF 查看器里打开 `build/spiral/spiral.glb`。

Replace `spiral` in the example name and output path with `cantilever`, `gears`, `comb`, `ring`, `flex`, `mixer`, `mirror` or `flip`. For a cantilever with process keyframes, use the [separate fabrication example](../cantilever/).

换用其他示例时，请同时替换示例名与输出目录名。图集导出的是可编辑静态场景。需要用时间轴逐步查看悬臂梁的制作和释放过程时，请用[工艺示例](../cantilever/)。

## Check the layouts · 验证版图

```sh
python examples/gallery/check.py
```

[The check](check.py) compares each source file to its recorded digest, inspects its GDS layers, validates the plan and checks the final visible parts. [Preparation](prepare.py) writes `geometry.json` and `process_states.json`. [Export](export.py) builds the meshes. These commands use the included examples. For a new design, supply its own layer map and process notes to [the skill](../../SKILL.md).

检查脚本会核对文件摘要、图层、示意步骤与最终可见零件。准备脚本输出几何数据和各步可见结构，再由 Blender 导出模型。脚本适用于本目录列出的合成示例。换用自己的设计时，请向助手提供相应的图层表与工艺记录。

All examples are synthetic. Heights, materials and colors are illustrative. Grouping layers by elevation helps explain a stack and does not establish fabrication order. The film has its own lighting and animation. The models contain no simulation results.

全部示例均为合成版图。层高、材料和颜色用于示意。按高度分组仅用于查看堆叠关系，实际工序请以工艺记录为准。宣传片单独制作了灯光和运镜，模型不含性能仿真结果。
