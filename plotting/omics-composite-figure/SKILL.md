---
name: omics-composite-figure
description: Assemble mixed-source publication figures on a millimeter grid and perform surgical vector-PDF editing with geometry compensation, while preserving scientific data, editable vectors, and provenance. Use for multi-PDF/SVG/PNG/Excel/CSV composition, UMAP/PCA, DEG/DEP count bars, KEGG/GO enrichment bubbles, and PDF ContentStream editing.
---

# Omics Composite Figure / 多组学复合图绘制

## 中文版

### 1. 目标与适用范围

本 Skill 用于从真实分析结果、R 数据对象、TSV 表格、SVG 和既有矢量 PDF 中重绘、统一风格、精确排版并合并多组学复合图。典型面板包括 UMAP/PCA、DEG/DEP/DAP 数量统计、KEGG/GO 富集气泡图，以及与原稿 PDF 中既有面板的拼接。

适用任务：
- 从 RDA/RDS、TSV、CSV、SVG 或压缩包重绘组学图。
- 将新绘制的 A–C 面板与原稿 PDF 中的 D–H 面板合并。
- 统一 160 mm 图宽、7 pt 字体、面板边界、图例和刻度位置。
- 对已有矢量 PDF 进行纵向压缩，同时补偿字体、圆形、刻度和柱形尺寸，避免非等比例缩放造成变形。
- 输出 Illustrator 可编辑的矢量 PDF，并尽可能同时提供 SVG、绘图脚本、数据和质检记录。

本 Skill 不替代统计分析。图中的数量、P 值、富集结果、UMAP 坐标和组别信息必须来自实际输入数据或可核验的原始矢量图，不得为了美观而修改科学数据。

### 2. 不可覆盖的全局规范

本 Skill 与仓库的 Scientific Figure Standards 同时执行。发生冲突时，以用户最新明确要求和全局科研绘图规范为准：

- **画布尺寸：** 成品总宽度精确为 160.0 mm，高度不得超过 247.0 mm；目标期刊另有明确要求时，须经用户确认后调整。
- **字体：** Arial。
- **默认文字：** Arial 7.0 pt、Regular / normal / 400。
- **子图编号例外：** 面板编号统一大写（A、B、C……），Arial Bold、10 pt；不得再沿用 7 pt 或 9.5 pt 方案。
- **文字范围：** 除子图编号外，标题、坐标轴、刻度、图例、通路名称、数据标签和注释均为 Arial 7.0 pt Regular。
- **小标题与图注**：统计图、结果图和复合图子面板默认省略图内小标题及可由图注说明的分面标题。保留大写面板编号（A、B、C……）、必要的坐标轴名称、单位、刻度、图例和组别标签。模式图、机制图可保留帮助读者理解结构或过程的简短小标题，图内节点、步骤和箭头仅用简洁标注。图注按面板编号逐一说明各面板展示什么，并在适用时交代样本或处理、对比方向、符号和颜色含义、样本量及统计信息，使读者能够独立读懂图。
- **表格样式**：使用三线表，仅保留顶线、表头下方横线和底线，省略竖线和其余网格线。表头和表体均不填充背景色。首行表头用黑体加粗，文字为纯黑。
- **字重：** 除子图编号外，均为 Regular / normal / 400，不加粗。面板编号是唯一默认字重例外，必须使用 Arial Bold。
- **文字颜色：** 纯黑 #000000（RGB 0, 0, 0）。禁止深灰、浅灰、白色或彩色文字。柱内数字也必须为黑色，不得使用白色数字。
- **图形配色：** 数据点、分组标记、柱形、热图、气泡、色带和模块背景允许并应在需要时使用彩色；从仓库示例图库中选择相近图型并提取实际 HEX 色值。不得因文字必须纯黑而将整张图改成黑白或灰度图。
- **结构线条：** 坐标轴、面板边框、结构分隔线和连接线使用纯黑 #000000，标准线宽 0.5 pt；具体图型确需更细的辅助线时，仍使用黑色并记录线宽。
- **背景：** 优先纯白；避免未经需要的大面积深色背景、阴影和渐变。
- **矢量：** PDF/SVG 保留矢量路径和可编辑文字；不得把整张图栅格化后作为矢量图交付。
- **比例：** 压缩图形高度时，不得让字体、圆形、标记或其他几何对象发生非预期形变。常规 X/Y 坐标绘图区按 1:1 正方形规范执行；UMAP 等空间嵌入图须保留数据几何比例。

### 3. 输入检查与数据溯源

开始绘图前，先列出并检查输入文件，识别文件格式、编码、样本组别、比较方向和图件来源。

1. 将压缩包解压到独立中间目录；处理 UTF-8、GBK 等文件名编码，保留原始压缩包不变。
2. 对 RDA/RDS 文件，优先使用 R 原生读取；Python 可通过 rdata 等兼容库读取。记录对象名称、维度、列名、行名和数据类型。
3. 对 TSV/CSV，核对分隔符、编码、缺失值、重复行、样本名和数值列。
4. 对富集分析，使用真实 TERM2GENE、TERM2NAME、背景基因集和输入基因集复算超几何检验，并使用 Benjamini–Hochberg 方法计算调整后 P 值（p.adjust）。核对命中基因数、GeneRatio、背景大小、P 值和 p.adjust；不得只凭气泡大小或颜色反推数值。
5. 当提供原始 R SVG（尤其是 UMAP/t-SNE）时，优先从 SVG 提取点坐标、图层、颜色和标签。可根据 SVG 中坐标轴刻度拟合线性映射，恢复数据坐标与页面坐标关系；不得无必要地在 Python 中重新运行 UMAP，以免随机种子、实现或预处理差异改变点位。
6. 将核验后的数据和坐标保存为中间 JSON/TSV，并保留来源文件、校验和、转换脚本和参数记录。
7. 若数据无法复算或 SVG 不包含足够坐标信息，明确标记不可核验部分；不得编造坐标或统计值。

### 4. 画布、字体与配色

#### 4.1 页面和矢量输出

- 成品宽度精确为 160.0 mm，高度不得超过 247.0 mm。若高度超限，应先调整面板网格，不得通过拉伸图形或缩小 7 pt 正文来强行适配。
- 使用白色背景；页面外侧留白均衡。
- Matplotlib/PDF 输出优先使用 TrueType 字体嵌入（pdf.fonttype = 42、ps.fonttype = 42）；SVG 保留文本对象（svg.fonttype = none）。
- 交付前检查 PDF 页面尺寸、字体嵌入/替代情况、矢量对象和文字可选中性。
- 同时保留原始 PDF、压缩前 PDF、中间 PDF 和最终 PDF，禁止覆盖唯一原件。

#### 4.2 参考配色

以下颜色是本 Skill 的可用起点，不是强制所有图件使用同一调色板。优先检查仓库参考图片，并按图型提取颜色：

