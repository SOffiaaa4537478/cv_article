import re
from pathlib import Path

p = Path(r"C:\Users\Hp\cv_article\cv_article\article.tex")
s = p.read_text(encoding="utf-8")

# Бэкап
Path(str(p) + ".bak3").write_text(s, encoding="utf-8")

# 1. Убираем сломанную строку usepackageetoolbox и etoolbox
s = re.sub(r'(?m)^\s*usepackageetoolbox\s*$', '', s)
s = re.sub(r'(?m)^\s*\\usepackage\{etoolbox\}\s*$', '', s)

# 2. Убираем старые попытки переименовать refname/bibname и patchcmd
s = re.sub(r'(?m)^\s*\\providecommand\{\\refname\}.*$', '', s)
s = re.sub(r'(?m)^\s*\\renewcommand\{\\refname\}.*$', '', s)
s = re.sub(r'(?m)^\s*\\providecommand\{\\bibname\}.*$', '', s)
s = re.sub(r'(?m)^\s*\\renewcommand\{\\bibname\}.*$', '', s)
s = re.sub(r'\\AtBeginDocument\{[\s\S]*?\n\}\s*\n', '', s)
s = re.sub(r'\\makeatletter[\s\S]*?\\makeatother\s*\n', '', s)

# 3. Добавляем tabularx в преамбулу (если нет)
if r'\usepackage{tabularx}' not in s:
    s = s.replace(r'\usepackage{amsmath}', r'\usepackage{amsmath}' + '\n' + r'\usepackage{tabularx}')

# 4. Гарантированно переопределяем окружение thebibliography с заголовком ЛИТЕРАТУРА
bib_env = r'''
\makeatletter
\renewenvironment{thebibliography}[1]
 {\section*{ЛИТЕРАТУРА}%
  \list{\@biblabel{\@arabic\c@enumiv}}%
       {\settowidth\labelwidth{\@biblabel{#1}}%
        \leftmargin\labelwidth
        \advance\leftmargin\labelsep
        \@openbib@code
        \usecounter{enumiv}%
        \let\p@enumiv\@empty
        \renewcommand\theenumiv{\@arabic\c@enumiv}}%
  \sloppy
  \clubpenalty4000
  \@clubpenalty \clubpenalty
  \widowpenalty4000%
  \sfcode`\.\@m}
 {\def\@noitemerr
   {\@latex@warning{Empty `thebibliography' environment}}%
  \endlist}
\makeatother
'''
if r'\renewenvironment{thebibliography}' not in s:
    s = s.replace(r'\begin{document}', bib_env + '\n' + r'\begin{document}', 1)

