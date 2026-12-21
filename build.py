#!/usr/bin/env python3
from pathlib import Path
import html,json,re,shutil,sys
ROOT=Path(__file__).resolve().parent
S=ROOT/'src'
O=ROOT/'docs'
E=lambda v:html.escape(v,quote=True)
data=json.loads((S/'catalog.json').read_text())
categories=dict(data['categories'])
items=[i for i in data['items'] if i.get('approved') is True]
slugs=set()
for i in items:
 s=i['slug'];assert re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*',s) and s not in slugs,s
 slugs.add(s);assert i['categories'] and all(k in categories for k in i['categories'])
 assert i['steps'] and all(x['blocks'] for x in i['steps'])
 for dir_,name in [('assets',i['cover']),('files',i['pdf'])]:
  assert Path(name).name==name and (S/dir_/name).is_file()
 assert (S/'files'/i['pdf']).read_bytes().startswith(b'%PDF')
assert items
O.mkdir(exist_ok=True)
for path in ('assets','files','praktiki'):
 target=O/path
 if target.exists():shutil.rmtree(target)
 target.mkdir()
for name in ['vera.webp','montserrat-400.woff','montserrat-700.woff','OFL-Montserrat.txt',*[i['cover'] for i in items]]:
 shutil.copyfile(S/'assets'/name,O/'assets'/name)
for i in items:
 for j in i['steps']:
  name=j.get('art')
  if name:
   assert Path(name).name==name and (S/'assets'/name).is_file()
   shutil.copyfile(S/'assets'/name,O/'assets'/name)
for i in items:
 for j in i['steps']:
  name=j.get('art')
  if name:
   assert Path(name).name==name and (S/'assets'/name).is_file()
   shutil.copyfile(S/'assets'/name,O/'assets'/name)
for i in items:shutil.copyfile(S/'files'/i['pdf'],O/'files'/i['pdf'])
shutil.copyfile(S/'site.css',O/'site.css')
(O/'.nojekyll').write_text('')
SITE='Библиотека магических практик Веры Николаевны'
DESCRIPTION='Авторские памятки Веры Николаевны: ритуалы для дома, любви и новогодних дней. Читайте онлайн или сохраняйте PDF.'
def link(i,root=''):return f"{root}praktiki/{i['slug']}/"
def block(tag,body):
 assert tag in ('p','q')
 return f'<p>{E(body)}</p>' if tag=='p' else f'<blockquote class="spell"><p class="label">Слова практики</p>{E(body)}</blockquote>'
def card(i):
 return f'<article class="card"><img src="assets/{i["cover"]}" width="640" height="410" alt="" loading="lazy" decoding="async"><div class="card-body"><div class="label">{E(categories[i["categories"][0]])}</div><h3>{E(i["title"])}</h3><p>{E(i["summary"])}</p><a href="{link(i)}">Читать · PDF <span aria-hidden="true">→</span></a></div></article>'
def contacts():
 return '<p>По вопросам индивидуальной работы напишите Вере. WhatsApp, Telegram и MAX: <a href="tel:+79047747966" data-event="contact-phone">+7 904 774-79-66</a>.</p><div class="contact-actions"><a class="button" href="https://wa.me/79047747966" rel="noreferrer" data-event="contact-whatsapp">WhatsApp</a><a class="button secondary" href="https://www.instagram.com/vera.magia/" rel="noreferrer" data-event="contact-instagram">Директ · @vera.magia</a></div>'
def html_page(root,title,desc,content):
 return f'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="referrer" content="strict-origin-when-cross-origin">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><meta name="theme-color" content="#1d1125"><link rel="stylesheet" href="{root}site.css"></head><body>
<a class="skip" href="#main">К содержанию</a><header class="head"><div class="wrap head-row"><a href="{root or './'}" class="brand"><span class="mark" aria-hidden="true">✦</span>Вера Николаевна</a><nav aria-label="Главное меню"><a href="{root}#library">Практики</a><a href="{root}#contacts">Контакты</a></nav></div></header>
<main id="main">{content}</main><footer class="footer"><div class="wrap"><strong>Вера Николаевна · @vera.magia</strong><p>Практики носят символический характер. Результат не гарантирован.</p><a href="{root}privacy/">Конфиденциальность</a></div></footer></body></html>'''
def index():
 filters=''.join(f'<li><a href="#cat-{k}">{E(n)}</a></li>' for k,n in categories.items())
 groups=[]
 for k,n in categories.items():
  visible=[i for i in items if k in i['categories']]
  links=''.join(f'<li><a href="{link(i)}">{E(i["title"])}</a></li>' for i in visible)
  links=f'<ul>{links}</ul>' if visible else '<p>Пока нет опубликованных материалов.</p>'
  groups.append(f'<section class="category" id="cat-{k}"><h3>{E(n)}</h3>{links}</section>')
 return f'''