- UMAP 阶段色：珊瑚陶土色 #D6604D / 浅珊瑚填充 #F5D4CE；鼠尾草青绿 #4B9A7C / 浅绿填充 #CEE8DD；钢蓝 #4E80B4 / 浅蓝填充 #D2E2F2。
- UMAP 点色可分别使用 #C94E3A、#3A8266、#3B6D9E；基因型使用不同点形（例如圆形和三角形），必要时使用细白色点边框区分重叠。
- 上/下调数量条：钢蓝 #7B9EC7 与鼠尾草绿 #A9CCB8。条内数字必须为 7 pt 黑色；应保证填充色足够浅，使黑字清楚可读。
- 富集 p.adjust 连续色带：浅天蓝 #CFE3F7 至深蓝 #19579C；使用明确、连续且有方向的色标。
- 结构边框、分隔线和箭头使用黑色，不用灰色替代。
- 同一处理组、基因型、组织或方向在所有相关面板和图件中使用相同颜色。

### 5. 多面板布局与毫米坐标网格

使用毫米作为布局单位，建立可复用的 add_mm_axes 或等效坐标辅助函数。每个面板的位置、宽度、高度和间距均以明确的 mm 坐标定义，避免依赖自动布局造成边界漂移。

#### 5.1 拼多张图（Multi-Figure Assembly）

可执行入口：

~~~bash
paperpipe figure assemble --project ./my_project --layout ./figures/layout.json \
  --font-file ./fonts/Arial.ttf --bold-font-file ./fonts/Arial-Bold.ttf --dpi 300
~~~

布局文件示例（路径相对于 layout.json）：

~~~json
{
  "canvas": {"width_mm": 160},
  "grid": {"columns": 2, "rows": 2, "margin_mm": 2,
           "column_gap_mm": 3, "row_gap_mm": 3, "row_height_mm": 85},
  "panels": [
    {"source": "inputs/a.pdf", "page": 1, "row": 0, "column": 0},
    {"source": "inputs/b.svg", "row": 0, "column": 1},
    {"source": "inputs/c.png", "row": 1, "column": 0},
    {"source": "tables/volcano.csv", "row": 1, "column": 1}
  ]
}
~~~

支持 PDF（用 page 指定 1-based 页码）、SVG、PNG/JPEG/TIFF/BMP、CSV/TSV/TXT 和 XLS/XLSX；多 sheet 工作簿必须指定 sheet。表格根据已支持的字段模式重新绘制为矢量图，无法识别的表格会报错，不会猜测图型。可使用 fit=contain 或 fit=stretch。输出 PDF、SVG、300 DPI 预览、QC 报告、JSON manifest、SHA-256 清单和交付 ZIP。

支持将多份 PDF、SVG、高分辨率 PNG、Excel/XLSX、CSV/TSV 原始数据表和用户提供的自定义示意图组织为单张出版级复合图。按输入清单和用户指定顺序工作；多页 PDF 必须先确认具体页码，不得猜测目标页面。

- **毫米网格：** 为每个面板定义 x、y、宽度、高度、裁切框、缩放和间距，全部使用 mm 坐标。输出宽度精确为 160.0 mm，高度不超过 247.0 mm。
- **自动对齐：** 当前 CLI 的等宽网格模式会锁齐同列面板的 x/宽度和同行面板的 y/高度，保证面板外框按网格精确对齐；显式坐标模式按 0.1 mm 网格吸附。它尚不自动识别各源图内部坐标轴或水平基线，不能声称已完成内部轴线自动匹配。
- **面板编号：** 按最终阅读顺序自动连续编号为大写 A、B、C……；使用 Arial Bold 10 pt、纯黑 #000000，位置和基线统一。当前 CLI 会自动生成编号；若未安装 Arial Bold，则会回退 Helvetica-Bold 并在 QC 中警告，投稿前应提供 Arial Bold 字体文件。
- **统一视觉重量：** 引擎重绘的数据表面板使用仓库低饱和配色和统一线宽/字号。导入的 PDF/SVG/PNG 保留原有配色，不自动重着色，因为无法安全推断其颜色语义；用户应在源文件或明确的颜色映射表中先统一同一生物学类别。不同数据类型的连续色标不得为了统一而改变其统计含义。
- **数据表处理：** Excel/CSV/TSV 必须从实际数据生成可编辑矢量图或表格；先识别数据类型和列含义。结构不清或列名含义不明确时，标记待确认，不得猜测图型或统计量。
- **源对象保真：** PDF/SVG 的矢量路径和文字尽量保留；高分辨率 PNG 以嵌入式栅格对象保留，不声称已自动矢量化。自定义示意图请提供 PDF、SVG 或 PNG。最终 SVG 由页面矢量内容导出；复杂 PDF 资源未必能还原成独立可编辑的原始对象。
- **“无损”定义：** 对矢量源采用保留矢量对象的裁切、平移和比例变换；不承诺字节级无损。对 PNG 仅保留原始像素数据和嵌入分辨率，不通过重采样冒充无损矢量图。
- **超高处理：** 若内容无法在 247.0 mm 高度内排下，先调整网格和面板分配；若会造成文字低于 7 pt、数据几何变形或信息丢失，则停止并报告，不得强行压缩或裁切。

#### Panel A — UMAP / PCA

- 左右边界与 Panel B 及下方对应列严格对齐。
- 当展示原始 UMAP 坐标时，保持 x/y 数据几何比例，优先使用等比例显示；不得为了填满面板而独立拉伸坐标。
- 如果原始 x/y 轴跨度相差超过 3 倍，先检查原始坐标和 SVG 刻度映射，并将其标记为需复核；不得默认独立缩放。优先通过调整绘图区留白、面板尺寸或显示范围解决。只有原始图本身采用独立轴缩放、且有明确数据依据时，才可复现该显示方式，并在质检记录中说明。
- 使用填充点形编码基因型，例如圆形和三角形；点边框可使用细白线（约 0.45 pt）辅助区分重叠点。
- Genotype、Stage 等图例放置在空白区域，不能覆盖置信椭圆、数据点或关键标签。
- 所有图例文字仍为 Arial 7 pt、黑色、非粗体。

#### Panel B — 分组水平数量条形图

- 与 Panel A 的左右边界精确对齐。
- 条形最终厚度至少 2.20 mm，以容纳 7 pt 数字标签并保留上下视觉留白。
- Up/Down 使用不同的浅色填充，条内计数标签使用黑色 7 pt，不得使用白色文字。
- 条形之间保留清晰间隔；不使用多余阴影或渐变。
- 图例放在面板内部右侧的空白区，横坐标范围应预留足够空间，避免图例覆盖最长条形。
- 条形长度和数字必须来自实际统计结果，不能因排版而改变数量。

#### Panel C — 双半区富集气泡图

- 将 Up-enriched 和 Down-enriched 结果放入同一个外框，左右或上下区域按原图逻辑组织；外框边界与 Panel A/B 的组合高度精确对应。
- 中间使用黑色虚线分隔，线宽按结构线规范执行。
- 通路名称放在气泡行下方并在各自区域内居中；长名称可换成两行，不能碰到边框或中间分隔线。
- 图例放在外框内部左侧独立区域，并用黑色细线与主绘图区分开。
- Count 空心圆符号与 p.adjust 色带共享同一水平中心轴。
- Count 数字和 p.adjust 刻度数字共享同一左对齐坐标。
- Count 与 p.adjust 标题共享同一水平中心轴。
- 气泡大小映射到真实 Count 或指定统计量；颜色映射到真实 p.adjust。图例必须清楚标注映射含义。
- 所有通路标签、数字和图例标题均为黑色 7 pt。

