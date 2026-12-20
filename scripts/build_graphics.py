"""Original vector illustrations for the academic profile; no measured data."""
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]/'assets/graphics'
OUT.mkdir(exist_ok=True)
INK='#203d55';BLUE='#3779a5';TEAL='#31847e';GOLD='#c39342'
def save(name,body,bg='#eff5f8',view='0 0 480 300'):
 (OUT/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}"><rect width="480" height="300" rx="12" fill="{bg}"/><g stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>\n')
def line(x1,y1,x2,y2,color=INK,w=2,dash=''):
 return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{color}" stroke-width="{w}" fill="none"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>'
def rect(x,y,w,h,color='white',stroke='#bed0dc',rx=5):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{color}" stroke="{stroke}" stroke-width="1.5"/>'
def circle(x,y,r,color,stroke='none'):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" stroke="{stroke}" stroke-width="2"/>'
# A research constellation: spatial grouping, not a quantitative network plot.
b=''.join(line(*p,color='#b6cbd8',w=1.4) for p in [(71,82,234,140),(120,216,234,140),(365,73,234,140),(387,213,234,140),(79,82,120,216),(365,73,387,213)])
b+=circle(234,140,55,'#fff','#9bb9cb')+circle(234,140,37,'#e0eff2')
for row in range(3):
 for col in range(3):b+=rect(212+col*17,118+row*17,10,10,[BLUE,TEAL,GOLD][(row+col)%3], 'none',2)
for x,y in [(71,82),(120,216),(365,73),(387,213)]:
 b+=circle(x,y,29,'white','#bdcfd8')
 for dx,dy,r,c in [(-9,0,5,BLUE),(7,-7,4,TEAL),(7,9,5,GOLD)]:b+=circle(x+dx,y+dy,r,c)
b+=line(65,277,415,277,'#bdcfd8',1)+circle(65,277,3,TEAL)+circle(415,277,3,BLUE)
save('research-atlas.svg',b,'#203d55')
# Federated learning: local collections connected to an aggregate representation.
b=''
for x,y in [(45,48),(185,30),(355,51),(45,203),(205,225),(355,203)]:
 b+=line(x+31,y+22,240,151,'#aac4cf',2,'5 7')
 b+=rect(x,y,65,44,'#fff')
 for j in range(3):b+=line(x+14,y+13+j*9,x+50,y+13+j*9,[BLUE,TEAL,GOLD][j],3)
b+=rect(190,108,100,83,'#fff','#6c9fb6',10)
for i in range(3):
 for j in range(3):b+=rect(211+i*21,124+j*17,13,10,[BLUE,TEAL,GOLD][(i+j)%3],'none',2)
save('federated.svg',b)
# Computer vision: image structure and feature representations.
b=rect(33,45,258,206,'#fff')+rect(47,59,230,176,'#dbeaf0','none',2)+circle(92,98,18,'#dfbd75')
b+='<path d="M48 220 111 146 157 187 208 117 277 215v20H48Z" fill="#9cbfbb"/><path d="m48 224 63-49 48 34 53-61 65 64v23H48Z" fill="#68979b"/>'
b+=f'<rect x="177" y="103" width="68" height="107" rx="2" fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="5 4"/>'
b+=line(292,145,327,145,'#98b5c9',2)
for x,y in [(334,70),(369,103),(334,151),(369,184)]:
 b+=rect(x,y,57,49,'#fff')
 for i in range(3):
  for j in range(3):b+=rect(x+8+i*14,y+8+j*11,9,7,['#bed3de','#6c9eae','#d1e2e3'][(i+j)%3],'none',1)
save('vision.svg',b,'#f0f4ed')
# Distributed computation: decomposition, independent workers, recombination.
b=rect(30,117,69,65,'#fff')
for i in range(4):b+=line(44,132+i*11,83,132+i*11,[BLUE,TEAL,GOLD,BLUE][i],3)
for y in [48,126,204]:
 b+=f'<path d="M99 150H143V{y+22}H187" fill="none" stroke="#8caaba" stroke-width="2"/>'
 b+=rect(187,y,97,45,'#fff')+circle(203,y+14,3,TEAL)+line(219,y+14,268,y+14,BLUE,3)+line(203,y+29,268,y+29,'#b8d0d6',3)
 b+=f'<path d="M284 {y+22}H332V150H370" fill="none" stroke="#8caaba" stroke-width="2"/>'
b+=rect(370,112,75,76,'#e4f0eb','#7aaba6',7)+circle(407,150,18,'#fff',TEAL)
save('distributed.svg',b)
# Teaching and resource families have different compositions.
b=rect(82,40,247,214,'#fff')+rect(107,67,118,12,BLUE,'none',2)
for y in [104,147,190]:b+=circle(118,y+8,8,'#dbeae5')+line(141,y,290,y,'#b1c9d3',3)+line(141,y+15,262,y+15,'#d0dde3',3)
b+=rect(285,135,118,119,'#fffaf0','#d9c399',7)+rect(303,155,66,9,GOLD,'none',2)
for y in [184,205,226]:b+=rect(303,y,12,12,'none','#c39342',2)+line(325,y+6,383,y+6,'#c5cfd6',2)
save('teaching.svg',b,'#edf4ef')
b=''
for row in range(3):
 for col in range(4):
  x=52+col*79;y=47+row*69;b+=rect(x,y,66,52,'#fff')
  b+=circle(x+18,y+19,5,[BLUE,TEAL,GOLD][(row+col)%3])+line(x+30,y+19,x+53,y+19,'#adc5d3',2)+line(x+12,y+36,x+53,y+36,'#cbdbe3',2)
