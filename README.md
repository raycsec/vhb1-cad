# Hasselblad VHB1 • A3.3

哈苏 X 系列 3400 mAh 电池的独立机械复原。模型覆盖四件外壳、两节圆柱电芯、连续支架、软板与补强、主板、插座和镍片。设计依据包括多视角商品照、维修样件和公开规格。没有原厂机械图或 CT 数据。

[**在线查看三维装配与爆炸图**](https://raycsec.github.io/vhb1-cad/)　·　[下载离线网页](https://raw.githubusercontent.com/raycsec/vhb1-cad/main/A3_view.html)　·　[图 07 铭牌](https://raycsec.github.io/vhb1-cad/#label)　·　[FPC 丝印](https://raycsec.github.io/vhb1-cad/#fpc)

![三维装配浏览器](Renders/viewer.png)

点选或搜索 94 个零件，可单独查看、隐藏、聚焦和读取装配包围盒。拖动滑块控制爆炸距离，也可播放合拢动画。平铺视图会逐件放大，不能据此比较相对大小。可在本机打开 STEP、GLB、STL 或 OBJ。详见 [浏览器操作及构建](Web)。



## G16 双侧机械互锁与整机非线性瞬态

[阻塞慢放](https://raycsec.github.io/vhb1-cad/g16/#jam) · [浅插慢放](https://raycsec.github.io/vhb1-cad/g16/#interlock) · [耦合机构时程](https://raycsec.github.io/vhb1-cad/g16/#impact) · [整机有限元](https://raycsec.github.io/vhb1-cad/g16/#fea) · [容屑槽](https://raycsec.github.io/vhb1-cad/g16/#dust)

与 G15 相同的零件数，取消 D02 长尾及 C01 双臂。原钢叉两侧检查横向入位，背片检查轴向动作。200 mm/s 浅插时槽肩峰约 21.7 N，已扣合的三维缩减有限元算得约 27.2 N。阻尼、塑壳强度和污染后的复位余力仍须验证，仅供无电试制。

[完整包](G16/G16-kit.zip) · [单仓](G16/G16_SOLO.step) · [三仓](G16/G16_HUB.step) · [卡位](G16/G16_BLOCK040.step) · [工程说明](G16/engineering.md) · [三维有限元](G16/G16_fea.zip) · [机构求解](G16/G16_dynamics.zip) · [粉尘与偏载](G16/G16_skin.zip)

## G15 浮动锁头、平片底垫与开缝导套

[滑头慢放](https://raycsec.github.io/vhb1-cad/g15/#recoil) · [九组时程](https://raycsec.github.io/vhb1-cad/g15/#impact) · [挡舌](https://raycsec.github.io/vhb1-cad/g15/#gate) · [单仓](https://raycsec.github.io/vhb1-cad/g15/#solo) · [三仓](https://raycsec.github.io/vhb1-cad/g15/#hub)

每仓较 G14 新增一个浮动滑头和一片开缝导套。取消密封要求，四个弧区共用一张模切底垫。代表性 150 g 倒置、直接回冲 600 mm/s 时，算得滑头压程 2.19 mm，槽肩峰值 40.08 N。钢叉版 200 mm/s 浅插反例约 125 N，且存在偏压、侧鼓、积尘卡滞风险。仅供无电试样研究。

[完整包](G15/G15-kit.zip) · [单仓 STEP](G15/G15_SOLO.step) · [三仓 STEP](G15/G15_HUB.step) · [工程说明](G15/engineering.md) · [动力学](G15/G15_force.zip) · [塑料槽有限元](G15/G15_shell.zip) · [导套](G15/G15_strip.zip) · [针板](G15/G15_C01.zip) · [滑头](G15/G15_D02.zip) · [同形材料对比](G15/G15_mass.zip)

## G14 双腔减速、钢舌圆角和塑料卡槽仿真

[仓底慢放](https://raycsec.github.io/vhb1-cad/g14/#recoil) · [反冲时程](https://raycsec.github.io/vhb1-cad/g14/#impact) · [锁舌圆角](https://raycsec.github.io/vhb1-cad/g14/#roots) · [单仓](https://raycsec.github.io/vhb1-cad/g14/#solo) · [三仓](https://raycsec.github.io/vhb1-cad/g14/#hub)

A01 底部留两个独立气腔，每仓新增一片连体硅胶膜，复用 H1 顶簧孔。按 130 g 倒置、插入与反冲均 600 mm/s、101.325 kPa、即时脱唇估算，锁肩峰值 41.15 N，硬限位余程 0.267 mm。双腔漏气时仍撞限。原厂塑料承载和密封寿命待实测，当前仅供无电试制。

[完整包](G14/G14-kit.zip) · [单仓 STEP](G14/G14_SOLO.step) · [三仓 STEP](G14/G14_HUB.step) · [工程说明](G14/engineering.md) · [动力学](G14/G14_force.zip) · [塑料槽有限元](G14/G14_shell.zip) · [钢舌工艺及有限元](G14/G14_D01.zip) · [首件检查](G14/G14_inspection.pdf)

## G13 快插、长导脚和弹簧座

[快插剖面](https://raycsec.github.io/vhb1-cad/g13/#fast) · [抗俯仰](https://raycsec.github.io/vhb1-cad/g13/#catch) · [单仓](https://raycsec.github.io/vhb1-cad/g13/#solo) · [三仓拆装](https://raycsec.github.io/vhb1-cad/g13/#assembly) · [速度与摩擦](https://raycsec.github.io/vhb1-cad/g13/#speedtest)

下移机械止挡 1.20 mm，越肩后的插入余程扩大至 1.66 mm。加长双导脚，背片保留加厚承压台、短柱及抗俯仰靠挡。H4 动端采用带圆角的长圆槽。独立零件数、外部尺寸和按键位置均未增加或改变。快插与回弹分别核算，尚未完成实物冲击、磨耗和载流试验。在线版复用 G11 相同网格，离线版直接打开 index.html。

[完整包](G13/G13-kit.zip) · [单仓 STEP](G13/G13_SOLO.step) · [三仓 STEP](G13/G13_HUB.step) · [制造说明](G13/engineering.md) · [受力校核](G13/G13_force.md) · [背片双梁](G13/G13_A02.zip) · [一体锁舌](G13/G13_D01.zip) · [钢叉与平件](G13/G13_fab.zip)

## G12 背片双梁和偏置弹簧

[联锁慢放](https://raycsec.github.io/vhb1-cad/g12/#start) · [弹簧位置](https://raycsec.github.io/vhb1-cad/g12/#spring) · [单仓](https://raycsec.github.io/vhb1-cad/g12/#solo) · [三仓拆装](https://raycsec.github.io/vhb1-cad/g12/#assembly) · [公差与按力](https://raycsec.github.io/vhb1-cad/g12/#test)

取消独立 E01 滑块，A02 背片切出双梁，H4 沿轴向直接复位。每仓三组刚体运动组件和七根压簧。原位按钮、2.36 mm 总行程和静态模组厚度 27.80 mm 不变。试制前要检查俯仰、快速回扣、端圈支承、挡边磨耗及首次导通时序。在线版复用 G11 的相同网格数据，完整包内的独立网页可直接离线打开。

[簧位图 PDF](G12/G12_springs.pdf) · [可编辑矢量图](G12/G12_springs.svg) · [完整包](G12/G12-kit.zip) · [单仓 STEP](G12/G12_SOLO.step) · [三仓 STEP](G12/G12_HUB.step) · [制造说明](G12/engineering.md) · [受力校核](G12/G12_force.md) · [背片双梁](G12/G12_A02.zip) · [一体锁舌](G12/G12_D01.zip) · [钢叉与平件](G12/G12_fab.zip)

## G11 一体直退锁舌和底部独立夹紧

[动作和 STEP 切面](https://raycsec.github.io/vhb1-cad/g11/#play) · [预装与底部拆解](https://raycsec.github.io/vhb1-cad/g11/#assembly) · [摩擦与冲击](https://raycsec.github.io/vhb1-cad/g11/#test) · [支承台](https://raycsec.github.io/vhb1-cad/g11/#base)

一体钢舌沿厚度方向退让，保留电池原槽。移除双曲槽和细柱。模块内四个独立运动件、七根弹簧。每仓四台承力、两枚内夹螺钉。保持原位按钮和 27.80 mm 模组厚度。按键总程 2.36 mm。网页可对照满载摩擦、局部减摩和反冲速度。仅供无电首件验证，仍需核查磨耗、接触时序、反跳、偏压和热循环。

[完整包](G11/G11-kit.zip) · [单仓](G11/G11_SOLO.step) · [三仓](G11/G11_HUB.step) · [制造与复算](G11/engineering.md) · [直退锁舌](G11/G11_slide.md) · [受力与时序](G11/G11_force.md) · [底盖](G11/G11_host.md)

## G10 三段凸轮、滑头承托与底装外壳

[三仓四面封闭](https://raycsec.github.io/vhb1-cad/g10/#housing) · [拆装动画](https://raycsec.github.io/vhb1-cad/g10/#assembly) · [支架定位](https://raycsec.github.io/vhb1-cad/g10/#base) · [动作](https://raycsec.github.io/vhb1-cad/g10/#play) · [计算对照](https://raycsec.github.io/vhb1-cad/g10/#test)

保持 27.80 mm 模组厚度与原位顶键。按键行程 2.06 mm，三段凸轮先退针，随后退锁。弹簧按独立 ±10% 筛查。双槽直段名义单侧偏摆 0.199°。一体承托肩分担锁头载荷。单、三仓均以底板定位、整垫预紧。高摩擦、冲击压痕、垫料曲线和长期磨损仍需无电样件验证。

[离线完整包](G10/G10-kit.zip) · [单仓](G10/G10_SOLO.step) · [三仓](G10/G10_HUB.step) · [装配说明](G10/engineering.md) · [回位](G10/G10_force.md) · [滑头](G10/G10_slide.md) · [压垫验收](G10/supplement.md)

## G9 双段导向钢叉和分体铝键帽

[针板四耳](https://raycsec.github.io/vhb1-cad/g9/#guides) · [按键分解](https://raycsec.github.io/vhb1-cad/g9/#cap) · [背片固定](https://raycsec.github.io/vhb1-cad/g9/#keeper) · [摩擦对比](https://raycsec.github.io/vhb1-cad/g9/#test) · [完整包](G9/G9-kit.zip)

保持 27.80 mm 模组厚度、原位键和 1.74 mm 键程。钢叉承压，铝键帽独立定位粘接。针板四耳增高至 2.40 mm，钢背片由四组螺钉与嵌件固定。滑头采用贯通圆柱。名义几何、局部有限元和弹簧动态已复算，摩擦、焊接、防转和循环寿命待实测。

[单仓 STEP](G9/G9_SOLO.step) · [三仓 STEP](G9/G9_HUB.step) · [工艺与验证](G9/engineering.md) · [回位与冲击](G9/G9_force.md) · [锁头接合](G9/G9_slide.md)

## G8 沿电池槽回扣的底装电池座

[同步运动演示](https://raycsec.github.io/vhb1-cad/g8/#play) · [三仓中键](https://raycsec.github.io/vhb1-cad/g8/#hub) · [装配与局限](G8/engineering.md) · [单仓 STEP](G8/G8_SOLO.step) · [三仓 STEP](G8/G8_HUB.step) · [完整项目](G8/G8-kit.zip)

D01 在电池导槽内横移 3.80 mm 并抬升 1.15 mm。H5 推动回扣，槽肩回弹带动 D02 解开 E01 挡肩，针板接近铜块。按键先退针再退锁，行程 1.74 mm。保留 G7R 矩形针罩，未采用旧 R01 杠杆。独立模组厚 27.80 mm，五个独立运动件，八根弹簧。

[同心导柱与摩擦](G8/G8_track.md) · [三张局部 DXF](G8/G8_DXF.zip) · [锁头受力](G8/G8_fea.md) · [186 个姿态](G8/checks.csv)

按 A3 模型计算的几何与受力尚需实物验证。联锁回位对摩擦敏感，短榫接合强度、出针顺序及快速释放需实测。

## G7R 底装电池座

[矩形针罩](https://raycsec.github.io/vhb1-cad/g7/#nose) · [A01、A03、C02 配套修订](docs/g7/G7_RECT.zip)

C02 为 6.60 × 15.00 mm 的圆角矩形，四角 R1.30，A03 窗口单边外扩 0.18 mm。将 A01 过插止挡从 1.60 调至 0.80 mm，配套调整两处弹簧座开口。最小名义轴向净空 0.205 mm，越肩后余 0.30 mm。真实装配误差与锁钩响应速度待测。文件名沿用 G7。[轮廓校核对照表](docs/g7/C02check.md)。

[交互机构与动作演示](https://raycsec.github.io/vhb1-cad/g7/) · [齐平针座](https://raycsec.github.io/vhb1-cad/g7/#nose) · [底装](https://raycsec.github.io/vhb1-cad/g7/#service) · [双面软板](https://raycsec.github.io/vhb1-cad/g7/#kelvin) · [离线包与源码](G7/G7-kit.zip)

按键叉、带耳针板、钢锁钩和联锁块控制插拔。另有七根弹簧、固定塑料框架、两张平片、针罩、FPC 和六根探针。每仓 22 件，含主机壳和螺钉单仓 28 件、三仓 74 件。保留 10 × 3.10 mm 按键原位，模组厚 27.80 mm。软板改为下针载流、上针独立取样，T03、T04 的功能已经互换。

[单仓 STEP](docs/g7/G7_SOLO.step) · [三仓 STEP](docs/g7/G7_HUB.step) · [机壳](docs/g7/G7_host.zip) · [平片 DXF](docs/g7/G7sheet.zip) · [KiCad 及针脚表](docs/g7/fpc.zip) · [强度](docs/g7/G7strength.md) · [装配、计数和风险](docs/g7/engineering.md)

名义几何、受力和电阻均为工程估算。未完成实物装配、回位、耐久与带载温升试验。

## G6 电池座与 P3 三件式卡槽（历史）

[三件外壳分解和机芯拆装](https://raycsec.github.io/vhb1-cad/g6/#p3) · [插拔动作](https://raycsec.github.io/vhb1-cad/g6/) · [双面排线](https://raycsec.github.io/vhb1-cad/g6/#kelvin) · [七件有限元](https://raycsec.github.io/vhb1-cad/g6/#check) · [模型、源码及离线网页](G6/G6-kit.zip)

标准单槽和三槽均可从底部抽出机芯。三件为导向筒、承力底托和检修盖，每仓另需两颗贯穿螺钉。独立活动机构、弹簧、排线及主机紧固件另计。原位按键直下 1.84 mm，动作顺序为先退针、后退销。薄型单槽沿用单独的 22.88 mm 组件方案。

- [单槽 STEP](docs/g6/P3_SOLO.step) · [三槽 STEP](docs/g6/P3_HUB.step) · [P3 参数源文件](docs/g6/P3.zip) · [装配](docs/g6/P3.md)
- [独立壳体与底盖 DXF](docs/g6/P3shop.zip) · [加工说明](docs/g6/P3shop.md) · [钢片下料](docs/g6/laser6.zip) · [公差与挠度](docs/g6/P3check.md)
- [KiCad](docs/g6/G6_FPC.kicad_pcb) · [铜层复算](docs/g6/copper_notes.md) · [试制边界](docs/g6/engineering.md)

118 个机芯姿态及五个外壳状态为名义几何检查。尚未实测锁紧、插拔寿命和 4 A 温升。仅供样机设计复核。

## G5 指压式电池座（历史）

[三槽与单槽交互总装](https://raycsec.github.io/vhb1-cad/g5/) · [滑块联锁](https://raycsec.github.io/vhb1-cad/g5/#cam) · [回位导柱](https://raycsec.github.io/vhb1-cad/g5/#return-spring) · [下出线](https://raycsec.github.io/vhb1-cad/g5/#route) · [有限元云图](https://raycsec.github.io/vhb1-cad/g5/#check) · [模型与源码](https://raycsec.github.io/vhb1-cad/g5/G5-kit.zip)

外移摇臂中心行程 1.81 mm，侧向包络增加 11.6 mm。短滑块替代悬臂，输出凸轮先退针再解锁。外壳、底板及电池三种装配见 [试制说明](docs/g5/engineering.md)。82 个机芯姿态与 6 件局部静力分析仅限名义模型。复位对摩擦敏感，尚未制作样机。

## G4C 封闭式组件（历史）

[三槽总装](https://raycsec.github.io/vhb1-cad/g4c/#hub) · [薄单](https://raycsec.github.io/vhb1-cad/g4c/#slim) · [居中单槽](https://raycsec.github.io/vhb1-cad/g4c/#solo) · [主机底部安装](https://raycsec.github.io/vhb1-cad/g4c/#mount) · [按压演示](https://raycsec.github.io/vhb1-cad/g4c/#flush) · [六面检查](https://raycsec.github.io/vhb1-cad/g4c/inspection/) · [项目包](https://raycsec.github.io/vhb1-cad/g4c/G4-kit.zip)

键帽与横梁一体。装入锁止后，端片和按键与主机上框齐平。顶框面厚 1 mm，组件从下方以四颗 M1.6×5 螺钉固定。薄款组件 22.86 mm，含主机上框 23.41 mm。四壁及底盖封闭。窄键全行程需压头，实测强度、温升和插拔寿命待验证。[装配边界与数据](docs/g4c/engineering.md)

## G4 上插式单槽与三槽（历史）

[三槽演示](https://raycsec.github.io/vhb1-cad/g4/?archive=1) · [薄型单槽](https://raycsec.github.io/vhb1-cad/g4/?archive=1#slim) · [居中单槽](https://raycsec.github.io/vhb1-cad/g4/?archive=1#solo) · [触针剖面](https://raycsec.github.io/vhb1-cad/g4/?archive=1#probe) · [锁舌](https://raycsec.github.io/vhb1-cad/g4/?archive=1#hook) · [开尔文取样](https://raycsec.github.io/vhb1-cad/g4/?archive=1#kelvin) · [全套下载](https://raycsec.github.io/vhb1-cad/g4/G4-kit.zip)

三款使用连续内衬、六孔随动针座和一体加宽锁舌。薄型单槽含按键和底托厚 22.84 mm。三槽中心距 27 mm。参考 [工程说明](docs/g4/engineering.md)、[装配指南](docs/g4/assembly.md) 和 [强度筛查](docs/g4/strength.md)。用于机械试制，尚未通过实测或带电验证。BTB 与主板留空。

## G2 原槽锁定测试座

[插入、回弹、压针和释放](https://raycsec.github.io/vhb1-cad/g2/) · [座底预留区与针板](docs/g2/G2_FPC.md) · [机械评审](docs/g2/engineering.md) · [项目包](https://raycsec.github.io/vhb1-cad/g2/G2-kit.zip) · [版本导航](https://raycsec.github.io/vhb1-cad/hub/)

## 本轮结构核查

03 等厚端片与 04 圆截面密封圈已同步至 STEP、FreeCAD 和三维查看器。L6 保留维修样件可辨的标记。前壳导槽末端内侧 0.10 mm 避空为 L4、L6 配合假设，0.58 mm 是当前模型在此处的剩余壁厚，未确认原厂有该级差。

## 实物对照与三维点检

[实物偏差表与逐面索引](https://raycsec.github.io/vhb1-cad/audit.html) · [前壳斜面点检](https://raycsec.github.io/vhb1-cad/?v=33#inspect) · [直焊铜块](https://raycsec.github.io/vhb1-cad/?v=33#copper)

* 前壳四孔台的坡脚和坡顶用轴向圆弧连接，两侧及平台轮廓用独立滚圆特征。改动 FreeCAD 中的 `ContactLedgeRound` 和 `RampFlankRound` 可分别调半径。坡面轴向圆弧在 `InnerSlope` 中。图 06 和图 13 的坡边位置有差异，现有影像不能确定标称半径。
* 依据持有人说明，P1 至 P4 为直接焊在软板上的平底铜块。厚度由触面 Y = −8.44 与软板 Y = −7.80 推得 0.64 mm。未分出单独的焊层，金色来自照片，镀层成分未知。孔壁与铜块单侧设计间隙 0.045 mm。
* 图 01、03、04、05、11 用于调整主板圆标及排线焊点位置。图 02、10 留作本轮交叉检查。远端圆标的图像偏差分别由 13.45、8.28 px 降至 0.95、2.02 px。图 02 首焊点仍差 17.15 px。板边判读、锡面反光和透视均会影响结果。
* [实物与投影逐点表](Report/real_samples.csv) · [分部位偏差](Report/real_summary.csv) · [主板调整前后](Report/board_before_after.csv) · [坡面亮度剖线](Report/slope_refs33.csv) · [内壁参照点](Report/wall_refs33.csv)。坐标按原图左上角起算，向右、向下为正。产品图含渲染素材，维修照片跨批次，重复角度和拟合点不计作独立精度证明。
* [分件依据](Report/per_part.csv) · [面](Report/faces.csv) · [棱](Report/edges.csv) · [顶点](Report/vertices.csv) · [间距](Report/clearances.csv)。索引针对本版无字 STEP。CAD 检测结果用于判断文件和配合，只有照片对位记录可用于评价外观差异。

![直焊铜块近景](Renders/copper.png)

## A3.3 局部复核

[沉板插座背面](https://raycsec.github.io/vhb1-cad/#jack) · [PCB 通槽](https://raycsec.github.io/vhb1-cad/#slot) · [前壳斜面](https://raycsec.github.io/vhb1-cad/#slope) · [后壳限位筋](https://raycsec.github.io/vhb1-cad/#ribs) · [码区特写](https://raycsec.github.io/vhb1-cad/#qr)

| 部位 | 复原结果与依据 |
|---|---|
| R01 沉板插座 | 根据图 02、04、11 和沉板安装方式去掉旧版背板及推定的 R07 焊接条。保留 R09、R10 两只尾脚，编号不作重排。主板组共 36 件。板厚 0.60 mm，U 槽宽 5.46 mm。4 个横截面均无板材横跨插座背部。 |
| 前壳 | 图 06、12、13 可见四孔平台前端的斜面。按图 06 的长度比例估计导入段长 2.60 mm，依相邻壁面高差 1.47 mm 得到约 29.5°，两端按 R0.40 mm 过渡，长边和两侧按 R0.30 mm 滚圆，半径未实测。 |
| 后壳 | 根据图 05、10、13 分开处理低导筋、外侧 U 形耳、弧形止挡、横筋和中央短筋。对应高度分别取 0.45、1.25、1.10、0.65、0.50 mm。影像支持高低关系，高度为估计值。 |
| 二维码 | 图 07 码区采用产品图样件编号 11BXK84 / D76003A。二维码约 4.48 mm 见方，中心为 (5.098, 10.250, 6.252) mm。两版材质及独立近景均已回读。 |

[主板开槽复核](Checks/socket_check.json) · [内壁测量](Checks/shell_check.json) · [印刷面 STEP](Report/QR07.step) · [平面 DXF](Report/QR07.dxf)

印刷层使用独立的零厚度面，按原点与主装配叠放。DXF 水平轴为 68.40 − Z，竖直轴为 −X。平面印刷图形不计入 94 个三维实体。主装配的浅刻版保留产品图版式的主要字样，图 07 印刷层可配合无字版装配使用。

| 前壳斜面 | 后壳限位筋 |
|---|---|
| ![前壳](Renders/inner-slope.png) | ![后壳](Renders/inner-ribs.png) |

## 打开模型

| 文件 | 适用场景 |
|---|---|
| [A3.FCStd](A3.FCStd) | 在 FreeCAD 内改草图、圆角和布尔特征 |
| [A3.step](A3.step) | 直接编辑、装配与测量 |
| [A3_marked.step](A3_marked.step) | 后壳带主要字样浅刻，深度为表现值 |
| [A3_PBR.glb](A3_PBR.glb) | 自绘丝印、多语言铭牌、材料和细纹 |
| [A3_view.html](A3_view.html) | 下载后在支持 WebGL 2 的浏览器离线打开，33 个预设，支持分组和逐件操作 |
| [Shell](Shell) | 前壳、后壳、顶部铝片、密封圈、拆盖及合盖状态 |
| [Parts](Parts) | 独立支架、FPC 与补强、主 PCB、镍片 |
| [尺寸依据](Report/parameters.csv) · [零件明细](parts.csv) | 外形、内腔、支架、板件、折弯和压头参数 |

CAD 单位为毫米，glTF 使用米。原点在顶部贴片外表面中心，+Z 指向充电孔，−Y 指向相机触点，分型面为 Y = 0。外包络为 42.30 × 21.80 × 68.40 mm。尺寸为复原值，不能据此推断加工公差。STEP 保留实体和曲面，特征历史保存在 FreeCAD 原生文件内。

## 装配细节

* **[L6 包覆段](https://raycsec.github.io/vhb1-cad/#kt15)**　图集第 6 张可见两行 KT15 / 3800D 及相邻四处焊痕，标记与[科特 KT15-3800D](https://www.made-in-china.com/showroom/ketersh/product-detailkMvJcLfosmWE/China-PPTC-Thermistor-KT-D-DL-Series-.html) [电池保护用 PTC](https://m.gys.cn/baohuqijian/3880947633.html) 相符。模型保留包覆外形，厚度及内部叠层待测，未确认所有批次通用。
* **四件外壳**　两半塑料壳、周向密封圈与顶部铝片。[03 铝片](https://raycsec.github.io/vhb1-cad/#flatcap) 按实物改为等厚平片，无内侧凸台和周边台阶。0.60 mm 为保留装配位置的总厚度估计，铝片与粘接层各自厚度未测。[04 密封圈](https://raycsec.github.io/vhb1-cad/#seal) 依持有人说明采用圆截面，线径 Ø0.790 mm 按现有槽宽估算，示意自由状态。未测线径和压缩量。前壳含内凸台、导槽和四孔，后壳含插座限位弧筋、侧耳和 U 形筋。两半壳按零间隙贴合，未确认有卡扣。可另查 [贴合面 STEP](Report/Contact_Y0.step) 和 [DXF](Report/Contact_Y0.dxf)。约 171.02 mm² 是几何公共面积，施胶范围未知。
* **连续塑料支架**　两圆弧座、端部台阶、支撑面、软板通道及四个一体固定点。压头按翻边和凹窝重建，工艺可能为塑料铆接。没有原厂制程记录，柱根、内部槽形和压头尺寸属于估计。
* **板件**　一块主 PCB 和一条连续弯折的 FPC。触点区背面贴 FR4，无背面器件。排线伸至主板的五个焊区。插座包括中心针、内衬、冲压舌片、短窗、侧缺口、焊脚。2.5 × 0.7 mm 为插头参考规格，母座内部配合未测。
* **电芯与镍片**　两节反向的 NCR18650GA 几何样件，含套膜、颈槽、端部折边、端子和绝缘环。电芯内部为包络。带双长孔的跨接片折至 B1，另两片从贴片端分别折向主板与软板。四个电芯端和四个搭接区共建 32 处压印。遮挡部分根据同类位置补齐，压痕不代表实际熔核或点焊工艺。
* **依据范围**　不同拆修批次的板号、喷码和电芯存在差异。板内侧只表达可见范围。不含隐藏铜层、真实网表或未经定位的芯片。BQ28Z610 的装配位置没有可核对的影像。整机用于几何及外观研究，不能直接作为开模、加工、电气互换或维修的依据。

![插孔端镍片](Renders/jack_end.png)

## 丝印与外观

[11 组矢量图形与来源](Source/Marks/SOURCES.md)　·　[九组图形的图 07 对位记录](Report/mark_alignment.csv)

采用公开矢量校准 KC、CE、BIS、圆形 PSE、四向回收标、划叉垃圾桶、UR 和 UKCA。BSMI 依据官方图例重建。锂电回收箭头和 PCT 按样件版本重绘。被遮挡区域没有作为精度依据。UR 位于软板第二行，UKCA 只在产品图批次出现。铭牌及丝印的修订进入 SVG、GLB 和浏览器，二维码和两行编号另提供独立的 STEP 印刷面。

![图 07 铭牌](Renders/label07.png)

![FPC 矢量字形](Renders/flex_label.png)

板面由矢量路径、圆形与圆角矩形生成，仅包含阻焊底色、焊盘、孔位和丝印。无需原始照片即可生成材质。主板和 FPC 的字符使用独立的笔画和间距参数，无铜层走线。字形依据局部字框重绘。原厂字库、个别反光字符及批次码无法由影像完全确认。

[主板 SVG](Source/DJ27_PCB.svg) · [软板 SVG](Source/DJ27_FPC.svg) · [笔画与位置表](Report/letters.csv) · [默认背壳](Source/VHB1_label.svg) · [另一批背壳](Source/Label_07.svg)

主板 UV 的毫米坐标为 U = 66.44 − Z，V = 4.15 + X。FPC 为 U = 62.58 − Z，V = 3.5 − X。丝印的 U、V 对应字行左下角，旋转角沿图面顺时针计。图 07 版铭牌在查看器中单独切换，被遮挡的码区使用产品图中另一块样件的二维码和配套编号，位置依照图 07。

## 修改及复查

1. 在 [Source](Source) 的工作副本中改 `VHB1_dimensions.json` 或 `interior.json`。前者驱动外形，后者驱动板件、支架和镍片。细部曲线还可在 `inside.py` 和 `routing.py` 中修改。
2. Python 3.13 与 build123d 0.13.0 下执行 `python assembly.py` 生成 STEP、零件表、焊印表和原生建模所需的中间文件。刻字使用 Arial，缺少该字体时可能发生字体替换。
3. 使用 FreeCAD 1.1.4 的 FreeCADCmd 依次运行 `native.py`、`gui.py`、`testfeatures.py`。第二步需要可用的 FreeCAD GUI 库。原生文档有 42 个草图与 75 个圆角特征，部分截面圆弧需改草图半径。修改参数后重新检查相邻实体与相切关系。
4. 执行 `python check.py A3.step A3_marked.step` 和 `python sections.py`。另可用 `python seam.py` 导出贴合面，需 ezdxf、NumPy。
5. [lettering.py](Source/lettering.py) 定义板面笔画，[artboards.py](Source/artboards.py) 生成两块板的图层。执行 `python marks.py` 写回两版铭牌，然后执行 `python surface.py` 生成 GLB 和面索引。运行 `python catalog.py` 刷新依据，使用 `python verify_index.py`、`python clearances.py` 检查面对应和间距，需 numpy、opencv-python、Pillow、resvg-py。使用 `npm ci` 和 `python packview.py` 可生成旧版分组视图 A3_classic.html。新版逐件查看器的生成流程见 [Web](Web)。Three.js 许可见 [Third-party notice](Source/ThreeJS-LICENSE.txt)。

在 Source 目录运行 `python socket_check.py`、`python shell_check.py` 可从生成的 STEP 复核槽口和内壁。执行 `python serial_layer.py` 可从 Label_07.svg 重建印刷层，需要 svgpathtools 和 ezdxf。

随附 [检测记录](Checks) 包括 STEP 重读、实体有效性和体积干涉、FreeCAD 参数回算、GLB 材质校验。[37 组界面间距](Report/fit_check.csv) 为导入几何的最短距离。[压印坐标表](Report/welds.csv) 标注各组依据。零间距只表示接触，不能证明导电、粘接或承载性能。

## 公开参考

影像结构参照[电芯拆解图集](https://xhslink.com/o/ASLTAi28mS0)、[两端与支架视频](https://xhslink.com/o/2jECtJOYjaQ)和[贴片拆除视频](https://xhslink.com/o/7DMFSJfIa2N)。电芯尺寸参照[松下工业电池目录](https://energy.panasonic.com/dam/master/pdf/eu/catalog/Panasonic_Industrial-Batteries-For-Professionals_Short-Form-Catalog.pdf#page=18)。压头外形可对照 [Branson 塑料铆接设计指南](https://www.branson.emerson.com/is/content/emerson/en/corporate/branson/documents/thermal-staking-design-guide-pgs.pdf#page=3)。

本项目与哈苏没有隶属关系。产品名称及图形标识仅用于描述研究对象。
