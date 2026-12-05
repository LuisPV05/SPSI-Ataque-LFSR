Archivo main.tex (lo configuráis el primer día y apenas se vuelve a tocar):

Fragmento de código
\documentclass[12pt, a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[spanish]{babel}
\usepackage{graphicx}

\title{Memoria del Proyecto}
\author{Tu Nombre \and Compañero 1 \and Compañero 2}
\date{\today}

\begin{document}

\maketitle
\tableofcontents
\newpage

% Aquí se van ensamblando los 9 bloques en orden:
\input{bloques/01_introduccion}
\input{bloques/02_estado_arte}
\input{bloques/03_requisitos}
% ... hasta el 09

\end{document}

