"""VHB1 plate artwork, revision 3.1. All curves are hand constructed, in local measurement-window coordinates."""
from pathlib import Path as P
import xml.etree.ElementTree as ET, json
ET.register_namespace('','http://www.w3.org/2000/svg')
color='#c5c1b8'
def outline(d,w,join='round',cap='butt'):
    return f'<path d="{d}" stroke="{color}" stroke-width="{w}" fill="none" stroke-linecap="{cap}" stroke-linejoin="{join}"/>'
def fill(d):return f'<path d="{d}" fill-rule="evenodd" fill="{color}"/>'
def group(k,src):return f'<g id="mark-{k}" aria-label="{k}">{src}</g>'
symbols={}
def add(k,ref,box,alt,source):
    x,y,w=ref;s=w/480
    tr=f'translate({x} {y}) scale({s:.11f}) translate(-240 -250)'
    z=f'<g transform="{tr}">{source}</g>'
    a,b,W,H=box
    i,j,v,h=alt
    z2=f'<g transform="translate({i} {j}) scale({v/W:.11f} {h/H:.11f}) translate({-a} {-b})">{source}</g>'
    symbols[k]=[ref,box,group(k,z),group(k,z2),source]
# Three separate strips. Folds and the voids between arrows are not rotationally identical.
add('Li-ion',(542,443,153),(79,81,318,301),(1324,154,73,66),
    outline('M140 156L172 100Q181 86 201 86L282 86Q301 85 308 100L324 127L344 115L306 176H230L262 161L226 98Q219 86 201 86 M140 156L201 189L239 121',9.2,'miter')+
    outline('M87 192L157 192L197 254L177 244L143 311Q136 322 143 335 M143 335L106 273Q95 255 102 238L118 193 M157 285L234 284L237 355L176 356Q155 355 143 335',9.2,'miter')+
    outline('M306 205L360 164L387 214Q398 234 389 256L350 337Q344 351 324 351L296 351L295 376L267 321L295 258L296 278L360 278Q379 278 388 259 M306 205L341 278',9.2,'miter'))
# Split circular R mark, two horizontal bars and the asymmetrical outlined arrowhead.
add('R39121',(1138,445,130),(80,50,330,355),(998,226,59,56),
    fill('M81 196C94 116 159 50 245 50C326 50 395 112 405 192L369 183C350 130 303 91 245 91C182 91 135 135 121 196Z M81 260H120C133 320 181 364 245 364C307 364 356 321 369 270L406 259C392 342 328 404 245 404C163 404 95 341 81 260Z')+
    fill('M83 200H287L255 164L365 225L258 293L291 256H83V236H179L255 217H83Z')+
    outline('M286 156L398 224L296 298',10,'miter'))
# Four independent hooked arrows pointing into a central diagonal cross.
add('BatteryReturn',(1259,449,132),(95,61,280,293),(1442,155,61,63),
    fill('M102 180V88Q102 62 127 62H211V99H143V190H163V155L215 209L163 261V231H127Q102 231 102 207Z M220 87Q220 62 244 62H343Q369 62 369 88V177H331V102H250V143H289L236 192L185 143H220Z M372 214V331Q372 351 351 351H264V315H333V227H296V258L250 209L296 157V190H346Q372 190 372 214Z M102 238H143V312H221V276H187L239 225L290 276H255V328Q255 351 227 351H123Q102 351 102 330Z'))
# Circular PSE. The letters are individually drawn to reproduce the PS/E placement.
add('PSE',(1124,295,154),(127,59,233,249),(1180,316,66,66),
    '<ellipse cx="241" cy="183" rx="110" ry="118" fill="none" stroke="'+color+'" stroke-width="12"/>'+
    outline('M178 200V116H205C238 116 238 159 205 159H178 M305 137C302 106 254 109 254 134C254 155 304 149 304 174C304 204 253 204 249 173 M271 215H222V274H273 M223 244H266',11.2,'miter'))
add('PCT',(1257,328,125),(52,78,377,327),(440,296,91,72),
    outline('M373 126C268 75 180 68 118 114C38 172 34 307 121 365C190 411 282 401 373 366L373 300C279 351 199 316 199 237C199 153 277 128 373 179Z',11.5,'miter')+
    fill('M85 285V205C86 133 188 132 194 201C197 247 161 275 116 265V332Q95 313 85 285Z M116 201V234Q157 238 157 204Q158 181 138 181Q116 181 116 201Z')+
    outline('M328 204H425V237H401V275H354V237H328Z',11,'miter'))
add('KC',(1253,186,146),(119,18,255,464),(554,306,65,114),
    fill('M120 21H211V84Q277 19 363 22V124C234 120 191 344 342 380V343C226 319 248 163 358 161V196C279 198 272 307 370 308V410C159 415 153 93 338 92V51Q241 60 184 165V49H149V450H184V327Q235 446 362 447V477Q276 481 211 421V479H120Z'))
add('CE',(1004,443,191),(37,73,405,357),(878,311,145,115),
    fill('M205 74C112 69 37 147 37 250S111 434 205 429V372C143 372 89 322 89 250S142 127 205 131Z M440 74C346 70 272 147 272 250C272 354 348 434 440 429V372C379 372 338 334 327 278H405V223H327C341 167 385 128 440 131Z'))
