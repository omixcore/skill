# 科研绘图统一规范 / Scientific Figure Standards

本规范适用于仓库内所有科研图件、统计图、组学图、进化树、基因结构图、网络图和机制示意图。**字体规范是硬性要求；数据图形的配色则应参考仓库中的示例图片，并按图件类型选择，不使用一套颜色强行套用所有图。**

## 1. 必须统一的基础规范 / Mandatory Figure Standards

### 1.1 字体与文字颜色（最高优先级）

所有可见文字均执行以下设置，不允许只设置主题字体而遗漏单独绘制的文字图层：

- **字体**：Arial。
- **默认字号**：除子图编号/面板标签外，所有可见文字均为 7 pt。
- **默认字重**：除子图编号/面板标签外，均为 Regular / normal / 400，不加粗；禁止其他文字使用 bold、semibold 或 heavy。
- **文字颜色**：纯黑色 **`#000000`**（RGB 0, 0, 0），不得使用深灰、浅灰或其他彩色替代。
- **适用范围**：总标题、分面标题、坐标轴标题、刻度数字、图例标题与条目、数据标签、基因/物种名称、节点标签、显著性标记、统计注释、比例尺文字及图内其他说明均为 Arial 7 pt Regular；子图编号/面板标签（A、B、C……）为大写 Arial Bold 10 pt。
- **小标题与图注**：统计图、结果图和复合图子面板默认省略图内小标题及可由图注说明的分面标题。保留大写面板编号（A、B、C……）、必要的坐标轴名称、单位、刻度、图例和组别标签。模式图、机制图可保留帮助读者理解结构或过程的简短小标题，图内节点、步骤和箭头仅用简洁标注。图注按面板编号逐一说明各面板展示什么，并在适用时交代样本或处理、对比方向、符号和颜色含义、样本量及统计信息，使读者能够独立读懂图。
- **表格样式**：使用三线表，仅保留顶线、表头下方横线和底线，省略竖线和其余网格线。表头和表体均不填充背景色。首行表头用黑体加粗，文字为纯黑。
- **字体层级**：子图编号/面板标签是唯一默认字号与字重例外，必须使用大写字母、Arial Bold、10 pt；其余文字不通过加粗、彩色文字或随意放大字号制造层级。确有必要时，仅按规范使用斜体（例如期刊要求的基因/物种命名），其余仍保持 Arial、7 pt、非粗体和纯黑。
- **禁止遗漏**：`theme()`、全局 rcParams 或默认主题设置不一定能覆盖 `geom_text()`、`annotate()`、树标签、网络节点标签、热图注释和第三方绘图函数单独生成的文字。必须逐层检查并显式设置文字颜色、字号和字重；面板编号必须单独显式设为 10 pt Bold，不能被 7 pt 全局主题覆盖。

**文字颜色与数据配色必须分开处理：文字始终纯黑；数据点、数据线、热图色块、分组色带和流程模块可以使用参考图中的颜色。不得把“纯黑字体”误解为“整张图只能使用黑白色”。**

### 1.2 线条、边框与箭头

- 坐标轴、刻度线、结构边框、连接线和流程箭头原则上使用纯黑色 `#000000`，标准线宽 **0.5 pt**。
- 数据曲线、拟合线或具有明确数据含义的连线可使用参考图配色，但同一类别在不同面板中必须保持一致。
- 箭头头部与连接线应为一体，避免分离、错位或线段重叠。
- 避免不必要的粗边框、阴影、渐变和装饰线；线条应服务于信息表达。

### 1.3 页面与文件格式

- **页面**：A4 竖版；四周页边距不超过 25 mm。根据图件内容合理布局，不要求铺满整页。
- **输出**：优先同时提供 PDF 和 SVG 矢量文件。
- **可编辑性**：文字保留为文本，不转曲；线条、箭头、图形和标注尽量保持独立可编辑；不得将整张图栅格化后冒充矢量图。
- **复制与缩放**：保持宽高比、元素相对位置和线宽关系；复制、粘贴及等比例缩放后不应变形或错位。
- **布局**：对齐规范、比例协调、间距适当；避免拥挤、元素碰撞或无意义的大面积留白。

### 1.4 坐标轴与绘图区比例：默认正方形