save('labs.svg',b)
b=rect(43,40,393,222,'#fff')+line(43,73,436,73,'#c2d4de',1.5)
for x,c in [(59,GOLD),(73,TEAL),(87,BLUE)]:b+=circle(x,57,3,c)
b+=rect(61,92,93,148,'#dfebf1','none',4)+rect(171,92,246,53,'#e6eeed','none',4)
for x,w,c in [(172,114,'#f6eddc'),(301,116,'#e0eaf3')]:b+=rect(x,160,w,80,c,'none',4)
b+=f'<path d="m206 185-15 15 15 15m57-30 15 15-15 15m-24-36-10 42" stroke="{BLUE}" stroke-width="3" fill="none"/>'
save('web.svg',b)
b=rect(32,98,100,105,'#fff')+rect(345,98,100,105,'#fff')
for y in [122,143,164,185]:b+=line(49,y,114,y,'#adc6d2',3)
b+=line(132,151,190,151,'#94aebf',2)+line(286,151,345,151,'#94aebf',2)+rect(190,85,96,132,'#e2efeb','#8bada7',9)
for x,y,c in [(213,111,BLUE),(239,137,TEAL),(213,163,GOLD),(239,189,BLUE)]:b+=rect(x,y,20,12,c,'none',3)
for x,y in [(367,124),(393,148),(367,172)]:b+=circle(x,y,6,GOLD)+line(x+13,y,x+37,y,'#9eb9c4',3)
save('agent.svg',b,'#f2f2f8')
# Mathematical and AI learning examples: schematic, without measured scores.
b=line(76,247,426,247,'#8ea9ba',2)+line(76,247,76,37,'#8ea9ba',2)
for x in range(126,427,50):b+=line(x,43,x,246,'#d3e0e7',1)
for y in range(47,247,40):b+=line(76,y,426,y,'#d3e0e7',1)
b+='<path d="M91 223Q221 225 381 53" stroke="#3779a5" stroke-width="4" fill="none"/><path d="M91 69Q214 218 408 223" stroke="#31847e" stroke-width="4" fill="none"/>'
b+=circle(238,167,6,GOLD)
save('math-lab.svg',b)
b=''
nodes=[[(80,75),(80,150),(80,225)],[(206,48),(206,116),(206,184),(206,252)],[(332,93),(332,207)],[(418,150)]]
for left,right in zip(nodes,nodes[1:]):
 for p in left:
  for q in right:b+=line(*p,*q,'#b8cdd9',1.4)
for layer,n in enumerate(nodes):
 for x,y in n:b+=circle(x,y,14,[BLUE,TEAL,GOLD,INK][layer], '#fff')
save('ai-lab.svg',b,'#edf3f8')
# Project-specific themes.
b='<path d="M0 75 104 42 211 78 310 43 480 87V300H0Z" fill="#e3ede6"/><path d="M0 197 113 144 246 201 360 143 480 177V300H0Z" fill="#c5d9d0"/><path d="M235 0C368 89 119 110 246 167S132 250 238 300" stroke="#71abc0" stroke-width="31" fill="none"/>'
for x,y in [(103,109),(333,120),(144,231)]:b+=circle(x,y,13,'#fff','#3779a5')+circle(x,y,4,TEAL)
save('water.svg',b,'#f1f6f8')
b='<path d="M0 264 125 132 248 267 358 157 480 270V300H0Z" fill="#a8c5c0"/><path d="M111 108a37 37 0 0 1 55-38 44 44 0 0 1 79 15 34 34 0 1 1 15 66H120a23 23 0 0 1-9-43" fill="white" stroke="#93b1c6" stroke-width="2"/>'
for x,y in [(130,174),(171,191),(214,175),(257,194)]:b+=line(x,y,x-7,y+21,BLUE,3)
save('rain.svg',b)
b=''
for i,(x,y) in enumerate([(65,60),(195,60),(325,60),(65,189),(195,189),(325,189)]):
 if i<5:b+=line(x+40,y+22,235 if i%2==0 else 365,151,'#a4bdcc',2)
 b+=rect(x,y,88,46,'#fff')+circle(x+15,y+15,4,TEAL)+line(x+28,y+15,x+70,y+15,BLUE,3)+line(x+15,y+31,x+70,y+31,'#c3d7df',2)
save('networks.svg',b)
b=''
for p,q in [((73,150),(203,80)),((73,150),(203,220)),((203,80),(335,80)),((203,220),(335,220)),((335,80),(414,150)),((335,220),(414,150))]:b+=line(*p,*q,'#9ab6c6',2)
for i,(x,y) in enumerate([(73,150),(203,80),(203,220),(335,80),(335,220),(414,150)]):b+=rect(x-23,y-19,46,38,['#dbeaf1','#e4eee8','#f5e9d3'][i%3],'#a9bfca',7)
save('workflow.svg',b)
b=rect(70,51,129,203,'#fff')
for y in [80,112,144,176,208]:b+=circle(92,y,6,TEAL)+line(108,y,177,y,BLUE,3)
for x,y,c in [(289,115,BLUE),(370,151,TEAL),(286,212,GOLD)]:b+=circle(x,y-15,13,c)+f'<path d="M{x-20} {y+26}v-14a20 20 0 0 1 40 0v14" fill="none" stroke="{c}" stroke-width="5"/>'
save('education.svg',b,'#f3f4ee')
print('Built',len(list(OUT.glob('*.svg'))),'original SVG illustrations.')