### 6. 既有矢量 PDF 的测量、合并与纵向压缩

本节仅用于确有需要压缩高度或拼接既有 PDF 的任务。应先复制原件并保存中间版本；优先采用不改变内容流的裁剪和等比例排版。只有在非等比例压缩不可避免时，才进行 PDF 内容流级别的几何补偿。

#### 6.1 测量原始几何

- 使用 pdfplumber 或等效工具读取每页尺寸和对象边界。
- 提取每个面板的 x0、x1、top、bottom，以及矩形路径、面板字母、刻度文字和图例边界。
- 将 PDF 页面坐标换算为 mm，并确认坐标原点方向和旋转页面处理方式。
- 计算四条主要垂直边界轴：左列左/右边界、右列左/右边界；目标对齐误差不超过 0.1 mm。
- 同时记录面板字母列、刻度列、图例符号和数字的对齐坐标。
- 找到面板带之间的空白区域，优先通过 cropbox/crop 操作拆分，不要切断文字、刻度、误差线或数据对象。

#### 6.2 PDF 面板合并

- 使用 pypdf 或等效矢量 PDF 工具拆分、裁剪和合并页面。
- 通过 Transformation 的 scale 与 translate 设置目标位置；保存每个面板的原始尺寸、缩放因子和位移量。
- 合并后检查页面 MediaBox/CropBox、旋转方向、剪切路径和对象是否越界。
- 不将页面整体转为 PNG 后再嵌入 PDF；合并结果必须保留原始矢量对象。

#### 6.3 非等比例压缩的补偿

当纵向缩放 sy 小于横向缩放 sx 时，直接压缩会使圆形变椭圆、文字变扁或变高、刻度标签间距漂移。必须在 PDF 内容流中进行有针对性的补偿，并在渲染后验证。

**圆形路径补偿：**
- 识别由一个 m 操作和四个 c 贝塞尔曲线段构成的圆形路径。
- 仅当路径边界满足 |w − h| / max(w, h) < 0.05 时，将其作为圆形候选；还需排除明显为圆角矩形或其他闭合曲线的对象。
- 当前引擎以横向缩放 sx 为圆形目标尺度：以圆心为基准，预先将路径 y 坐标乘以 sx/sy，再应用页面缩放，使最终圆形直径与横向版面尺度一致。
- 只补偿确认的四段闭合三次贝塞尔圆形路径；不要将椭圆、圆角矩形或其他闭合曲线误判为圆，也不要改变气泡大小之间的相对统计关系。
- 该实现仅处理当前 CTM 为 identity 的路径；嵌套 cm、剪切路径和无法确认的曲线必须跳过并报告。

**文字矩阵补偿：**
- 当前引擎解析 BT/ET 和 Tm，并处理无显式 Tm 的文本对象；对未处于嵌套 cm 的文字矩阵应用一般二维矩阵补偿，因此水平文字和 90° 旋转标签均可保持字形比例。
- 在横向尺度为目标的模式下，文本矩阵线性部分按行分别乘以 sx/sx 与 sx/sy 的逆补偿因子；keep-size 模式以 1.0 为目标字号比例。文本平移位置仍按页面变换移动。
- 当前实现不修改 Tf，也不把文字转曲或栅格化；因此不需要对原始 TJ 字符间距数值再作二次补偿。若未来更改 Tf，必须重新实现并验证 TJ 的标签间距补偿。
- 嵌套 cm 下的文字对象会跳过并在 QC 报告中提示；不得声称这类文字已被补偿。
- 彩色框注释、上下标和紧凑图例刻度仍需通过最终预览检查；保持字符编码、字体资源和文本可选择性。

**TJ 多刻度间距补偿：**
- 仅对水平文字对象中的 TJ 数组执行。
- 仅当相邻标签间的大幅负向位移小于 −450 em-units 时，才考虑作为标签间距而不是普通字距。
- 当 Tf 按比例 k = new_tf / orig_sz 改变时，大幅负向跳距可按 val/k + chars_since_jump × 556 × (1 − 1/k) 补偿。
- 普通单词空格（约 −278 em-units）、小幅 kerning 和旋转文字不得应用该补偿。
- 补偿后逐个核对刻度文字中心是否位于对应刻度线下方；不得只检查首尾标签。

**柱形厚度补偿：**
- 当前引擎对单个填充的长条矩形（re 或四角 m/l 路径）使用保守几何启发式：宽高比至少 4、最终宽度至少 4 mm，且缩放后厚度低于 2.20 mm 时，以垂直中心为轴扩展到最终厚度至少 2.20 mm。
- 不改变条形长度、数据比例、计数值或中心位置；矩形若同时描边，描边厚度仍可能改变并会在 QC 中报告。
- 该启发式不能判断每个矩形的生物学语义，可能将细长的背景条或色带也识别为柱形；必须检查预览中的重叠、间距和图例。

**旋转轴标签基线：**
- 对上下堆叠的旋转 y 轴标签，先根据真实文字边界测量并调整基线。
- 若布局与参考图一致，可将上方标签约 +5 pt、下方标签约 −8 pt 作为初始补偿值；必须以渲染结果为准，不能将其作为所有 PDF 的固定常数。



#### 6.4 面板字母重排

- 若旧面板字母需重新编号，先用白色不透明遮罩覆盖旧字母区域，再绘制新字母。
- 新面板字母必须为大写 Arial Bold 10 pt、纯黑 #000000；不得再使用 7 pt 或 9.5 pt 方案。
- 新字母位置按统一面板字母列对齐，避免遮罩覆盖边框、数据或其他标注。

#### 6.5 当前引擎的实际实现范围

命令：

~~~bash
paperpipe figure compensate --project ./my_project --input ./source.pdf --target-width-mm 160 --target-height-mm 85 --text-mode keep-size
~~~

当前已实现并通过回归测试的部分：
- 保留 PDF 矢量内容，不将整页栅格化。
- 补偿未处于嵌套 cm 的文字矩阵，包括水平文字、旋转 90° 标签，以及未显式提供 Tm 的文本对象。
- 识别当前 CTM 为 identity 的四段闭合三次贝塞尔圆形路径，并以横向缩放 sx 为目标尺度补偿。
- 对简单水平/垂直 m/l 描边路径调整线宽。
- 对满足几何阈值的简单长条填充矩形启用柱厚启发式扩展，最终厚度目标至少 2.20 mm；该启发式可能误判背景条带，必须人工检查。
- 输出 PDF、300 DPI 预览、QC 报告、JSON manifest 和 SHA-256 校验和；保留原始文件。