- **默认要求**：所有具有常规 X/Y 直角坐标轴的科研统计图，坐标轴内部的绘图区（panel / axes box）默认采用 **1:1 正方形**，即绘图区宽度与高度相等。
- **适用图件**：散点图、火山图、相关性图、箱线图/小提琴图、柱状图、折线图、回归图及其他具有 X/Y 坐标轴的定量图。多面板图中，各子图的绘图区也应分别保持正方形；整张组合图或 A4 页面不要求为正方形。
- **正方形的定义**：指坐标轴绘图区边框的宽高比为 1:1，不是要求 X 轴和 Y 轴的数值范围相同，也不是要求每个数据单元或热图格子都为正方形。
- **避免数据变形**：不得通过拉伸数据或改变数值来凑成正方形。对于地图、显微图像、空间坐标、几何测量或其他要求 X/Y 单位等比例的图件，应优先保持真实空间比例（equal data-unit aspect ratio）；如与正方形绘图区冲突，以科学几何准确性为准，并在图件设计中说明例外。
- **特殊图件**：进化树、Circos、网络图、热图、基因结构图和流程示意图没有常规 X/Y 数值坐标轴时，不强制改变其数据布局；应按数据结构和可读性合理布局，避免压缩、拉伸或破坏原始比例。
- **实现方式**：R/ggplot2 优先使用 `theme(aspect.ratio = 1)` 设置正方形绘图区；Python/matplotlib 使用 `ax.set_box_aspect(1)`。注意这与 `coord_fixed()` 或 `ax.set_aspect("equal")` 不同：后两者控制 X/Y 数据单位的物理比例，不应为了得到正方形而盲目使用。

## 2. 配色与视觉风格：以仓库示例图片为准 / Reference-driven Color and Visual Style

绘图前必须先检查仓库中的示例图片，选择与当前图件类型最接近的参考，而不是直接套用软件默认主题。

### 2.1 参考图库

**通用流程图、机制图和综合示意图：**

- [plotting/references/](references/)：包含流程图、系统架构图和综合信息图示例。其视觉特点包括白色或极浅色背景、低至中等饱和度的蓝色/蓝紫色、青绿色/鼠尾草绿、淡紫色、橙色和少量粉色；以黑色箭头和清晰边框维持结构。
- [plotting/references/README.md](references/README.md)：查看各参考图片的配色、布局和适用特点。

**科研分析图和组学图：**

- [基因家族分析示例图集](../genomics/gene-family-analysis/examples/README.md)：包括进化树、Domain/Motif 架构、启动子元件热图、跨物种共线性、染色体定位、Ka/Ks、PPI 网络、表达热图及组合图。
- 应优先选择与当前图件同类型的示例：进化树参考进化树，表达热图参考表达热图，不能用机制示意图的模块配色直接替代定量图的连续色标。

### 2.2 配色执行原则

1. **先选参考，再定颜色**：确定最接近的示例图片后，从原图提取主色、辅助色、强调色和背景色；必要时通过颜色取样获得 HEX/RGB 值，并记录在绘图脚本或项目配色表中。不得仅凭颜色名称猜测精确色值。
2. **整体低饱和、层次清楚**：优先采用示例图中柔和、协调的颜色关系，如浅蓝、蓝紫、青绿/鼠尾草绿、淡紫、柔和橙色和浅粉色。红色等高对比颜色仅用于少量重点强调。
3. **白色或极浅色背景优先**：除非所选参考图明确采用其他背景，否则优先使用白色背景；避免大面积深色背景和高饱和色块。
4. **颜色只编码图形，不改变文字规范**：数据点、分组色带、热图、模块填充和数据曲线可着色；所有文字仍须为纯黑 `#000000`。结构性箭头、坐标轴和主要边框保持黑色。
5. **类别颜色保持稳定**：同一物种、亚家族、组织、处理组或数据类型在同一图及相关图件中使用相同颜色，不得在不同面板中随意换色。
6. **热图按数据类型选色标**：连续数据使用有明确方向和图例的连续色标；具有正负变化或以 0 为中心的数据，使用以 0 为中点的发散色标；避免无意义的彩虹色标。必须标注色标范围、方向和单位/变换方式。
7. **兼顾可读性**：相邻类别应有足够区分度，并考虑色觉缺陷读者；不能只依靠颜色传递关键信息，还应配合线型、点形、标签或图例。
8. **不机械复制**：只借鉴参考图的视觉语言、配色关系和布局，不复制其数据、结论、研究对象或不适用于当前分析的标注。
9. **不强制单一调色板**：不同图件可根据数据类型使用不同的参考配色，但同一项目内相同类别的颜色映射必须一致。不得为了“统一”而把所有图都改成同一组颜色。

