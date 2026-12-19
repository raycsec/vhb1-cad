from pathlib import Path as P
import csv,json,math,itertools
p=P(__file__).resolve().parent
def table(name,head,rows):
 with (p/name).open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(head);w.writerows(rows)
# Limits are incoming part / metrology targets. Correlated terms are budgeted once.
items=['底面基准','凸轮定位','槽与从动销半隙','轮廓位置','夹板平面度','热变形与残余','装板后自由针高','电池槽底相对基准','壳体及端片投影','层距误差','锁座高度','压缩挠度']
val=[.015,.020,.035,.010,.020,.010,.025,.035,.020,.080,.015,.050]
loose=[.04,.04,.04,.025,.05,.015,.152+.02,.06,.05,.15,.035,.07]
cases=[('单座厚度上限余量',.06,[0,8]),('板背到外框',.185,[0,1,2,3,4,5]),('针尖到槽底',.180,[1,2,3,4,5,6,7]),('退销至电池大面',.170,[1,2,3,5,7,10]),('锁座背面到外框',.140,[0,1,2,3,5,10]),('邻槽主体净距',4.16,[0,8,9]),('按键导框到邻槽',.40,[0,8,9]),('最小压缩量',.240,[1,2,3,5,6,7,11])]
# Allocation targets, not statistically observed production tolerances.
items+=['成品内腔负偏差','实测电池大面正偏差','薄膜局部起拱','T 口轮廓与位置','定位块形位','移动件偏摆','针肩到安装面的偏差','孔阶深度误差','焊后浮高偏差','针外径的半径正偏差','阶梯孔半径偏差','孔与筒轴偏心','锁舌平面端点','电池肩端实测偏移','装后横向基准误差']
val+=[.018,.020,.015,.035,.025,.040,.060,.025,.025,.0255,.010,.020,.012,.030,.025]
loose+=[.050,.050,.040,.080,.050,.080,.152,.040,.045,.0255,.025,.050,.030,.060,.050]
cases+=[('内腔厚向总游隙',.070,[12,13,14]),('B07 对内衬单边',.130,[15,16,17]),('针筒肩与孔阶轴向',.160,[18,19,20]),('针筒径向留胶空间',.070,[21,22,23]),('锁肩平面剩余长度',.09381,[24,25,26])]
ans=[]
for l,g,ii in cases:
    ans.append([l,g,round(sum(val[i]for i in ii),4),round(g-sum(val[i]for i in ii),4),round(g-sum(loose[i]for i in ii),4),' + '.join(items[i] for i in ii)])
table('tolerance.csv',['项目','名义 mm','最坏扣减 mm','精配后余量 mm','宽松情形余量 mm','组成'],ans)
# t-dependent clearance from exact nominal datums. Vary lifting distance without changing stroke preload.
study=[]
for i in range(400,751):
 t=i/1000;back=11.94-11.175-t;tip=t-.4
 study.append([t,round(back,4),round(tip,4),round(back-ans[1][2],4),round(tip-ans[2][2],4),round(min(back-ans[1][2],tip-ans[2][2]),4)])
table('sweep.csv',['升程','板背名义','针尖名义','板背最坏','针尖最坏','两者最小'],study)
opt=max(study,key=lambda x:x[-1])
print('opt',opt, 'fit',[(a[0],a[3])for a in ans])
(p/'fit.json').write_text(json.dumps(dict(cases=cases,vals=val,loose=loose,labels=items,ans=ans,opt=opt),ensure_ascii=False),'utf8')
