# VHB1 三维装配浏览器

在浏览器打开项目根目录的 `A3_view.html` 可直接离线使用，需支持 WebGL 2。通过静态网站部署时使用 `docs` 目录。URL 末尾添加 `#label` 或 `#fpc` 可直接查看图 07 铭牌或软板。使用 `#slope`、`#ribs`、`#jack`、`#slot` 或 `#qr` 分别查看前壳斜面、后壳筋、插座背面、裸板通槽和码区。

## 操作

* 旋转用左键拖动，平移用右键，滚轮缩放。点实体或左侧名称选中，再点“单独看”或“聚焦”。双击实体聚焦。F 适应视图，H 隐藏选中项，R 复位，Esc 取消选择。
* 爆炸滑块可以连续展开或收拢。主板向外翻转，便于同时观察两面。位移和旋转只用于展示，不表示拆装路径。平铺时各件分别缩放。点击“全显”恢复隐藏件。
* 预设包含两版铭牌、软板、插座、镍片、壳内与压头。切换标注、透壳或焊印可核对相关细节。截图保存当前三维画布，网页上的按钮和标注不进入图片。
* 本地文件可拖入或选择 STEP、STP、GLB、STL 和 OBJ。解析过程在本机执行。GLB 应内嵌资源，STL 与 OBJ 假定为毫米。几何按网格分件，单一网格无法自动恢复原零件树。通用文件的爆炸方向依据包围盒估算。返回 VHB1 后可恢复专用预设和材质。

## 构建

在此目录执行 `npm ci` 和 `python build.py`。读取上一级的 A3_PBR.glb、parts.csv、Report/welds.csv、Source/Plate07.png 和 Source/Marks。生成 docs 与离线 HTML。构建离线包用 gzip 和 Base64 内嵌数据。网页仅在打开 STEP 时加载解析库。

[Three.js](https://github.com/mrdoob/three.js) · [Lucide](https://github.com/lucide-icons/lucide) · [occt-import-js 0.0.23](https://github.com/kovacsv/occt-import-js) · [Open CASCADE Technology](https://dev.opencascade.org/). 相关许可见 docs/license.*.txt，依赖版本见 package-lock.json。分发的 OCCT 前端及其压缩 wasm 来自未修改的 npm 包。可替换两个库文件后重新构建。

## 逐面点检

打开 `#inspect` 从四孔台开始，`#copper` 可查看平底铜块。开启点检后点选表面，青色半透明层会高亮对应的面，显示装配坐标和曲面参数。可输入面号再定位。开启吸附后选择本面离点击处最近的拓扑顶点。点两处得到装配距离，第三次点击重新开始。爆炸与平铺仅影响显示。样条曲面不显示单一半径。网页坐标由 GLB 拾取，精确几何请查 STEP。

构建时需要 Source 中的 face_map.json、part_sources.json 和 face_sources.json。先在 Source 运行 surface.py 与 catalog.py。索引仅用于同版内置模型。独立核验页 docs/audit.html 为本版数据快照。

GitHub 下载的单个 HTML 可以离线浏览模型。实物照片仅随原持有人的本地核验包保存。离线照片对照页须与 A3_view.html 位于同一目录。公开版请使用 [在线几何索引](https://raycsec.github.io/vhb1-cad/audit.html)。