### 2.3 绘图前的参考检查

每次绘图前至少完成以下检查：

- 浏览 `plotting/references/` 和相关分析模块的示例图。
- 记录本次选用的参考图片文件名及选择原因。
- 从参考图提取实际使用的颜色，并建立本图的类别—颜色映射表。
- 确认背景、数据颜色、结构线条、图例和面板布局彼此协调。
- 如果当前环境无法读取某张被指定的参考图片，应明确说明并请用户提供图片；不得声称已经按不可访问的图片精确复现。

## 3. 代码实现提示 / Implementation Notes

### R / ggplot2

以下设置可作为全局起点。单独绘制的文字图层仍需显式设置 `colour`、`size` 和 `fontface`，防止被全局主题遗漏。

```r
theme(
  text = element_text(
    family = "Arial",
    size = 7,
    face = "plain",
    colour = "#000000"
  ),
  plot.title = element_text(
    family = "Arial", size = 7,
    face = "plain", colour = "#000000"
  ),
  axis.title = element_text(
    family = "Arial", size = 7,
    face = "plain", colour = "#000000"
  ),
  axis.text = element_text(
    family = "Arial", size = 7,
    face = "plain", colour = "#000000"
  ),
  legend.title = element_text(
    family = "Arial", size = 7,
    face = "plain", colour = "#000000"
  ),
  legend.text = element_text(
    family = "Arial", size = 7,
    face = "plain", colour = "#000000"
  ),
  strip.text = element_text(
    family = "Arial", size = 7,
    face = "plain", colour = "#000000"
  )
)
```

对 `geom_text()`、`annotate("text", ...)`、`geom_tiplab()`、热图行列名和其他独立文字图层，仍需逐项确认纯黑色、7 pt 和非粗体。

```r
theme(
  aspect.ratio = 1
)
```

For a standard square plotting panel, add `theme(aspect.ratio = 1)` to the plot theme. Use `coord_fixed()` only when equal physical lengths for one X unit and one Y unit are scientifically required; it is not a substitute for setting the panel box to a square.

### Python / matplotlib

```python
import matplotlib as mpl

mpl.rcParams.update({
    "font.family": "Arial",
    "font.size": 7,
    "font.weight": "normal",
    "axes.titleweight": "normal",
    "axes.labelweight": "normal",
    "text.color": "#000000",
    "axes.labelcolor": "#000000",
    "xtick.color": "#000000",
    "ytick.color": "#000000",
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "svg.fonttype": "none",
})
```

对单独创建的标题、注释和文本对象，仍需显式确认 `color="#000000"`、`fontsize=7` 和 `fontweight="normal"`。导出 SVG 时保留文本对象，避免将文字转成路径。

## 4. 交付前检查清单 / Final Figure Checklist

- [ ] 所有常规直角坐标系的 X/Y 绘图区均为正方形（1:1）；多面板图逐个面板执行，科学几何比例要求例外时需说明。
- [ ] 子图编号统一大写，使用 Arial Bold、10 pt、纯黑；其余所有文字均为 Arial、7 pt、Regular、非粗体。
- [ ] 所有文字均为纯黑 `#000000`，包括 10 pt 粗体面板编号及 7 pt 常规文字。
- [ ] 数据配色已参考仓库中相同类型的示例图片，而非随意采用默认调色板。
- [ ] 同一类别在不同面板和相关图件中的颜色映射一致。
- [ ] 结构线条、坐标轴、边框和箭头符合 0.5 pt 黑色线条规范。
- [ ] 图例、色标、单位、统计标记和注释清楚且与真实数据一致。
- [ ] PDF/SVG 可正常打开；文字仍为文本，图形元素可编辑。
- [ ] 页面为 A4 竖版，页边距不超过 25 mm，比例与布局协调。

---

## English Version

