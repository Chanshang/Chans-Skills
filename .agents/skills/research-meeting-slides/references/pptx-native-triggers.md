# PowerPoint 原生动画触发器

需要在故事帧上点击显示短句、再次点击收起时，每帧可以用独立的动画序列。该做法用普通 PPTX 对象和动画，支持同时展开多帧。需要“点 B 时自动收起 A”时，用经目标播放器验证的互斥方案，例如[隐藏说明页和页内跳转](interactive-storyboards.md)。

## 每帧四层，从下到上

| 对象 | 设置 |
| --- | --- |
| 原图 | 始终可见。 |
| 字幕 | 局部底色和可编辑文字，放在该帧底部。 |
| Cover | 完整覆盖字幕的原图副本。复用图片媒体引用，保持裁切、比例和位置。 |
| Hit | 覆盖整帧的近透明实心矩形，去掉轮廓，置于顶层。 |

初始时 Cover 可见。单击 Hit 使 Cover 消失，露出字幕。再次单击同一个 Hit 使 Cover 出现，恢复完整图像。编辑字幕时可用选择窗格临时隐藏 Hit 和 Cover，保存前恢复。透明图或超出图框的字幕需要覆盖相应区域和底色，先检查静态展示。

## 手工试做与离线批量写入

- 在 PowerPoint 选择 Cover，用“添加动画”先添加“消失”再添加“出现”。在动画窗格中将两项放入同一个“单击 Hit 时”触发组，依次单击触发，第二项保持手动。用一次展开、收起、重开验证播放器行为。
- 批量处理用 [pptx-native-triggers.py](pptx-native-triggers.py) 中的 `add_frame_toggles(slide_xml, pairs)`。环境需要已有的 Python 和 lxml，或自带 lxml 的 python-pptx。传入已准备四层且无动画的 `p:sld` XML 元素，以及每帧的 `(Hit ID, Cover ID)`。ID 从本页 `p:cNvPr/@id` 取，和 `rId` 分属不同的标识。
- 用 python-pptx 时可传 `slide._element`，ID 取 `hit.shape_id` 和 `cover.shape_id`。保存到独立输出文件。直接改包时，将更新后的 `p:sld` 序列化并替换对应的 `ppt/slides/slide*.xml`。示例只生成时序，图层由调用者预先创建。
- 同页复用图片时让 Cover 的 `a:blip/@r:embed` 指向原来的图片关系。若原图在缩放过的组合里，放到顶层前将位置、尺寸换算为页面坐标，并复核裁切和方向。替换原图时同步替换 Cover。
- 已有动画的页面要合并时序并续编时间节点 ID。示例检测到 `p:timing` 会主动报错，便于先保全原有动画。

在创建四层对象的脚本中，可以直接载入辅助函数。以下 `ref_dir` 指本参考文档所在目录，`frame_pairs` 是同页已排好的 `(hit, cover)` 对象。

```python
from runpy import run_path

add_frame_toggles = run_path(str(ref_dir / "pptx-native-triggers.py"))["add_frame_toggles"]
add_frame_toggles(slide._element, [
    (hit.shape_id, cover.shape_id) for hit, cover in frame_pairs
])
```

## 从隐藏说明页迁移

1. 由原点击链接追查短句，按样本、方法、帧号复制回正文并核对对应关系。保留 Hit，移除它的跳页动作 `a:hlinkClick`，加入 Cover 与页内时序。
2. 先验证一页，再迁移剩余页面。只清理已经迁移的辅助页，按 `ppt/presentation.xml` 的页列表与关系定位。检查自定义放映、分节、备注及其他页内链接，更新内容类型并保留仍被引用的媒体。
3. 精简页数后单独测文件大小。媒体已复用时，移除辅助页主要改善编辑和导航。需要减小分发体积时按[图片压缩](pptx-image-compression.md)处理。

## 放映验收

- 静态页面和 PDF 默认显示原图。检查图层、点击区边界，以及触发器与图文逐帧对应。每帧应有一个 `interactiveSeq`，两次动作指向同一 Cover，依次设置 `style.visibility` 为 `hidden`、`visible`。
- 在实际放映模式下依次单击 A → A → A → B，核对展开、收起、重开和独立保留，再核对翻页。分两次单击，等待画面稳定。LibreOffice 7.3.7.2 曾在快速双击时直接翻页。
- EmoGraph Journal_v18 的第 11–14 页共 96 帧。该版使用上述时序，轻量版在 LibreOffice Impress 7.3.7.2 中逐帧验证，原图版每页抽查四帧。Windows PowerPoint 当时未实测。交付时按实际播放器、版本和验证范围报告结果。
