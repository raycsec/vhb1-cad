<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="theme-color" content="#f3f5f6"><title>VHB1 · 三维装配浏览器</title>
<style>__STYLE__</style></head>
<body>
<header>
  <div class="brand"><svg viewBox="0 0 38 38" width="36" height="36" aria-hidden="true"><rect width="38" height="38" rx="10" fill="#08756d"/><g fill="none" stroke="white" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M7 13.5 19 7l12 6.5L19 20Z M7 19l12 6.5L31 19 M7 24.5 19 31l12-6.5"/></g></svg><b>VHB1</b><span>三维装配浏览器</span></div>
  <div class="header-tools">
   <a id="compareActual" target="_blank" rel="noopener"><i data-i="fit"></i><span>实物核对</span></a>
   <button id="inspect" title="逐面点检与装配测距" aria-pressed="false"><i data-i="weld"></i><span>点检</span></button>
   <button id="atlas" title="铭牌图形"><i data-i="stamp"></i><span>铭牌图形</span></button>
   <button id="open" title="在本机打开 STEP、GLB、OBJ 或 STL"><i data-i="load"></i><span>打开文件</span></button><input type="file" hidden accept=".stp,.step,.obj,.glb,.stl" id="file">
   <details id="dl"><summary class="main" title="下载 VHB1 文件"><i data-i="down"></i><span>下载模型</span><i data-i="more"></i></summary><div class="menu" id="downloads"></div></details>
   <a class="github" aria-label="GitHub 仓库" title="GitHub 仓库" href="https://github.com/raycsec/vhb1-cad" target="_blank" rel="noopener"><i data-i="github"></i></a>
  </div>
</header>
<div id="workspace">
 <aside>
  <section class="treeHead">
   <div class="row"><strong>零件树</strong><span id="total">94</span><button id="all" title="恢复全部可见"><i data-i="eye"></i>全显</button><button title="收起零件树" id="close"><i data-i="panel"></i></button></div>
   <label class="search"><i data-i="search"></i><input type="search" id="search" aria-label="搜索零件" placeholder="搜索名称或编号"></label>
  </section>
  <div id="tree"></div>
  <section id="details"></section>
 </aside>
 <div id="mask"></div>
 <main id="stage">
  <div id="mount"></div><svg id="leaders" aria-hidden="true"></svg><div id="tags"></div>
  <div class="tools">
   <button id="expand" class="raised" title="打开零件树"><i data-i="panel"></i><span>零件</span></button>
   <nav class="raised"><button data-view="0"><i data-i="box"></i>装配</button><button data-view="1" class="active"><i data-i="explode"></i>爆炸图</button><button data-view="2"><i data-i="grid"></i>平铺</button></nav>
   <label class="preset raised"><i data-i="camera"></i><span id="selname">预设视角</span><i data-i="more"></i><select id="views" aria-label="预设视角"></select></label>
  </div>
  <div id="local" hidden><span id="filename"></span><button id="back"><i data-i="back"></i>返回 VHB1</button></div>
  <div id="dot0" class="probeDot" hidden>A</div><div id="dot1" class="probeDot" hidden>B</div>
  <section id="inspector" class="raised" hidden aria-label="几何点检">
   <div class="probeRow"><b>几何点检</b><label><input type="checkbox" id="snap">吸附本面顶点</label><button id="resetProbe">清除</button><button id="leaveProbe" title="退出点检"><i data-i="x"></i></button></div>
   <div class="probeRow"><select id="partId" aria-label="零件编号"></select><button id="prevFace" title="上一面">‹</button><input id="faceId" type="number" min="1" aria-label="面号"><span id="faceTotal"></span><button id="nextFace" title="下一面">›</button><button id="jumpFace">定位</button></div>
   <div id="prop"></div><div id="measure" aria-live="polite"></div><div id="tip"></div>
   <div id="source"></div><small>坐标取自模型，实物未实测。<a id="auditLink" target="_blank" rel="noopener">查面、棱和顶点 ↗</a></small>
  </section>
  <div id="side" class="raised">
    <button id="home" title="重置场景（R）"><i data-i="home"></i></button><button id="fit" title="适合窗口（F）"><i data-i="fit"></i></button>
    <hr><button id="plus" title="放大"><i data-i="plus"></i></button><button id="minus" title="缩小"><i data-i="minus"></i></button>
    <hr><button id="image" title="保存当前视图 PNG"><i data-i="image"></i></button><button id="full" title="全屏"><i data-i="full"></i></button>
  </div>
  <div id="context" class="raised" hidden><span></span><button id="focus">聚焦</button><button id="solo">单独看</button><button id="hide">隐藏</button><button id="clear" title="取消选择"><i data-i="x"></i></button></div>
  <div id="bar" class="raised">
   <button id="play" title="播放合拢或展开动画"><i data-i="play"></i></button>
   <label for="range">爆炸程度</label><input type="range" min="0" max="100" value="100" id="range"><output id="percent" for="range">100%</output>
   <div class="divider"></div><button id="label" class="active" title="零件标注"><i data-i="tag"></i><span>标注</span></button>
   <button id="ghost" title="半透明外壳"><i data-i="ghost"></i><span>透壳</span></button>
   <button id="weld" title="显示镍片焊印位置"><i data-i="weld"></i><span>焊印</span></button>
  </div>
  <div id="sample" hidden>图 07 排版　·　二维码与编号取自另一块样件</div><footer><span id="hint"><i data-i="mouse"></i>拖动旋转　右键平移　滚轮缩放　双击聚焦</span><span id="count"></span></footer>
  <div id="loading"><span></span><b id="message">正在加载装配模型</b><div class="track"><div></div></div></div><div id="toast" hidden></div>
 </main>
</div>
<dialog id="art">
 <div class="row"><strong>背壳铭牌　/　图 07</strong><button id="quit" title="关闭"><i data-i="x"></i></button></div>
 <div class="grid"><div id="list"></div><div class="artwork"><div id="symbol"></div><div class="row"><b id="symbolName"></b><a id="saveart" download><i data-i="down"></i>SVG</a></div></div></div>
 <p id="method"></p><div class="row end"><a id="ref" target="_blank" rel="noopener"></a><button id="toLabel" class="main">定位三维铭牌<i data-i="go"></i></button></div>
</dialog>
__DATA__
<script>__APP__</script>
</body></html>