These standards apply to scientific figures, statistical plots, omics visualizations, phylogenetic trees, gene-structure diagrams, networks, and mechanistic illustrations. **Typography is mandatory and uniform; data colors should be selected from the repository's example figures according to figure type rather than forcing one palette onto every figure.**

### 1. Mandatory Typography and Figure Standards

#### 1.1 Typography and Text Color — Highest Priority

Every visible text element must follow the same settings. Do not rely on a global theme alone when text is drawn by separate plotting layers.

- **Font family:** Arial.
- **Default font size:** 7 pt for all visible text except panel identifiers/letters.
- **Default font weight:** Regular / normal / 400 for all text except panel identifiers; no other text may be bold, semibold, or heavy.
- **Text color:** Pure black, **`#000000`** (RGB 0, 0, 0). Do not substitute dark gray, light gray, or other colors.
- **Scope:** Main titles, facet titles, axis titles, tick labels, legend titles and entries, data labels, gene/species names, node labels, significance marks, statistical annotations, scale-bar text, and all other non-panel-label text are Arial 7 pt Regular. Panel identifiers/letters (A, B, C, …) are uppercase Arial Bold at 10 pt.
- **Subtitles and figure legends:** Omit in-panel subtitles and facet headings that can be explained in the figure legend by default in statistical, results, and composite figures. Retain uppercase panel letters (A, B, C, …), essential axis labels, units, ticks, keys, and group labels. Schematics and mechanistic diagrams may use short headings that clarify structure or process. Keep their node, step, and arrow labels concise. Describe each panel in the figure legend in panel-letter order and define the samples or treatments, comparison direction, symbols and colors, sample size, and statistical details as applicable so the figure can be interpreted independently.
- **Table style:** Use three horizontal rules only: the top rule, the rule below the header, and the bottom rule. Omit vertical rules and other gridlines. Leave all cells unshaded. Set the first-row header in bold black sans-serif type (Heiti for Chinese text).
- **Hierarchy:** Panel identifiers are the sole default typography exception: uppercase Arial Bold, 10 pt. Establish all other hierarchy through position, spacing, and layout rather than bold, colored text, or arbitrary font enlargement. Italics may be used only when required by scientific nomenclature or journal style; other text remains Arial, 7 pt, non-bold, and black.
- **No missed layers:** A global theme or rcParams may not override text created by `geom_text()`, `annotate()`, tree-label functions, network labels, heatmap annotations, or third-party plotting functions. Explicitly inspect and set the color, size, and weight of each text layer.

**Typography and data colors are separate. Text must always remain pure black; data points, data lines, heatmap cells, group tracks, and workflow modules may use colors sampled from the repository's examples. Pure-black typography does not mean that every figure must be monochrome.**

#### 1.2 Lines, Borders, and Arrows

- Use pure black `#000000` and a standard line width of **0.5 pt** for axes, tick marks, structural borders, connectors, and workflow arrows.
- Data curves, fitted lines, and other lines with explicit data meaning may use the selected reference palette. Keep category mappings consistent across panels.
- Arrowheads and connecting lines must form one integrated element without separation, misalignment, or unintended overlap.
- Avoid unnecessary heavy borders, shadows, gradients, and decorative lines.

#### 1.3 Page and Output

- **Page:** A4 portrait, with margins no greater than 25 mm. Use a balanced layout; the figure does not need to fill the page.
- **Output:** Prefer both PDF and SVG vector formats.
- **Editability:** Keep text as text rather than converting it to outlines. Keep lines, arrows, shapes, and annotations independently editable whenever possible. Do not rasterize the entire figure and present it as vector artwork.
- **Copying and scaling:** Preserve aspect ratio, relative element positions, and line-width relationships. Copying, pasting, and proportional scaling must not cause distortion or misalignment.
- **Layout:** Maintain consistent alignment, balanced proportions, and appropriate spacing. Avoid collisions, overcrowding, and meaningless empty space.

### 1.4 Square Coordinate Panels by Default