<div class="wrap hero"><div><p class="label">Авторская библиотека · @vera.magia</p><h1>Библиотека магических практик</h1><p>Ритуалы, заговоры и памятки Веры Николаевны. Здесь их можно прочитать и сохранить на телефон.</p><a class="button" href="#library">Выбрать практику <span aria-hidden="true">&nbsp;↓</span></a></div><div class="portrait"><img src="assets/vera.webp" width="640" height="720" alt="Вера Николаевна в зимнем мультяшном образе" fetchpriority="high"></div></div>
<section class="section" id="library"><div class="wrap"><p class="label">Коллекция материалов</p><h2>Практики и памятки</h2><ul class="filters" aria-label="Разделы библиотеки">{filters}</ul><div class="grid">{''.join(map(card,items))}</div><div class="catalog">{''.join(groups)}</div></div></section>
<div class="section"><div class="wrap about-grid"><section id="about"><p class="label">Об авторе</p><h2>Вера Николаевна</h2><p>Автор практик и материалов этой библиотеки. В @vera.magia Вера делится раскладами, ритуалами и картами дня.</p></section><section id="contacts"><p class="label">Связаться с Верой</p><h2>Контакты</h2>{contacts()}</section></div></div>'''
(O/'index.html').write_text(html_page('',SITE,DESCRIPTION,index()),encoding='utf-8')
for i in items:
 root='../../'
 steps=[]
 for j in i['steps']:
  when=f'<p class="label when">{E(j["when"])}</p>' if 'when' in j else ''
  art=f'<figure><img src="../../assets/{E(j["art"])}" width="960" height="346" alt="" loading="lazy"></figure>' if 'art' in j else ''
  steps.append(f'<li>{when}<h2>{E(j["title"])}</h2>{art}<div class="step-copy">{"".join(block(*c) for c in j["blocks"])}</div></li>')
 size=(S/'files'/i['pdf']).stat().st_size/1024/1024
 size=f'{size:.1f} МБ' if size>=1 else f'{round(size*1024)} КБ'
 note=f'<p class="fine">{E(i["pdf_note"])}</p>' if 'pdf_note' in i else ''
 content=f'''<article class="article"><div class="article-top"><a href="../../#library">← Все практики</a><p class="label">{E(categories[i["categories"][0]])} · Вера Николаевна</p><h1>{E(i["title"])}</h1><p>{E(i["summary"])}</p><a class="button" href="../../files/{i['pdf']}" download="">{'Скачать PDF · '+size}</a>{note}</div><figure><img src="../../assets/{i['cover']}" width="640" height="410" alt="Тематическая обложка материала"></figure><ol class="steps">{''.join(steps)}</ol><p class="symbolic">Практики носят символический характер. Результат не гарантирован.</p><section class="article-contact"><p class="label">С теплом, ваша Вера</p><h2>Вера Николаевна</h2>{contacts()}<p class="fine">Выбирайте карту дня в сторис @vera.magia.</p></section></article>'''
 dest=O/link(i);dest.mkdir(parents=True,exist_ok=True)
 (dest/'index.html').write_text(html_page(root,f'{i["title"]} · Вера Николаевна',i['summary'],content),encoding='utf-8')
(O/'privacy').mkdir(exist_ok=True)
(O/'privacy'/'index.html').write_text(html_page('../','Конфиденциальность · Вера Николаевна','Как сайт обрабатывает данные','''<article class="article section"><h1>Конфиденциальность</h1><p>На сайте нет регистрации, форм и рекламных счётчиков. В этой версии аналитика не включена и сайт не устанавливает cookies собственной аналитики.</p><p>Хостинг может технически обрабатывать запросы по своим правилам. Когда вы переходите в WhatsApp или Instagram, действуют правила соответствующего сервиса.</p><p>Для вопросов об этой библиотеке: <a href="../#contacts">контакты Веры</a>.</p></article>'''),encoding='utf-8')
print(f'{len(items)} практики, {len(categories)} разделов')
