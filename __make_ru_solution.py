# -*- coding: utf-8 -*-
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

cwd = Path(r'd:\Projects\dz\1-practical-lesson')
src_candidates = [p for p in cwd.glob('*.docx') if p.name not in {'solution.docx','solution_fixed.docx','solution_ru.docx'}]
if not src_candidates:
    raise SystemExit('source docx not found')
src = max(src_candidates, key=lambda p: p.stat().st_size)
out = cwd / 'solution_ru.docx'

lines = [
    '',
    'РЕШЕНИЕ',
    'Использованные формулы:',
    '1) Доходность на курсовой разнице за 2 года = Текущая цена / Цена 2 года назад - 1.',
    '2) Дивидендная доходность за 2 года = Дивиденд 1 / Цена 2 года назад + Дивиденд 2 / Цена 1 год назад.',
    '3) Полная доходность за 2 года = (Текущая цена + Дивиденд 1 + Дивиденд 2) / Цена 2 года назад - 1.',
    '4) Коэффициент Шарпа = (Полная доходность - Rf) / sigma, где Rf = (1+7,7%) * (1+6%) - 1 = 14,16%.',
    '',
    'Задание 1:',
    '1. Максимизация ожидаемой доходности без учета дивидендов: NVTK, доходность = 109,80%.',
    '2. Максимизация ожидаемой доходности с учетом дивидендов: TATN, полная доходность = 124,80%.',
    '3. Минимизация ожидаемой волатильности: SNGS, sigma = 0,25.',
    '4. Максимизация ожидаемой дивидендной доходности: MTSS, дивидендная доходность за 2 года = 23,16%.',
    '5. Максимизация коэффициента Шарпа: TATN, Sharpe = 2,837.',
    '',
    'Расчет полной доходности и дохода при вложении 100 000 000 руб.:',
    'По критерию 1 (NVTK): полная доходность 114,53%, доход 114 533 911,93 руб.',
    'По критерию 2 (TATN): полная доходность 124,80%, доход 124 799 671,82 руб.',
    'По критерию 3 (SNGS): полная доходность 4,38%, доход 4 384 920,63 руб.',
    'По критерию 4 (MTSS): полная доходность 25,46%, доход 25 457 142,86 руб.',
    'По критерию 5 (TATN): полная доходность 124,80%, доход 124 799 671,82 руб.',
    'Сравнение: доходность рынка за 2 года 18,28%, безрисковая доходность за 2 года 14,16%.',
    '',
    'Высокодивидендная стратегия (отбор по дивидендной доходности 1-го года):',
    'Портфель из 1 акции (ALRS): доходность за 2 года = 18,58%.',
    'Портфель из 2 акций (ALRS, CHMF): доходность за 2 года = 50,10%.',
    'Портфель из 3 акций (ALRS, CHMF, GMKN): доходность за 2 года = 66,06%.',
    'Портфель из 4 акций (ALRS, CHMF, GMKN, GAZP): доходность за 2 года = 77,77%.',
    'Портфель из 5 акций (ALRS, CHMF, GMKN, GAZP, MTSS): доходность за 2 года = 67,31%.',
    'Вывод без ребалансировки: оптимально 4 акции, доходность 77,77%.',
    '',
    'С учетом ребалансировки через 1 год (число акций фиксировано):',
    'n=1: 1-й год [ALRS], 2-й год [MTSS], итоговая доходность = 140,51%.',
    'n=2: 1-й год [ALRS, CHMF], 2-й год [MTSS, GMKN], итоговая доходность = 139,13%.',
    'n=3: 1-й год [ALRS, CHMF, GMKN], 2-й год [MTSS, GMKN, CHMF], итоговая доходность = 113,62%.',
    'n=4: 1-й год [ALRS, CHMF, GMKN, GAZP], 2-й год [MTSS, GMKN, CHMF, GAZP], итоговая доходность = 121,62%.',
    'n=5: 1-й год [ALRS, CHMF, GMKN, GAZP, MTSS], 2-й год [MTSS, GMKN, CHMF, GAZP, TATN], итоговая доходность = 91,13%.',
    'Лучшая стратегия с ребалансировкой: n=1, итоговая доходность 140,51%.'
]

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
ET.register_namespace('w', W)

with zipfile.ZipFile(src, 'r') as zin:
    files = {name: zin.read(name) for name in zin.namelist()}

root = ET.fromstring(files['word/document.xml'])
body = root.find(f'.//{{{W}}}body')
sect = body.find(f'{{{W}}}sectPr')
if sect is not None:
    body.remove(sect)

for text in lines:
    p = ET.Element(f'{{{W}}}p')
    r = ET.SubElement(p, f'{{{W}}}r')
    t = ET.SubElement(r, f'{{{W}}}t')
    t.text = text
    body.append(p)

if sect is not None:
    body.append(sect)

files['word/document.xml'] = ET.tostring(root, encoding='utf-8', xml_declaration=True)

with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zout:
    for name, content in files.items():
        zout.writestr(name, content)

print(out)