当前明确限制：
- 非等比例缩放时，含图片、复杂/无法安全处理的 Form XObject、Pattern、Shading 或 inline image 的页面默认拒绝处理；简单且无嵌套资源的 Form XObject，仅在调用 CTM 为轴对齐或 90° 旋转时进行补偿。只有用户明确允许未补偿对象被拉伸时，才允许不支持的对象继续处理。
- 页面旋转、非默认 UserUnit、注释页面不支持。
- 嵌套 cm 下的文字和圆形、剪切路径、非轴向描边、空心圆描边厚度不做自动修复。
- 柱厚分类仍是几何启发式，可能误扩展非柱形背景条带；必须检查误判、重叠和图例间距。
- 尚未实现 Tf/TJ 操作数重写、内部坐标轴/基线自动识别与匹配、语义级图例方块识别、任意 ContentStream 文字/箭头/图标增删及语义级图标复用。小型近似正方形路径已有几何启发式补偿，但可能作用于非图例方形标记。多源 PDF/SVG/PNG/表格拼图、毫米网格面板外框对齐、10 pt 粗体面板编号和 160 mm × ≤247 mm 尺寸约束已有 CLI MVP。
- 每次运行都必须人工检查最终预览；软件 QC 不能代替视觉审查。

#### 6.6 矢量 PDF 精细编辑（Surgical Vector Editing）

运行 `paperpipe figure edit --project ./my_project --input source.pdf --edits edits.json --dpi 300`。清单通过原始页面 `ContentStream.operations` 的零基索引定位直线矢量路径，填写路径局部 PDF 坐标（单位 pt，应用 CTM 前）的原始与目标顶点。箭杆和箭头若分别绘制，应逐条指定路径并对齐尖端坐标。曲线路径与嵌套 Form 内容流需另行处理。质检清单记录实际修改坐标。

```json
{
  "edit_line_paths": [
    {
      "operation_index": 3,
      "expected_vertices_pt": [[20, 100], [100, 100]],
      "vertices_pt": [[20, 100], [120, 100]]
    }
  ]
}
```

对既有 PDF 进行精细修改时，优先使用 PDF 内容流（ContentStream）级别的矢量编辑，不将整页栅格化。所有修改在副本上执行，保留原始 PDF、原始 SHA-256 和每一步编辑记录。

- **可编辑对象：** 在能够可靠识别对象边界和资源引用时，直接增删标题/文字、修改箭头与标签；可通过裁切框、剪切路径和对象变换复用原 PDF 中的矢量图标，不应先转成 PNG。
- **资源安全：** 插入文字时正确处理字体资源、编码、字重和嵌入字体；修改箭头/路径时保留线宽、端点、连接关系和图层顺序。不得误删与目标对象共享的 Form XObject 或资源。
- **文字 1:1 补偿：** 对页面非等比例缩放，基于实际变换矩阵补偿水平文字和 90° 旋转文字的 Tm 线性分量，使字形宽高比例保持 1:1；平移分量仍按页面布局变换。不得只按页面宽高比缩放文字后宣称完成补偿。
- **图形补偿：** 圆形标记保持圆形；图例方块保持正方形；横向柱形最终厚度不得低于 2.20 mm。补偿时尽量保持中心、长度和数据比例不变。语义不明确的矩形不得自动认定为柱形。
- **编辑范围：** 只改用户指定的标题、文字、箭头、标签或图标；其他路径、数据点、图例和文字不得发生意外变化。复杂剪切路径、嵌套 CTM、Form XObject 或资源映射不明确时，跳过并报告，不得静默破坏。
- **输出：** 保存可编辑矢量 PDF，并在源对象和字体资源允许时同步导出可编辑 SVG；SVG 不支持完整保留时，明确说明并以 PDF 为主交付。

### 7. 强制视觉检查循环

每次合并或压缩后，必须将最终 PDF 渲染为 300 DPI PNG 预览，并逐项检查；不得只凭 PDF 元数据或代码执行成功就交付。

检查项目：
1. 页面总宽度精确为 160.0 mm，高度不超过 247.0 mm；没有异常空白或裁切。
2. 四条主垂直边界轴对齐，误差不超过 0.1 mm。
3. 面板字母、坐标轴、图例和刻度列对齐。
4. 所有圆形和气泡在压缩后仍为真实圆形；没有被拉伸。
5. 子图编号为大写 Arial Bold 10 pt；其余横排和旋转文字为 Arial 7 pt Regular，比例正常、字距自然。
6. 每个 x 轴刻度标签中心位于对应刻度线上。
7. 条形厚度不低于 2.20 mm，数字完整可读，且文字为纯黑。
8. Panel C 图例的符号中心、数字左边界和标题中心分别对齐。
9. 面板边框、分隔线、箭头为黑色；数据点、色带和模块按参考图合理使用彩色。
10. PDF 中文字可选择，矢量对象没有整体栅格化；SVG 与 PDF 视觉一致。
11. 检查图例、标签、显著性标记、比例尺和图注是否被遮挡或裁切。
12. 保存最终渲染预览和质检记录。

### 8. 交付物与文件组织

建议输出：
- final/figure_composite_160mm.pdf：最终矢量 PDF。
- final/figure_composite_160mm.svg：可编辑 SVG（若源对象支持）。
- source/plot_composite.py 或相应 R 脚本。
- source/verified_data.json、TSV 或 CSV。
- source/pdf_geometry.tsv：原图对象和面板几何测量记录。
- intermediate/：拆分、压缩和合并的中间 PDF。
- qc/figure_preview_300dpi.png：最终预览图。
- qc/figure_qc_report.md：尺寸、字体、边界、圆形、刻度和图例检查记录。
- checksums.tsv：输入和最终输出的 SHA-256。

不得删除原始数据、原始 PDF 或关键中间结果。文件命名应包含版本或日期，避免覆盖。

### 9. 常见错误与规避

- **TJ 字距误补偿：** 不要对 −150 至 −350 em-units 的普通 kerning 或单词空格应用标签间距补偿；Arial 普通空格约为 −278 em-units。
- **UMAP 随机种子不一致：** R 和 Python 的 UMAP 实现、预处理和随机种子可能产生不同坐标；有原始 SVG 时优先提取原坐标。
- **柱形过薄：** 低于 2.1 mm 容易让 7 pt 数字拥挤或裁切；本 Skill 统一要求最终厚度至少 2.20 mm。
- **非等比例缩放：** 不得直接把压缩后的椭圆、变形文字当作最终结果；必须进行几何补偿和视觉检查。
- **图例遮挡：** 不得为了缩短图高而让图例覆盖数据、置信椭圆、刻度或通路标签。
- **颜色与文字混淆：** 彩色数据图形允许；所有文字始终纯黑。
- **错误地“无损”描述：** PDF 内容流变换可能改变对象坐标和矩阵，不应声称字节级无损。应描述为保留矢量对象、文字和数据内容的矢量级编辑，并保留原件。

### 植物文献综述与主图

