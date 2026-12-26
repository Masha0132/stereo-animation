import build_revised_plan as b
import json,html
from pathlib import Path
R=b.ROOT
b.ASSETS=R/'generated_assets'/'varied';b.ASSETS.mkdir(exist_ok=True)
W,G,C=b.WHITE,b.GOLD,b.CORAL

def text(s,x,y,size=36,color=W,anchor='start'):
 return f'<text x="{x}" y="{y}" font-family="Manrope" font-size="{size}" font-weight="700" text-anchor="{anchor}" fill="{color}">{html.escape(s)}</text>'
def line(d,color=G):return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
def icon(k,x,y,scale=1,color=W):return f'<g transform="translate({x} {y}) scale({scale})" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">{b.ICON[k]}</g>'
def rect(x,y,w,h):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="none" stroke="{W}" stroke-width="3"/>'
# Each entry has its own visual explanation and staggered speech-timed drawing.
D={
1:[(0.3,rect(100,20,680,230)+line('M100 78H780')+text('БРАУЗЕР',135,60,34)),(2,icon('web',140,105,1.3)+text('ChatGPT',290,170,54)),(3.8,text('chatgpt.com',290,225,42,G)),(5,line('M275 242H630')+icon('check',665,130,1,G))],
2:[(.5,icon('chat',50,40,2)+text('TELEGRAM-БОТ',280,115,46)),(1.5,text('= ChatGPT',280,190,48)),(2.7,line('M275 166L620 195',C)),(3.5,text('ДРУГОЙ СЕРВИС',280,260,40,G))],
4:[(.4,icon('chat',300,30,2)+text('ПЕРЕПИСКА',480,125,42)),(1.4,icon('person',50,160,1.2)+text('ВЫ',70,300)),(2.5,line('M160 220L295 145m-20 0 20 0-5 20')),(3.3,icon('eye',650,165,1.3,C)+text('ВЛАДЕЛЕЦ БОТА',550,305,32,C)),(4.5,line('M650 210L540 150m5 20-5-20 20 3',C))],
5:[(.5,text('ВАШ ЗАПРОС',100,65,44)+icon('page',110,95,1.8)),(1.4,line('M310 160H500m-20-14 20 14-20 14')),(2.2,icon('eye',550,85,1.6,C)+text('ДОСТУП К ДАННЫМ',450,270,36,C))],
6:[(.5,icon('shield',70,50,2.4)+text('ЗАЩИТА ДАННЫХ',340,110,44)),(1.4,text('ГАРАНТИРОВАНА',340,180,40)),(2.4,line('M335 155L715 185',C)),(3.4,text('ГОТОВЫ ПЕРЕДАТЬ?',340,270,38,G))],
7:[(.5,text('ПОЛЬЗУЯСЬ СЕРВИСОМ',80,65,40)),(1.4,icon('check',70,105,1.3,G)+text('ОТПРАВЛЯЕТЕ ЗАПРОС',210,170,36)),(2.6,icon('eye',70,205,1.3,C)+text('ДАЁТЕ ДОСТУП К ДАННЫМ',210,270,36))],
8:[(.4,icon('person',330,15,1.7)+text('ВЛАДЕЛЕЦ',340,205,36,'#EEB255','middle')),(1.4,line('M335 225V270M150 270H650M150 270V295M650 270V295')),(2.4,text('БОТ',150,330,38,W,'middle')+text('СЕРВИС',650,330,38,W,'middle'))],
9:[(.4,rect(60,15,700,250)+text('ПЕРЕПИСКА В БОТЕ',90,65,36)),(1.2,rect(100,95,440,65)+text('ВАШЕ СООБЩЕНИЕ',125,140,34)),(2.2,icon('eye',590,105,1.4,C)),(3,text('ВЛАДЕЛЕЦ МОЖЕТ ВИДЕТЬ',110,235,34,C))],
10:[(.3,icon('chat',90,60,1.8)+text('ЗАПРОС',90,270,36)),(1.2,line('M280 150H480m-20-15 20 15-20 15')),(2,icon('target',560,60,1.8,G)+text('РЕКЛАМА ПОД ВАС',430,270,36,G))],
11:[(.3,icon('page',100,60,2)+text('ВАШИ ДАННЫЕ',60,285,36)),(1.2,line('M310 150H520m-20-15 20 15-20 15',C)),(2.1,icon('warning',570,50,2,C)+text('УТЕЧКА',585,285,36,C))],
12:[(.3,rect(50,15,750,240)+text('ЧАТ С АГЕНТОМ',85,65,36)),(1.4,icon('key',80,90,1.2)+text('ТОКЕН',210,140,38)),(2.7,text('«СДЕЛАЙ TELEGRAM-БОТА»',90,220,36)),(4,line('M65 95L775 245',C))],
13:[(.4,icon('key',80,75,2,C)+text('ТОКЕН ЗАСВЕЧЕН',300,120,42,C)),(1.4,line('M295 165H700m-20-15 20 15-20 15')),(2.8,icon('refresh',330,190,1.3,G)+text('ЗАМЕНИТЬ СРАЗУ',480,260,36,G))],
14:[(.5,rect(40,15,710,90)+text('ChatGPT: «ЗАМЕНИТЕ ТОКЕН»',65,72,36)),(2,rect(110,140,710,90)+text('Claude: «ПЕРЕВЫПУСТИТЕ КЛЮЧ»',135,197,34)),(4,icon('refresh',50,245,1,G)+text('НАПОМИНАНИЕ ПОВТОРИТСЯ',175,305,34,G))],
15:[(.5,rect(60,10,560,75)+text('«ДАВАЙ ПОТОМ»',100,62,40)),(2,rect(220,130,610,80)+text('«КОГДА ЗАМЕНИШЬ ТОКЕН?»',245,185,34)),(4,line('M500 94V120m-8-8 8 8 8-8')),(6,rect(110,250,680,80)+text('«ПЕРЕВЫПУСТИ ТОКЕН»',150,305,38,G)),(8,line('M500 220V240m-8-8 8 8 8-8'))],
16:[(.4,icon('shield',70,30,2.4,G)),(1.5,text('СЕКРЕТЫ',340,100,50)),(3,text('В ЛОКАЛЬНОМ ФАЙЛЕ',340,180,36,G)),(4.8,text('АГЕНТ СОЗДАЁТ .env',340,260,36))],
17:[(.4,rect(40,10,330,310)+text('.env',100,75,54,G)+line('M70 95H340')),(1.6,text('TOKEN=••••••',70,150,34)+icon('key',140,185,1.3)),(3.7,text('1. ОТКРОЙТЕ ФАЙЛ',420,90,34)),(5,text('2. ВСТАВЬТЕ ТОКЕН',420,170,34)),(7,text('3. СОХРАНИТЕ',420,250,34)+icon('check',750,220,.8,G))],
18:[(.4,text('ВАШ ВЫБОР',440,55,44,W,'middle')),(1.3,line('M440 80V110M180 110H690M180 110V170M690 110V170')),(2.2,icon('eye',120,180,1.4,C)+text('ПОКАЗАТЬ',90,330,36,C)),(3.3,icon('shield',630,180,1.4,G)+text('НЕ ПОКАЗЫВАТЬ',520,330,36,G))],
19:[(.4,icon('folder',340,0,1.5)+text('ПРОЕКТ',520,90,42)),(1.8,line('M440 135V175M160 175H710M160 175V210M710 175V210')),(3,icon('web',80,210,1.1)+text('ОНЛАЙН',200,275,36)),(4.6,icon('key',570,210,1.1,G)+text('ЛОКАЛЬНО',690,275,34,G))],
20:[(.3,text('ОСТАВЬТЕ ЛОКАЛЬНО',60,40,42,G)),(1.2,line('M70 85V145M70 85l30 15-30 15')+text('ПЕРСОНАЛЬНЫЕ ДАННЫЕ',140,130,36)),(3,line('M70 175V235M70 175l30 15-30 15')+text('КЛЮЧИ И ДОСТУПЫ',140,220,36)),(5,icon('shield',80,245,.9,G)+text('НЕ ПУБЛИКУЙТЕ СЕКРЕТЫ',210,305,34,G))]
}
plan=b.plan
for i,s in enumerate(plan['scenes'],1):
 if i not in D:continue
 s['elements']=[s['elements'][0],s['elements'][-1]]
 for j,(delay,body) in enumerate(D[i]):
  asset=b.svg(f's{i}-part{j}',880,350,body).replace('generated_assets/revised/','generated_assets/varied/')
  e=b.el(f'varied-{i}-{j}',s['start_seconds']+delay,s['end_seconds'],60,135,880,350,asset,['draw-on','fade-in','slide-up'][j%3])
  s['elements'].append(e)
 s['elements'][-len(D[i])-1]['placement']['y']=505/720
plan['project']['id']='ai-safety-varied'
(R/'animation-plan-varied.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2))
print('Varied scenes',len(D),'elements',sum(len(s['elements']) for s in plan['scenes']))