add('BIS',(763,404,132),(48,45,385,422),(1177,152,70,70),
    f'<rect x="64" y="63" width="353" height="390" rx="36" fill="none" stroke="{color}" stroke-width="25"/>'+
    outline('M270 198C314 160 289 107 245 107C196 107 173 156 200 187L296 272 M211 312C170 345 188 410 240 410C288 410 316 355 279 320L186 237',43,'round'))
add('WEEE',(1410,435,177),(24,3,431,459),(1029,309,116,119),
    outline('M33 15L432 450 M451 15L44 454',11.5,'miter')+
    outline('M148 99L183 395H294 M357 101L318 344 M140 95H360V107H140Z M152 92Q179 54 252 52Q310 52 349 95 M186 61H211V76H277V59 M219 168H272V187H219Z M183 395V412H201V396 M347 130H364V163H343 M321 253H340V266H319',10.5,'miter')+
    f'<circle cx="316" cy="378" r="30" fill="none" stroke="{color}" stroke-width="12"/><circle cx="316" cy="378" r="11" fill="none" stroke="{color}" stroke-width="8"/>')
for k,path in json.loads(P("vector-fit.json").read_text(encoding="utf8")).items():
    ref,box,_,alt,_=symbols[k]
    # Product plate and sample 07 share outlines, with separate print windows.
    positions={'Li-ion':(1324,154,73,66),'R39121':(998,226,59,56),'BatteryReturn':(1442,155,61,63),'PSE':(1180,316,66,66),'PCT':(440,296,91,72),'KC':(554,306,65,114),'CE':(878,311,145,115),'BIS':(1177,152,70,70),'WEEE':(1029,309,116,119)}
    add(k,ref,box,positions[k],path)
def serial07(root,parent):
    """Reuse the paired identifier and QR of the other VHB1 specimen, not the masked code."""
    from copy import deepcopy
    base=ET.parse(root/'VHB1_label.svg').getroot()[1]
    samples={c.get('aria-label'):c for c in base if c.get('aria-label')}
    matrix=next(c for c in base if c.get('transform','').startswith('translate(1423 270)'))
    for item in list(parent):
        if item.get('id')=='sample-qr':parent.remove(item)
    entry=ET.SubElement(parent,'{http://www.w3.org/2000/svg}g',{'id':'sample-qr','aria-label':'QR from product reference 11BXK84D76003A'})
    code=deepcopy(matrix)
    code.set('transform','translate(1512 337) scale(5.45 5.45)')
    entry.append(code)
    for s,y,v in [('11BXK84',387,465),('D76003A',405,493)]:
        line=ET.SubElement(entry,'{http://www.w3.org/2000/svg}g',{'transform':f'translate(1512 {v}) scale(1.25 1.27) translate(-1434 {-y})'})
        line.append(deepcopy(samples[s]))
def build(root):
    root=P(root)
    for f,variant in [('Label_07.svg',2),('VHB1_label.svg',3)]:
        tree=ET.parse(root/f); parent=tree.getroot()[1]
        if variant==2:
            unwanted={35,36,*range(48,64)}
        else:unwanted={38,39,40,*range(46,52),56,58,59,62,*range(64,68)}
        if any(node.get('id','').startswith('mark-')for node in parent):
            for x in list(parent):
                if x.get('id','').startswith('mark-'):parent.remove(x)
        else:
            for idx,x in enumerate(list(parent)):
                if idx in unwanted:parent.remove(x)
        # UKCA H005, Wikimedia Commons. Product view only.
        if variant==3:
            for x in list(parent):
                if x.get('aria-label') in ['UK','CA','UKCA']:parent.remove(x)
            parent.append(ET.fromstring('<g id="mark-UKCA" aria-label="UKCA" transform="translate(1275 312) scale(.219) translate(-80 -80)">'+'<path fill-rule="evenodd" fill="#c5c1b8" d="M 80 80 V 230 A 70 70 0 0 0 150 300 H 230 A 70 70 0 0 0 300 230 V 80 H 250 V 230 A 20 20 0 0 1 230 250 H 150 A 20 20 0 0 1 130 230 V 80 Z"/><path fill-rule="evenodd" fill="#c5c1b8" d="M 340 80 V 300 H 390 V 220 L 490 300 H 560 L 420 190 560 80 H 490 L 390 160 V 80 Z"/><path fill-rule="evenodd" fill="#c5c1b8" d="M 300 340 V 390 H 150 A 20 20 0 0 0 130 410 V 490 A 20 20 0 0 0 150 510 H 300 V 560 H 150 A 70 70 0 0 1 80 490 V 410 A 70 70 0 0 1 150 340 Z"/><path fill-rule="evenodd" fill="#c5c1b8" d="M 340 560 V 410 A 70 70 0 0 1 410 340 H 490 A 70 70 0 0 1 560 410 V 560 H 510 V 510 H 390 V 560 Z M 390 460 H 510 V 410 A 20 20 0 0 0 490 390 H 410 A 20 20 0 0 0 390 410 Z"/>'+'</g>'))
        for k,data in symbols.items():parent.append(ET.fromstring(data[variant]))
        if variant==2:serial07(root,parent)
        tree.write(f,encoding='utf-8',xml_declaration=False)
    P('Marks').mkdir(exist_ok=True)
    for k,(ref,box,a,b,paths)in symbols.items():
        x,y,w,h=box
        P('Marks/'+k+'.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x-20} {y-20} {w+40} {h+40}"><title>{k}</title>{paths}</svg>',encoding='utf8')
if __name__=='__main__':build('.')