- **Default requirement:** For scientific plots with conventional Cartesian X/Y axes, the plotting panel (panel / axes box) must default to a **1:1 square**, with equal panel width and height.
- **Applicable figures:** Scatter plots, volcano plots, correlation plots, boxplots/violin plots, bar charts, line plots, regression plots, and other quantitative plots with X/Y axes. In multi-panel figures, each subplot's plotting panel should independently remain square. The complete composite figure or A4 page does not need to be square.
- **Definition:** A square panel means that the plotting area's bounding box has a 1:1 width-to-height ratio. It does not require equal numerical ranges on the X and Y axes, nor does it require every heatmap cell or data element to be square.
- **Prevent distortion:** Never stretch data or alter values merely to force a square panel. For maps, microscopy images, spatial coordinates, geometric measurements, and other plots where X/Y units must have equal physical scale, preserve the true spatial aspect ratio (equal data-unit aspect ratio). If that conflicts with a square panel, scientific geometric fidelity takes priority; document the exception in the figure design.
- **Specialized figures:** Phylogenetic trees, Circos plots, networks, heatmaps, gene-structure diagrams, and workflow illustrations without conventional numerical X/Y axes are not forced into a square data layout. Arrange them according to data structure and readability without compressing, stretching, or distorting the content.
- **Implementation:** In R/ggplot2, use `theme(aspect.ratio = 1)` as the default for a square plotting panel. In Python/matplotlib, use `ax.set_box_aspect(1)`. This is different from `coord_fixed()` or `ax.set_aspect("equal")`, which control the physical ratio of X/Y data units and should not be applied blindly just to obtain a square panel.

### 2. Reference-driven Color and Visual Style

Inspect the repository's example images before drawing. Select a reference that is closest to the current figure type instead of applying a software default theme.

#### 2.1 Reference Galleries

**Workflow diagrams, mechanistic diagrams, and integrated illustrations:**

- [`plotting/references/`](references/) contains workflow, system-architecture, and information-graphic examples. Their visual language includes white or very light backgrounds, low-to-medium saturation blue/blue-violet, teal/sage green, pale purple, orange, and limited pink, with black arrows and clear borders.
- See [`plotting/references/README.md`](references/README.md) for the palette, layout, and intended use of each reference.

**Scientific analysis and omics figures:**

- The [Gene Family Analysis Figure Gallery](../genomics/gene-family-analysis/examples/README.md) includes phylogenies, domain/motif architectures, promoter-element heatmaps, inter-species synteny, chromosome maps, Ka/Ks plots, PPI networks, expression heatmaps, and composite figures.
- Select an example of the same figure type whenever possible: use a phylogeny as the reference for a phylogeny and an expression heatmap for an expression heatmap. Do not transfer an infographic module palette directly to a quantitative plot's continuous color scale.

#### 2.2 Palette Rules

1. **Select the reference first:** Identify the closest example, then sample its primary, secondary, accent, and background colors from the original image. Record HEX/RGB values in the plotting script or project palette file when useful. Do not guess exact values from color names.
2. **Prefer restrained colors:** Favor the soft, coordinated relationships used in the examples, such as light blue, blue-violet, teal/sage green, pale purple, soft orange, and pale pink. Reserve high-contrast colors such as red for limited emphasis.
3. **Prefer white or very light backgrounds:** Use a white background unless the selected reference clearly supports another treatment. Avoid large dark backgrounds and highly saturated blocks.
4. **Keep text separate from data colors:** Data points, group tracks, heatmap cells, module fills, and data curves may be colored. All text must remain pure black `#000000`. Structural arrows, axes, and major borders remain black.
5. **Keep category mappings stable:** Use the same color for the same species, subfamily, tissue, treatment, or data type within a figure and across related figures.
6. **Choose heatmap scales according to the data:** Use a clearly labeled sequential scale for continuous data and a diverging scale centered at zero for signed or zero-centered data. Avoid meaningless rainbow scales. State the range, direction, and unit or transformation.
7. **Maintain readability:** Adjacent categories must remain distinguishable, and color-vision accessibility should be considered. Do not encode critical information by color alone; supplement it with line types, marker shapes, labels, or legends.
8. **Do not copy content:** Borrow only visual language, palette relationships, and layout—not data, conclusions, study subjects, or annotations that do not apply to the current analysis.
9. **Do not force one universal palette:** Different figure types may use different reference palettes. Within a project, however, the same category must retain the same color mapping.

#### 2.3 Pre-drawing Reference Check

Before each figure:

- Inspect `plotting/references/` and the relevant analytical example gallery.
- Record the selected reference filename and why it matches the current figure.
- Sample actual colors and create a category-to-color mapping for the figure.
- Check the harmony among the background, data colors, structural lines, legends, and panel layout.
- If a designated reference image cannot be accessed in the current environment, state the limitation and request the image. Never claim exact reproduction of an inaccessible reference.

### 3. Implementation Notes

#### R / ggplot2

Use the following as a global starting point. Set `colour`, `size`, and `fontface` explicitly for separately drawn text layers.

```r
theme(
  text = element_text(
    family = "Arial",
    size = 7,
    face = "plain",
    colour = "#000000"
  ),
  plot.title = element_text(
    family = "Arial", size = 7,
    face = "plain", colour = "#000000"
  ),
  axis.title = element_text(
    family = "Arial", size = 7,
    face = "plain", colour = "#000000"
  ),
  axis.text = element_text(
    family = "Arial", size = 7,
    face = "plain", colour = "#000000"
  ),
  legend.title = element_text(
    family = "Arial", size = 7,
    face = "plain", colour = "#000000"
  ),
  legend.text = element_text(
    family = "Arial", size = 7,
    face = "plain", colour = "#000000"
  ),
  strip.text = element_text(
    family = "Arial", size = 7,
    face = "plain", colour = "#000000"
  )
)
```

Explicitly check `geom_text()`, `annotate("text", ...)`, `geom_tiplab()`, heatmap row/column labels, and all other independent text layers for pure black, 7 pt, and non-bold styling. Draw panel tags separately as uppercase Arial Bold 10 pt, for example with `labs(tag = "A")` and `theme(plot.tag = element_text(family = "Arial", size = 10, face = "bold", colour = "#000000"))`.

#### Python / matplotlib

```python
import matplotlib as mpl

mpl.rcParams.update({
    "font.family": "Arial",
    "font.size": 7,
    "font.weight": "normal",
    "axes.titleweight": "normal",
    "axes.labelweight": "normal",
    "text.color": "#000000",
    "axes.labelcolor": "#000000",
    "xtick.color": "#000000",
    "ytick.color": "#000000",
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "svg.fonttype": "none",
})
```

For individually created non-panel text objects, explicitly verify `color="#000000"`, `fontsize=7`, and `fontweight="normal"`. Draw panel tags separately in uppercase Arial Bold 10 pt, for example `ax.text(0.02, 0.98, "A", transform=ax.transAxes, fontsize=10, fontweight="bold", color="#000000", va="top")`. Preserve text objects when exporting SVG rather than converting text to paths.

```python
ax.set_box_aspect(1)  # square plotting panel; does not force equal data-unit scales
```

Use `ax.set_aspect("equal")` only when the scientific geometry requires equal physical lengths for X and Y data units.

### 4. Final Figure Checklist

- [ ] Every conventional Cartesian X/Y plotting panel is square (1:1), including each panel in a multi-panel figure, unless scientific geometry requires a documented exception.
- [ ] Panel identifiers are uppercase Arial Bold, 10 pt; all other text is Arial, 7 pt, Regular, and non-bold.
- [ ] All text is pure black `#000000`, including 10 pt bold panel identifiers and 7 pt regular text.
- [ ] Data colors follow repository examples of the same or a closely related figure type rather than an arbitrary default palette.
- [ ] Category-to-color mappings remain consistent across panels and related figures.
- [ ] Structural lines, axes, borders, and arrows follow the 0.5 pt black-line standard.
- [ ] Legends, color scales, units, statistical marks, and annotations are clear and consistent with the actual data.
- [ ] PDF/SVG files open correctly; text remains text and graphical elements remain editable.
- [ ] The page is A4 portrait, margins are no greater than 25 mm, and proportions and layout are balanced.


## Specialized workflow / 专项工作流

For multi-panel omics figure redraws, panel alignment, exact 160 mm output, vector-PDF composition, vertical compression, and geometric compensation, apply the dedicated [Omics Composite Figure Skill](omics-composite-figure/SKILL.md). The panel-label exception is explicit: uppercase Arial Bold 10 pt in pure black; every other text element remains Arial 7 pt Regular in pure black. The workflow also defines mixed-source Multi-Figure Assembly and vector-preserving Surgical Vector Editing. Colored data marks and fills are encouraged when they encode information.