1. 从 Nature Portfolio 官方文章页检索以执行日为终点的滚动近三年内首次在线发表的植物科学综述。若用户点名只限 *Nature* 主刊，按该刊范围筛选。以 Nature Communications 为最低选刊基准，优先从 Nature、Nature Plants 和相关 Nature Reviews 期刊筛选。其他 Nature Portfolio 期刊须有可核验的同等或更高层级依据，并记录判定依据。根据共同主题选定 10 篇，核对文章类型、首次在线发表日期、DOI 和官方链接。逐篇阅读可访问正文及图注，记录主要观点及参考图号。仅能访问摘要时，标注访问范围并优先换用可读全文的综述。若合格文献不足，明确实际数量与缺口，不用研究论文、超期文献或低于选刊门槛的文献凑数。
2. 按主题、机制、证据与研究缺口撰写综合综述。明确区分文献结论与综合推断，正文和图注标注对应来源。设计并原创重绘 5 张内容互补的主图，保留科学关系、方向和化学结构，每张图注明参考来源。定量图采用可核验数据。沿用本技能的图内标注、图注、字体和版式规范。
3. 对最终尺寸的 PDF 和 SVG 逐张检查，另渲染 300 DPI 预览并局部放大。核对横排及旋转文字的字形比例和可读性、圆形及方形的宽高比、苯环六边形及芳香键、取代基连接位置、箭头、线宽、重叠和裁切。文字和标记仅作等比缩放或在最终尺寸重排。苯环按正确结构重绘或等比放置，核查环的边长、键角及芳香键一致性。发现异常时修正源图或补偿矢量变换，重新导出并复查。
4. 交付综述正文、10 篇文献的阅读与引用清单、5 张主图的可编辑 PDF/SVG 及图注。最终文件使用干净版，清除内部审核标签、临时批注、修订痕迹、工具自动添加的 AI 宣传标记及草稿或审核水印。保留引用、真实署名、来源凭证和必要披露。

### 10. 触发示例

“用 omics-composite-figure 技能把多份 PDF、SVG、PNG 和 Excel 原始数据按毫米网格拼成一张 160 × ≤247 mm 的图；子图编号大写 10 pt 加粗，其他文字 7 pt，并对原 PDF 做矢量级精细修改。”

---

## English Version

### 1. Purpose and Activation

Use this skill to redraw, restyle, align, vertically compress, and compose publication-ready multi-panel omics figures from real analysis outputs, R objects, TSV/CSV files, SVGs, and existing vector PDFs. Typical panels include UMAP/PCA, DEG/DEP/DAP count bars, KEGG/GO enrichment bubbles, and panels merged with an existing manuscript PDF.

Activate it when the user asks to:
- Redraw omics figures from RDA/RDS, TSV, CSV, SVG, or archives.
- Match new panels to an existing manuscript figure and merge them above or below existing panels.
- Enforce exact 160 mm width, 7 pt typography, aligned borders, legends, and ticks.
- Compress the vertical height of a vector PDF while compensating for fonts, circles, tick spacing, and bar thickness.
- Deliver editable vector PDF/SVG together with plotting scripts, source data, and QC records.

This skill does not replace statistical analysis. Counts, P values, enrichment results, UMAP coordinates, and group labels must come from actual input data or verifiable source vectors. Never alter scientific values for visual convenience.

### 2. Mandatory Global Standards

Apply this skill together with the repository Scientific Figure Standards. When rules conflict, the user's latest explicit instruction and the global figure standard take precedence.

- **Final canvas:** exactly 160.0 mm wide and no more than 247.0 mm high unless a different journal-specific size is explicitly confirmed by the user.
- **Font:** Arial.
- **Default text:** Arial, 7.0 pt, Regular / normal / 400.
- **Panel-label exception:** panel identifiers must be uppercase (A, B, C, …), Arial Bold, 10 pt.
- **Text scope:** all non-panel text—including titles, axes, ticks, legends, pathway names, data labels, and annotations—remains Arial 7.0 pt Regular.
- **Subtitles and figure legends:** Omit in-panel subtitles and facet headings that can be explained in the figure legend by default in statistical, results, and composite figures. Retain uppercase panel letters (A, B, C, …), essential axis labels, units, ticks, keys, and group labels. Schematics and mechanistic diagrams may use short headings that clarify structure or process. Keep their node, step, and arrow labels concise. Describe each panel in the figure legend in panel-letter order and define the samples or treatments, comparison direction, symbols and colors, sample size, and statistical details as applicable so the figure can be interpreted independently.
- **Table style:** Use three horizontal rules only: the top rule, the rule below the header, and the bottom rule. Omit vertical rules and other gridlines. Leave all cells unshaded. Set the first-row header in bold black sans-serif type (Heiti for Chinese text).
- **Weight:** all non-panel text is Regular / normal / 400. Panel identifiers are the sole default exception and use Arial Bold 10 pt.
- **Text color:** pure black #000000 (RGB 0, 0, 0). Never use dark gray, light gray, white, or colored text. Count labels inside bars must also be black.
- **Graphical colors:** use color for data points, group markers, bars, heatmaps, bubbles, tracks, and module fills when it carries information. Select colors from the closest repository example figures and sample actual HEX values. Do not convert an informative figure to monochrome or grayscale merely because text must be black.
- **Structural lines:** axes, panel borders, dividers, and connectors are pure black #000000, normally 0.5 pt.
- **Background:** white by default; avoid unnecessary dark backgrounds, shadows, and gradients.
- **Vector output:** preserve vector paths and editable text in PDF/SVG. Never rasterize the whole figure and present it as vector output.
- **Geometry:** vertical compression must not unintentionally distort fonts, circles, markers, or other geometric objects. Conventional Cartesian plotting panels follow the square-panel rule; UMAP and spatial embeddings preserve data geometry.

### 3. Input Validation and Provenance

Inspect all inputs before plotting. Identify formats, encodings, sample groups, contrasts, and figure origins.

1. Extract archives into a separate working directory, handling UTF-8/GBK filenames without modifying the original archive.
2. Prefer native R readers for RDA/RDS. Python may use compatible readers such as rdata. Record object names, dimensions, columns, row names, and data types.
3. Validate TSV/CSV delimiters, encoding, missing values, duplicate rows, sample IDs, and numeric columns.
4. For enrichment, recompute the hypergeometric test and Benjamini–Hochberg adjusted P values from the actual TERM2GENE, TERM2NAME, background set, and input gene set. Verify hit counts, GeneRatio, background size, P values, and p.adjust. Do not infer values from bubble size or color.
5. When an original R SVG is available for UMAP/t-SNE, extract its point coordinates, layers, colors, and labels. Fit coordinate-to-page mappings from axis ticks if necessary. Do not rerun UMAP in Python without a scientific reason.
6. Save verified data and coordinates to intermediate JSON/TSV and retain source files, checksums, conversion scripts, and parameters.
7. Explicitly flag any value that cannot be verified. Never invent coordinates or statistics.

### 4. Canvas, Typography, and Palette

- Set the final figure width to exactly 160.0 mm and keep height at or below 247.0 mm. If the height exceeds the limit, revise the panel grid rather than stretching panels or shrinking 7 pt body text.
- Use a white background and balanced outer margins.
- For Matplotlib/PDF, prefer embedded TrueType fonts (pdf.fonttype = 42; ps.fonttype = 42). For SVG, preserve text objects (svg.fonttype = none).
- Check PDF dimensions, font embedding/substitution, vector objects, and text selectability before delivery.
- Preserve the original PDF, pre-compression PDF, intermediate PDFs, and final PDF. Never overwrite the only original.