# 5. Заменяем все 5 таблиц на tabularx без resizebox
tables = {
"tab:features": r"""\begin{table}[H]
\caption{Признаки, их определение и назначение}
\label{tab:features}
\centering
\footnotesize
\begin{tabularx}{\columnwidth}{>{\raggedright\arraybackslash}p{0.26\columnwidth} >{\raggedright\arraybackslash}X >{\raggedright\arraybackslash}p{0.26\columnwidth}}
\toprule
\textbf{Признак} & \textbf{Определение} & \textbf{Назначение} \\
\midrule
Неподвижность & $R_x<\tau_x$ и $R_y<\tau_y$ в окне $W$ & Отсев переносимых предметов \\
Пространственная близость & $d_t<\tau_d$ либо расстояние на плоскости пола после калибровки & Оценка связи человека и предмета \\
Отсутствие человека & $T_{\text{abs}}>\tau_{\text{abs}}$ & Фиксация ухода вероятного владельца \\
Устойчивое наблюдение & $T_{\text{obs}}>\tau_{\text{obs}}$ & Защита от кратковременных детекций \\
Сигнал тревоги & Совместное выполнение условий в течение $T_{\text{alarm}}$ & Формирование предупреждения оператору \\
\bottomrule
\end{tabularx}
\end{table}""",

"tab:pilot": r"""\begin{table}[H]
\caption{Показатели пилотного эксперимента и их значение}
\label{tab:pilot}
\centering
\scriptsize
\begin{tabularx}{\columnwidth}{>{\raggedright\arraybackslash}p{0.36\columnwidth} >{\raggedright\arraybackslash}p{0.28\columnwidth} >{\raggedright\arraybackslash}X}
\toprule
\textbf{Показатель} & \textbf{Полученное значение} & \textbf{Интерпретация} \\
\midrule
Длительность & $\approx$50,1~с & Длительность видеозаписи \\
Число кадров & 1504 & Полный обработанный поток \\
Частота кадров & 30~кадр/с & Параметр исходного видео \\
Уникальные идентификаторы треков в одном запуске & 7 & Число идентификаторов, не число физических объектов \\
Трек человека с идентификатором 4 & кадры 76--275 (200 наблюдений) & Наблюдавшийся трек человека \\
Трек предмета с идентификатором 6 & длительный трек до кадра 1503 & Метка менялась между сумкой и рюкзаком \\
Размах X после 10~с & 15,97 пикселя & Координатная стабильность трека \\
Размах Y после 10~с & 6,94 пикселя & Координатная стабильность трека \\
Сигнал «потенциально бесхозный» & Сформирован при сохранении неподвижности и отсутствии трека человека & Срабатывание событийной логики \\
Среднее расстояние нижних центральных точек & 328,9 пикселя на общих кадрах & Пиксельная оценка, не метры \\
Медиана расстояния нижних центральных точек & 309,8 пикселя & Пиксельная оценка, не метры \\
\bottomrule
\end{tabularx}
\end{table}""",

"tab:metrics": r"""\begin{table}[H]
\caption{Метрики, их назначение и требуемые данные}
\label{tab:metrics}
\centering
\scriptsize
\begin{tabularx}{\columnwidth}{>{\raggedright\arraybackslash}p{0.22\columnwidth} >{\raggedright\arraybackslash}X >{\raggedright\arraybackslash}p{0.26\columnwidth} >{\raggedright\arraybackslash}p{0.17\columnwidth}}
\toprule
\textbf{Метрика} & \textbf{Что оценивает} & \textbf{Требуемые данные} & \textbf{Результат} \\
\midrule
Точность & Долю верных тревог среди всех тревог & Разметка событий и предсказания & Не рассчитана \\
Полнота & Долю найденных событий среди всех истинных событий & Разметка событий и предсказания & Не рассчитана \\
F1-мера & Гармоническое среднее точности и полноты & Точность и полнота & Не рассчитана \\
Перекрытие рамок (IoU) & Перекрытие предсказанной и эталонной рамок & Рамочная разметка & Не рассчитана \\
MOTA и IDF1 & Качество многокадрового сопровождения & Разметка траекторий & Не рассчитаны \\
Время обнаружения & Задержку от момента, определённого эталоном, до тревоги & Временные метки событий & Не рассчитано \\
\bottomrule
\end{tabularx}
\end{table}""",

"tab:external": r"""\begin{table}[H]
\caption{Наборы данных и предлагаемый протокол внешней проверки}
\label{tab:external}
\centering
\scriptsize
\begin{tabularx}{\columnwidth}{>{\raggedright\arraybackslash}p{0.22\columnwidth} >{\raggedright\arraybackslash}X >{\raggedright\arraybackslash}p{0.24\columnwidth}}
\toprule
\textbf{Набор данных} & \textbf{Предлагаемый протокол} & \textbf{Статус} \\
\midrule
PETS 2006 & Обработка выбранных последовательностей; сопоставление событий с эталонной разметкой; анализ сценариев с оставленным и неоставленным багажом & Запланирован \\
AVSS & Фиксация выбранных видеопоследовательностей и разметки; запуск того же конвейера; расчёт метрик & Запланирован \\
Собственное видео & YOLO и ByteTrack; анализ траекторий и неподвижности & Пилотная обработка выполнена \\
\bottomrule
\end{tabularx}
\end{table}""",

"tab:plan": r"""\begin{table}[H]
\caption{План проведения полного эксперимента}
\label{tab:plan}
\centering
\scriptsize
\begin{tabularx}{\columnwidth}{>{\raggedright\arraybackslash}p{0.28\columnwidth} >{\raggedright\arraybackslash}X >{\raggedright\arraybackslash}p{0.26\columnwidth}}
\toprule
\textbf{Этап} & \textbf{Действия} & \textbf{Фиксируемые параметры} \\
\midrule
1. Подготовка данных & Скачать и проверить лицензии/структуру наборов; выбрать последовательности; изучить разметку & Версия набора, камеры, частота кадров, разрешение, список сцен \\
2. Настройка & Зафиксировать версию модели, веса, порог уверенности, ByteTrack и параметры событийной логики & Версии ПО, порог уверенности, пороги, окно $W$ \\
3. Разделение & Не подбирать пороги на тестовых сценах; выделить отдельные сцены для настройки & Состав обучающей, валидационной и тестовой выборок \\
4. Запуск & Обработать все выбранные последовательности без ручного выбора удачных фрагментов & Время обработки, ошибки, пропуски \\
5. Сопоставление & Сопоставить тревоги и треки с эталонной разметкой по заранее заданным правилам & TP, FP, FN, IoU, переключения идентификаторов \\
6. Анализ & Рассчитать метрики, доверительные интервалы при достаточном числе сцен, разобрать ошибки & Точность, полнота, F1-мера, MOTA и IDF1, задержка \\
7. Воспроизводимость & Сохранить конфигурации, логи и версии файлов & Хеши данных/моделей, зерно генератора, конфиги \\
\bottomrule
\end{tabularx}
\end{table}"""
}

for label, tex_table in tables.items():
    pat = re.compile(r'\\begin\{table\}(?:\[[^\]]*\])?[\s\S]*?\\label\{' + re.escape(label) + r'\}[\s\S]*?\\end\{table\}')
    s, n = pat.subn(lambda m: tex_table, s)
    print(label, "replaced:", n)

# 6. Мелкие правки текста/таблиц
s = s.replace("Пространственная связь", "Пространственная близость")
s = s.replace("$\\tau_d$ либо расстояние на плоскости пола после калибровки", "$d_t<\\tau_d$ либо расстояние на плоскости пола после калибровки")
s = s.replace("Трек человека идентификатором 4", "Трек человека с идентификатором 4")
s = s.replace("Трек предмета идентификатором 6", "Трек предмета с идентификатором 6")
s = s.replace("с кадры 76", "кадры 76")
s = s.replace("с длительный трек", "длительный трек")
s = s.replace("Перекрытие предсказаний и эталонной рамок", "Перекрытие предсказанной и эталонной рамок")
s = s.replace("Не рассчитанаНе рассчитана", "Не рассчитана")
s = s.replace("ТР, FP, FN", "TP, FP, FN")

p.write_text(s, encoding="utf-8")
print("OK, сохранено:", p)