"""Attach evidence to each CAD part. Region names assist navigation, not metrology."""
from pathlib import Path
from collections import Counter
import csv,json
def table(fn):return list(csv.reader(open(fn+'.csv',encoding='utf-8-sig')))[1:]
def save(fn,r):
 with open(fn+'.csv','w',encoding='utf-8-sig',newline='')as f:csv.writer(f).writerows(r)
get=lambda f:json.loads(Path(f+'.json').read_text('utf8'))
def store(f,v):Path(f+'.json').write_text(json.dumps(v,ensure_ascii=False,separators=(',',':')),encoding='utf8')
def info(k):
 if k=='01':return '前壳','06、10、12、13、15、18、19','四孔和导槽轮廓可比对。斜面端部和侧边有过渡，半径及拔模角未测。'
 if k=='02':return '后壳','05、07、10、13、14','低筋、U 形耳、弧形止挡及尾端筋可辨。高度及内孔深度按间隙估计。'
 if k=='03':return '铝片','06、07、视频 3','按实物修订为等厚平片，无凸台。0.60 mm 为总装占位，未实测金属厚度。'
 if k=='04':return '密封圈','07、18、19、用户说明','按持有人说明采用圆截面，线径按装配槽宽估算。未测原始线径和压缩量。'
 if k[:2] in ['CL','CR']:
    n=int(k[2]);label=['钢壳','热缩膜','底盘','端部密封垫','端子','卷边','绝缘环','膜折边'][n-1]
    return ('左' if k[1]=='L' else '右')+'电芯 · '+label,'01、03、04、05、视频 2',('按 GA 外形建模，维修照片不能确定原装批次。' if n in (1,2)else '端面层厚与遮蔽处截面推定，未拆验单体。')
 if k[0]=='P':return ['圆铜块 1','圆铜块 2','长圆铜块 1','长圆铜块 2'][int(k[1])-1],'06、09、10、12、13、15','用户确认铜块直接焊在软板上。厚度按贴合估计，焊层厚度和镀层未测。'
 if k=='F01':return '折返软板','02、08、10、12、13','板形、印字与焊接端可辨。穿槽段和弯曲半径按装配估计。'
 if k=='F02':return 'FR4 补强','02、12、13、用户说明','背面无元件。补强厚度、边界和避让孔未实测。'
 if k=='F05':return '软板圆标','10、12、13','位置可见，直径按像素估算。'
 if k[0]=='F':return ('触点端焊盘阵列' if int(k[1:])<22 else 'B+ 端焊盘阵列'),'12、13','点阵可见。按照片估计节距，未推断铜层或电路。'
 if k[0]=='J':return ['绝缘座','插孔内衬','中心针'][int(k[1])-1],'02、04、11、用户规格','2.5 × 0.7 mm 为插头参考。插孔内径、深度和内接触结构未实测。'
 if k[0]=='D':return '排线焊点','02、04、08、11','五处焊接位置可辨，锡量及曲面轮廓近似。'
 if k[0]=='M':return '元件外形','02、04、11','按可见焊位估计包络，不指认具体器件及料号。'
 if k=='R01':return '主 PCB','01、02、04、05、11','插座沉入 U 形通槽。板边、0.60 板厚及 0.06 单侧间隙为估计。'
 if k in ('R04','R05'):return '主板圆标','02、04、11','位置可见，直径和表面处理推定。'
 if k=='R08':return '插座罩壳','02、04、05、11','弹舌、短窗和侧口可见，背部形状及薄板厚度未测。'
 if k in ('R09','R10'):return '插座尾脚','01、02、04、11','两处尾脚位置可辨，焊脚截面与折弯未测。'
 if k[0]=='T':return ('遮挡区空间包络' if k=='T01' else '局部器件包络'),'拆解图集 05','仅作空间占位。主控由用户指出为 BQ28Z610，影像不能确定封装落位。'
 if k[0]=='V':return '板孔金属筒','02、04、11','板边孔列可见。孔径、孔铜厚度和连通性未测。'
 if k=='W01':return '连续支架','02、04、10 至 13、视频 2','四个孔位和压头支持热铆推断。成型工艺、内部截面与压痕深度未确认。'
 if k[0]=='L':return ['双槽跨接与 B1 折返','正极回折片','负极错位片','软板 B+ 端','正极搭接区','包覆段外形'][int(k[1])-1],'02、04、11、12、图集 04–06、视频 2',('图集第 6 张可见 KT15 / 3800D 及相邻四处焊痕，标记与科特同名电池保护用 PTC 相符。模型保留包覆外形，厚度及内部叠层待测，未确认所有批次通用。'if k=='L6'else '可见端形与折向参与建模。遮挡焊印、片厚和折弯内径推定。')
 raise ValueError(k)
d=get('face_map');sources={};e=Counter(r[0]for r in table('edges'))
r=[['编号','零件','组','X 跨度 mm','Y 跨度 mm','Z 跨度 mm','面数','棱数','顶点数','参考图与来源','核对范围及局限']]
for row in table('parts'):
 k=row[2].split()[0];s=info(k);sources[k]=s
 r.append([k,s[0],row[1][0],*[round(float(row[i+3])-float(row[i]),6)for i in (5,6,7)],len(d[k]['f']),e[k],len(d[k]['v']),*s[1:]])
assert len(sources)==len(d)==94
save('per_part',r);store('part_sources',sources)
extra={'01':{},'02':{}}
for i,label in enumerate(d['01']['f'],1):
 z=label[-1]
 if z in ['端部坡面','斜面侧棱及交接','坡面端部过渡','内侧四孔平台','四孔台端头']:
    extra['01'][i]=['06、10、12、13','可见坡面和收窄关系。模型纵向 R0.40、侧边 R0.30 mm。样条交接面没有单一解析半径。']
 if '外侧' in z or '回钩' in z or '导轨' in z:extra['01'][i]=['02、09、15、18、19','按多视角导槽轮廓判断。部分样件跨批次，深度及小圆角未实测。']
for k in extra:
 for i,f in enumerate(d[k]['f'],1):
    if '分型接缝' in f[-1]:extra[k][i]=['05、06、10、13','分型面可见，按贴合建模。胶种、胶厚与隐藏扣合结构未确认。']
    if '密封槽' in f[-1]:extra[k][i]=['06、07、18、19','拆片后可见周向层次。肩部圆弧和密封槽深度为估计值。']
extra['02'][47]=['07、铭牌产品图','背壳平面。文字和图形为重绘贴图，二维码内容取另一块样件，未核实原厂字体文件。']
store('face_sources',extra)
print('catalogued',len(sources))