Reference palette starting points:
- UMAP stage colors: coral terracotta #D6604D with pale coral fill #F5D4CE; sage teal #4B9A7C with pale green fill #CEE8DD; steel blue #4E80B4 with pale blue fill #D2E2F2.
- UMAP marker colors may use #C94E3A, #3A8266, and #3B6D9E. Encode genotypes with different marker shapes (e.g. circles and triangles); use thin white marker edges (about 0.45 pt) only when needed to separate overlaps.
- Up/down count bars: steel blue #7B9EC7 and sage green #A9CCB8. Count labels remain black, 7 pt; choose fills light enough for readable black text.
- Enrichment p.adjust ramp: light sky blue #CFE3F7 to deep blue #19579C, with a clear continuous legend.
- Structural borders, dividers, and arrows remain black.
- Keep each treatment, genotype, tissue, or direction mapped to the same color across related panels.

### 5. Multi-panel Layout on a Millimeter Grid

Define panel positions, widths, heights, and gaps explicitly in millimeters using add_mm_axes or an equivalent helper.

#### 5.1 Multi-Figure Assembly

Support a single publication-ready composite assembled from multiple PDFs, SVGs, high-resolution PNGs, Excel/XLSX and CSV/TSV source tables, and user-supplied custom schematics. Follow the supplied input manifest and user-defined order. For multi-page PDFs, require an explicit page selection rather than guessing.

- **Millimeter grid:** define each panel's x/y position, width, height, crop box, scale, and gap in millimeters. The final canvas must be exactly 160.0 mm wide and no more than 247.0 mm high.
- **Automatic alignment:** detect and align cross-row/column panel frames, axes boundaries, horizontal baselines, and corresponding column edges. Target alignment error for primary borders and anchor axes is no greater than 0.1 mm. Record each panel's anchors and transformation matrix.
- **Panel labels:** assign sequential uppercase A, B, C, … in final reading order, using Arial Bold 10 pt, pure black #000000, with consistent position and baseline. Keep 10 pt panel labels separate from the 7 pt body-text style.
- **Unified visual weight:** use a consistent low-saturation palette, border width, marker size, whitespace, legend density, and visual weight for panels from the same source figure. Preserve stable category-to-color mappings. Do not change the statistical meaning of distinct continuous scales merely to force palette uniformity.
- **Tabular inputs:** render Excel/CSV/TSV from actual source values as editable vector plots or tables after identifying column semantics. If the schema is ambiguous, flag it for confirmation rather than guessing the plot type or statistic.
- **Source fidelity:** preserve vector paths and text from PDF/SVG through vector-preserving crop, placement, and transforms. Embed high-resolution PNGs as raster objects; do not claim they have been vectorized. Prefer PDF/SVG for custom schematics.
- **Meaning of “lossless”:** for vector sources, retain vector objects through crop, translation, and proportional transforms; do not promise byte-for-byte identity. For PNG, preserve original pixel data and effective resolution without resampling it into a false vector representation.
- **Height overflow:** if content cannot fit within 247.0 mm, revise the grid and panel allocation. If fitting would force text below 7 pt, distort data geometry, or remove information, stop and report the conflict rather than compressing or cropping blindly.

**Panel A — UMAP/PCA**
- Align left and right borders exactly with Panel B and corresponding lower panels.
- Preserve x/y data geometry for original UMAP coordinates. Do not stretch coordinates independently to fill the panel.
- If the raw x/y spans differ by more than 3-fold, flag the panel for review and verify the original coordinates and SVG tick mapping. Do not independently rescale the axes by default; first adjust panel whitespace, panel dimensions, or displayed limits. Reproduce independent axis scaling only when it is present in the source figure and scientifically justified, and document the exception.
- Use filled marker shapes for genotype (e.g. circles and triangles). Thin white marker edges (about 0.45 pt) may help separate overlapping points.
- Place Genotype and Stage legends in unused whitespace without covering points, confidence ellipses, or key labels.
- All legend text remains Arial 7 pt, black, and non-bold.

**Panel B — Grouped Horizontal Count Bars**
- Align its left and right borders exactly with Panel A.
- Final bar thickness must be at least 2.20 mm to accommodate 7 pt labels with visible padding.
- Use distinct pale fills for Up/Down. Count labels inside bars are black 7 pt, never white.
- Keep clear gaps between bars; avoid shadows and gradients.
- Place a compact legend in unused whitespace inside the right side of the panel. Reserve enough x-range so it does not overlap the longest bar.
- Bar lengths and labels must reflect actual counts.

**Panel C — Unified Dual-Half Enrichment Bubble Plot**
- Combine Up-enriched and Down-enriched sets in one bordered box, preserving the source figure's intended organization. Align its total frame height exactly with the combined height of Panels A and B.
- Use a black dashed divider at the center.
- Center pathway names below each bubble row within their own region. Wrap long names onto two lines without touching borders or the divider.
- Place the legend in a dedicated left strip, separated from the plotting area by a thin black line.
- Align the centers of hollow Count circles and the p.adjust colorbar on the same horizontal axis.
- Align Count integers and p.adjust tick labels to the same left x-coordinate.
- Center the Count and p.adjust headings on the same horizontal axis.
- Map bubble size to actual Count or another declared statistic and color to actual p.adjust. Label every mapping clearly.
- All pathway names, numbers, and legend headings are black 7 pt.

### 6. Measuring, Merging, and Vertically Compressing Existing Vector PDFs

Use this section only when an existing PDF must be compressed or combined. Preserve an untouched original and all intermediate files. Prefer cropping and proportional layout without modifying content streams. Apply content-stream compensation only when non-uniform compression is unavoidable.

#### 6.1 Measure Source Geometry

- Use pdfplumber or an equivalent tool to inspect page dimensions and object bounding boxes.
- Extract x0, x1, top, and bottom for plot frames, rectangle paths, panel letters, tick labels, and legends.
- Convert PDF coordinates to millimeters and account for page rotation and coordinate-origin direction.
- Measure the four main vertical border axes: left/right borders of both columns. Target alignment error is no greater than 0.1 mm.
- Record panel-letter columns, tick columns, legend symbols, and number alignment axes.
- Identify whitespace between panel bands and crop only where no text, ticks, error bars, or data objects are cut.

#### 6.2 Merge PDF Panels

- Use pypdf or an equivalent vector-PDF library to split, crop, and merge pages.
- Apply Transformation scale and translate operations to place panels. Record each panel's original size, scale factors, and translation.
- Check MediaBox/CropBox, page rotation, clipping paths, and out-of-page objects after merging.
- Do not rasterize pages to PNG before embedding them. Preserve vector objects.

#### 6.3 Compensate for Non-uniform Compression

When vertical scale sy is smaller than horizontal scale sx, direct compression can turn circles into ellipses, distort text, and shift tick-label spacing. Apply targeted compensation in the PDF content stream and verify it visually.

**Vector circles**
- Detect candidate circle paths made of one m operation followed by four c Bezier segments.
- Treat a path as a circle candidate only if |w − h| / max(w, h) < 0.05; exclude rounded rectangles and unrelated closed curves.
- The implemented engine uses the horizontal scale sx as the target circle size: around the circle center, pre-scale y coordinates by sx/sy before the page scale so the final horizontal and vertical radii match.
- Compensate only confirmed circular markers and legend circles. Do not alter relative bubble sizes that encode statistics.

