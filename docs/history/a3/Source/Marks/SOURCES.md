# VHB1 图形说明

这些图形用于描述样件的外观。模型没有经过认证，图形不构成认证凭据。标志及商标归各权利人所有。所有路径都以样件的印刷框为定位依据，可能与通用标志的规定比例有差异。

| 图形 | 来源与署名 | 处理 | 最终 NCC |
|---|---|---|---|
| [Li-ion](Li-ion.svg) | [Ktoetx](https://commons.wikimedia.org/wiki/File:Recycling_Li-ion.svg) | 按照片重绘。现成文件有边框，箭头折角和样件不同。独立拟合三个折带。 | 0.866 |
| [R39121](R39121.svg) | [BSMI](https://www.bsmi.gov.tw/wSite/public/Attachment/f1666231889875.pdf) | 按官方图例重绘。BSMI PDF 的图例是低分辨率图像，按其缺口、圆点和箭头轮廓重建，再与图 07 比对。 | 0.8836 |
| [BatteryReturn](BatteryReturn.svg) | [行政院环境保护署](https://commons.wikimedia.org/wiki/File:Recycling_symbol_Taiwan.svg) | 采用现成矢量。采用四向回收标的四个旋转箭头，校准与下行繁体字的距离。 | 0.8907 |
| [PSE](PSE.svg) | [Kouta3324](https://commons.wikimedia.org/wiki/File:Otsu_PSEimage.svg) | 采用现成矢量。使用圆框版，按样件收紧 PS 字距，微调 E 高度与字重。 | 0.9013 |
| [PCT](PCT.svg) | [Olegnaumov、Daniel Beardsmore](https://commons.wikimedia.org/wiki/File:GOST_R_mark.svg) | 按照片重绘。公开文件是实心底加反白字，样件为空心外框。另做轮廓版比较后，按原照重绘 P、C、T。 | 0.911 |
| [KC](KC.svg) | [韩国国家技术标准院](https://www.kats.go.kr/content.do?cmsid=501) | 采用官方矢量。直接从韩国国家技术标准院发布的 AI 文档提取 KC 曲线，按壳体样件的印刷框缩放。 | 0.9427 |
| [CE](CE.svg) | [MatthiasDD](https://commons.wikimedia.org/wiki/File:Conformité_Européenne_%28logo%29.svg) | 采用现成矢量。分开配准 C 和 E 的横向边界，保留样件字间距。 | 0.9534 |
| [BIS](BIS.svg) | [Commons](https://commons.wikimedia.org/wiki/File:Logo_Compulsory_Registratio.svg) | 采用现成矢量。保留注册标志的框和交叉环路径，按样件改为单色。 | 0.9263 |
| [WEEE](WEEE.svg) | [Commons](https://commons.wikimedia.org/wiki/File:WEEE_symbol_vectors.svg) | 采用现成矢量。使用轮子、桶盖、把手、桶身和斜叉的路径。图中无下横条，故不绘制横条。 | 0.9381 |
| [UR](UR.svg) | [Marsupilami](https://commons.wikimedia.org/wiki/File:Recognized_Component_Mark_logo.svg) | 采用现成矢量。图 12 的第二行，保留反向 R 与 U 的主体，按局部斜率校准，未辨出注册角标。 | 独立样本 |
| [UKCA](UKCA.svg) | [British Government、H005](https://commons.wikimedia.org/wiki/File:UKCA_filled.svg) | 采用现成矢量。产品图铭牌上的标识，替换原来用字体排出的两行字母。图 07 版未增加该标。 | 独立样本 |

## 对齐方法

图 07 长边旋转 0.78°，以 755 个原始像素对应 1650 个排版单位。对每个标志分别建立 480 × 500 的局部坐标窗。将矢量覆盖率按原图尺度做近似高斯模糊，标准差为 0.89 个源像素，再与对应位置的灰度做归一化互相关（NCC）。平移搜索范围为各方向 ±1.3 个源像素，缩放为各轴 0.94 至 1.06 倍，使用 Powell 法。原照仅用于本地分析。

[位置及分数](../../Report/mark_alignment.csv) 给出最初手绘、来源参照稿、对齐后手绘及最终路径的相关系数。R39121 的参照稿为依官方附图描出的矢量，PCT 的参照稿已按样件改成空心。对于同款矢量，优先使用能对应到具体来源的曲线，未根据分数机械取最高值。取整写回后再评分。Δu 和 Δv 是相对初始窗口的调整量。分数只反映该照片上的拟合程度，不能推导成轮廓准确率、尺寸公差或跨批次精度。

[UL 的标志类别说明](https://www.ul.com/resources/ul-schemes-and-certification-bodies) 及 [KC 的 AI 原稿](https://www.kats.go.kr/download.do?filename=3979_201409161544547790.ai) 用于识别图形。UR 的位置见 [软板](../DJ27_FPC.svg)，UKCA 见 [产品图铭牌](../VHB1_label.svg)。其余九项见 [图 07 铭牌](../Label_07.svg)。

矢量文件中的颜色已统一为印刷层颜色。`vector-fit.json` 保留图 07 九项的路径与局部变换，`marks.py` 负责写回两张铭牌。UR 的轮廓及其变换单独保存在 `lettering.py` 中。