**Text matrices**
- The current engine parses BT/ET and Tm, including text objects without an explicit Tm. It applies a general 2D text-matrix correction, which preserves horizontal and 90-degree rotated glyph proportions when the text object is not inside a nested cm transformation.
- With horizontal scale as the target, the text-matrix linear components are inversely compensated against sx and sy; keep-size mode uses a target glyph scale of 1.0. Text origins continue to follow the page transform.
- The current implementation does not modify Tf and does not outline or rasterize text. TJ displacements are therefore carried through the compensated text matrix; do not apply a second TJ correction. If Tf is changed in a future implementation, TJ spacing must be re-derived and regression-tested.
- Text objects under nested cm transformations are skipped and reported. Do not claim they have been compensated.
- Inspect colored-box annotations, subscripts/superscripts, and compact legend ticks in the final preview; preserve character encoding, font resources, and selectable text.

**TJ spacing for multiple tick labels**
- The current engine does not rewrite Tf or TJ operands; the compensated text matrix also transforms text advances and TJ displacements.
- If a future implementation changes Tf, only consider large negative label-separation jumps below −450 em-units for TJ compensation.
- Never compensate normal word spaces (about −278 em-units), small kerning values, or rotated text.
- After any spacing adjustment, verify every tick-label center against its tick mark, not only the first and last labels.

**Bar thickness**
- The engine applies a conservative geometric heuristic to a single filled long rectangle (re or four-corner m/l path): aspect ratio at least 4, final width at least 4 mm, and final thickness below 2.20 mm. Such a rectangle is expanded around its vertical centre to at least 2.20 mm final thickness.
- Bar length, data proportions, count values, and centre position are retained. If the rectangle is also stroked, stroke thickness may still change and is reported in QC.
- This heuristic cannot infer the biological meaning of every rectangle; a thin background band or color strip may also qualify. Inspect the preview for collisions, gaps, and legend interference.

**Rotated-axis label baselines**
- Measure actual text bounds before adjusting stacked rotated y-axis labels.
- If the layout matches the source arrangement, approximately +5 pt for the upper label and −8 pt for the lower label may be used as initial offsets. Treat these as starting values only; verify the rendered result.

#### 6.5 Implemented Engine Scope

Run:

~~~bash
paperpipe figure compensate --project ./my_project --input ./source.pdf --target-width-mm 160 --target-height-mm 85 --text-mode keep-size
~~~

Implemented and regression-tested:
- Retains PDF vector content; the page is not rasterized.
- Compensates text matrices outside nested cm transformations, including horizontal text, 90-degree rotated labels, and text objects without an explicit Tm.
- Detects closed four-cubic Bézier circles under an identity CTM and compensates them using the horizontal scale sx as the target size.
- Adjusts stroke width for simple collinear m/l paths, including diagonal straight segments, using the transformed path-normal scale.
- Applies a conservative bar-thickness heuristic to qualifying long filled rectangles, targeting at least 2.20 mm final thickness; false positives must be checked manually.
- Writes a new PDF, 300 DPI preview, QC report, JSON manifest, and SHA-256 checksums while preserving the source file.

Explicit limitations:
- During non-uniform scaling, pages containing images, complex/unsupported Form XObjects, patterns, shadings, or inline images are rejected by default. Simple self-contained Form XObjects are compensated only when their invocation CTMs are axis-aligned or 90-degree rotations. Unsupported resources can proceed only when the user explicitly permits them to remain uncompensated.
- Rotated pages, non-default UserUnit, and pages with annotations are unsupported.
- Text/circles under unsupported nested cm transformations, clipping paths, curved or non-collinear strokes, and the stroke thickness of outlined circles are not automatically repaired.
- Bar-thickness classification remains heuristic and may expand non-bar rectangles; inspect false positives, overlap, and legend spacing. The CLI now supports mixed PDF/SVG/raster/table assembly on an explicit millimeter grid, row/column panel-frame alignment, uppercase 10 pt bold panel labels, and the 160 mm × ≤247 mm page constraint. It does not yet detect internal plot axes/baselines, recolor imported source artwork, rewrite Tf/TJ operands, semantically identify legend squares (a conservative small-square marker geometry heuristic is available), or perform arbitrary ContentStream text/arrow/icon editing.
- Inspect every final preview manually; software QC does not replace visual review.

#### 6.4 Re-letter Panels

- When panel letters must be renumbered, cover the old letter with an opaque white mask, then draw the new letter.
- New panel identifiers must be uppercase Arial Bold 10 pt, pure black #000000; never use 7 pt or 9.5 pt.
- Align all new letters to the same panel-letter column. Do not cover borders, data, or other annotations.

#### 6.6 Surgical Vector Editing

Run `paperpipe figure edit --project ./my_project --input source.pdf --edits edits.json --dpi 300`. The manifest can target a painted straight path by its zero-based index in the original page's pypdf `ContentStream.operations`. Provide the original and new vertices in the path's local PDF coordinates (points, before the active CTM). Target contiguous `m/l` operators with optional `h` and a direct paint operator. For an arrow with a separately painted head, include an edit for each path and keep the tip coordinates consistent. Curve operators and nested Form streams require separate handling. The QC manifest records each applied edit.

```json
{
  "edit_line_paths": [
    {
      "operation_index": 3,
      "expected_vertices_pt": [[20, 100], [100, 100]],
      "vertices_pt": [[20, 100], [120, 100]]
    }
  ]
}
```

For surgical edits to an existing PDF, prefer vector editing at the PDF content-stream (ContentStream) level; never rasterize the entire page. Work on a copy and retain the untouched source PDF, its SHA-256 checksum, and a record of each edit operation.

- **Editable objects:** when object bounds and resource references can be identified reliably, add/remove titles and text and modify arrows and labels directly. Reuse existing vector icons by clipping, crop boxes, and object transforms rather than converting them to PNG.
- **Resource safety:** when inserting text, manage font resources, encoding, weight, and embedded fonts correctly. When editing arrows or paths, preserve stroke width, endpoints, connectivity, and z-order. Do not accidentally remove a shared Form XObject or resource.
- **1:1 text compensation:** under non-uniform page scaling, compensate the linear components of Tm for both horizontal and 90-degree-rotated text so glyph width-to-height proportions remain 1:1; transform translation components with the page layout. Do not scale glyphs by the page width/height ratio and call it compensated.
- **Shape compensation:** keep circles circular and legend squares square; final horizontal-bar thickness must be at least 2.20 mm. Preserve centers, bar lengths, and data proportions where possible. Do not classify an ambiguous rectangle as a bar automatically.
- **Edit scope:** modify only user-specified titles, text, arrows, labels, or icons. Unrequested paths, data marks, legends, and text must remain unchanged. Skip and report complex clipping paths, nested CTMs, Form XObjects, or unclear resource mappings rather than silently damaging them.
- **Output:** save an editable vector PDF and, when source objects and font resources permit, an editable SVG. If SVG cannot preserve the complete structure, state the limitation and use PDF as the primary deliverable.

### 7. Mandatory Visual QC Loop

Render every merged or compressed final PDF to a 300 DPI PNG preview and inspect it. Do not deliver based only on successful code execution or PDF metadata.

Verify:
1. Final page width is exactly 160.0 mm and height is no greater than 247.0 mm, without excessive whitespace or clipping.
2. Four main vertical border axes align within 0.1 mm.
3. Panel letters, axes, legends, and tick columns align.
4. Circles and bubbles remain circular after compression.
5. Panel labels are uppercase Arial Bold 10 pt; all other horizontal and rotated text remains Arial 7 pt Regular, with natural proportions and spacing.
6. Every x-axis tick label is centered beneath its tick.
7. Bars are at least 2.20 mm thick; count labels are complete, legible, and pure black.
8. Panel C legend symbol centers, number left edges, and title centers align.
9. Structural borders/dividers/arrows are black; data marks and fills use appropriate reference-based colors.
10. PDF text remains selectable and vector objects are not rasterized; SVG and PDF look consistent.
11. No legend, label, significance mark, scale bar, or annotation is obscured or clipped.
12. Save the final preview and a written QC report.

### 8. Deliverables and File Organization

Recommended outputs:
- final/figure_composite_160mm.pdf — final vector PDF.
- final/figure_composite_160mm.svg — editable SVG when supported by the source objects.
- source/plot_composite.py or the corresponding R script.
- source/verified_data.json, TSV, or CSV.
- source/pdf_geometry.tsv — measured source-object and panel geometry.
- intermediate/ — split, compressed, and merged PDFs.
- qc/figure_preview_300dpi.png — final visual preview.
- qc/figure_qc_report.md — dimensions, fonts, borders, circles, ticks, and legend checks.
- checksums.tsv — SHA-256 for inputs and final outputs.

Never delete raw data, original PDFs, or key intermediate files. Use versioned or dated filenames instead of overwriting.

### 9. Common Failure Modes

- **Incorrect TJ compensation:** Never apply label-spacing compensation to ordinary kerning or spaces around −150 to −350 em-units; a normal Arial space is about −278 em-units.
- **UMAP seed mismatch:** R and Python implementations, preprocessing, and random seeds may yield different coordinates. Prefer extracting coordinates from the original SVG.
- **Bars too thin:** Bars below 2.1 mm may crowd or clip 7 pt labels; this skill requires at least 2.20 mm final thickness.
- **Non-uniform scaling:** Never accept visibly elliptical circles or distorted text after compression. Apply geometry compensation and inspect the output.
- **Legend overlap:** Do not shorten figure height by allowing legends to cover data, confidence ellipses, ticks, or pathway labels.
- **Color/text confusion:** Colored graphical elements are allowed; all text remains pure black.
- **Overclaiming losslessness:** PDF content-stream transformations may change object coordinates and matrices. Do not claim byte-for-byte losslessness. Describe the operation as vector-preserving editing and retain the original.

### Plant literature reviews and main figures

1. Search official Nature Portfolio article pages for plant-science reviews first published online in the rolling three-year window ending on the task date. Limit the search to flagship *Nature* when explicitly requested. Use Nature Communications as the minimum journal benchmark and prioritize Nature, Nature Plants, and relevant Nature Reviews journals. Include other Nature Portfolio journals only where comparable or higher standing can be substantiated, and record the basis. Select 10 thematically related reviews and verify article type, first online publication date, DOI, and publisher URL. Read accessible full text and figure legends and record key findings and relevant figure numbers. Flag abstract-only access and prefer full-text alternatives. Report any shortfall in eligible reviews and keep the journal, article-type, and date criteria.
2. Synthesize mechanisms, evidence, and research gaps by theme. Cite sources in the manuscript and figure legends and distinguish reported conclusions from synthesis. Design and redraw five complementary main figures using original layouts. Preserve scientific relationships, directionality, and chemical structures. Cite figure sources and use verifiable values in quantitative plots. Apply the existing typography, label, legend, and layout standards.
3. Inspect each exported PDF and SVG at final size and use a 300 DPI preview for magnified checks. Check horizontal and rotated glyph proportions, circles and squares, benzene hexagons, aromatic bonds, substituent attachments, arrow endpoints, stroke widths, overlap, and clipping. Scale text and marks uniformly or lay them out again at final size. Redraw benzene rings from the correct chemical structure or place them with uniform scaling, then inspect edge lengths, bond angles, and aromatic-bond consistency. Correct defects in the source or compensate the vector transform, export again, and recheck.
4. Deliver the review, a reading and citation list for the 10 reviews, five editable PDF/SVG main figures, and figure legends. Deliver clean files free of internal review labels, temporary comments, visible revision markup, auto-inserted promotional AI/tool badges, and draft/review watermarks. Retain citations, genuine attribution, provenance credentials, and required disclosures.

### 10. Example Trigger

“Use the omics-composite-figure skill to assemble multiple PDFs, SVGs, high-resolution PNGs, and Excel source tables on a millimeter grid into a 160 × ≤247 mm figure, with uppercase 10 pt bold panel labels and 7 pt regular body text, then surgically edit the source PDF vectors.”


## Executable implementation / 可执行实现状态

### Current CLI entry point

When the Paper Pipeline engine is installed with the figure extra, run:

~~~bash
pip install -e "./engine[figures]"
paperpipe figure run --project ./my_project --input ./results.zip
paperpipe figure run --project ./my_project --input ./results.zip --reference-pdf ./original_figure.pdf --position above
paperpipe figure run --project ./my_project --input ./differential_results.tsv
paperpipe figure run --project ./my_project --input ./original_figure.pdf
~~~

The command creates a timestamped output directory under project/figures/omics-composite-figure/ unless a managed output directory is specified. It produces individual panel PDF/SVG files, a composed 160 mm PDF, a 300 DPI preview, a QC report, a JSON manifest, checksums, and a delivery ZIP.

### Currently supported automatic input handling

- ZIP and TAR/TAR.GZ/TGZ extraction with path-traversal, link/symlink, file-count, expanded-size, and ZIP compression-ratio checks.
- RAR/7Z extraction through a locally installed 7z/7zz executable.
- CSV, TSV, TXT, XLSX, and XLS tables.
- Tabular RDA/RDS export through a local Rscript installation.
- Single-page vector PDF inspection and proportional vector composition.
- Column-name-based classification for volcano, enrichment bubble, UMAP/PCA scatter, heatmap, and count-bar panels.
- Unknown or ambiguous tables are inventoried but are not plotted by guessing.
- If multiple PDFs are present, specify --reference-pdf. Multi-page reference PDFs must be split and the intended figure page selected before composition.

### Current implementation boundaries

The current engine redraws recognized source tables, exports editable per-panel PDF/SVG, stacks panels, safely trims detected outer whitespace from a single-page source PDF, proportionally scales it to the requested width, and renders a preview, and reports detected font, size, text-color, page-width, and vector-drawing properties.

It can trim outer whitespace when a reliable content bounding box is detected, but it does **not yet** perform arbitrary PDF content-stream surgery to non-uniformly compress existing figures, automatically rewrite fonts/colors inside a source PDF, infer raw numeric data from PDF appearance, semantically match arbitrary panel borders, or use visual AI to repair overlaps. The geometry-compensation formulas in this specification remain a controlled specialist procedure until they have dedicated regression fixtures and validated implementations. The engine reports these issues rather than silently claiming they were fixed.

A requested Arial font is not assumed to be installed. Supply --font-file with an Arial TTF/OTF file when needed. The QC report checks actual font names and warns when Matplotlib or the source PDF substituted another family. Do not describe a substituted font as Arial.

