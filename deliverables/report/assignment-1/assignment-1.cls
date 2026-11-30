\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{assignment-1}[2026/11/22 Custom Report Class]

% ------------------------------------------------
% Base class
% ------------------------------------------------
\LoadClass[a4paper]{scrreprt}

\makeatletter
\DeclareOldFontCommand{\sc}{\normalfont\scshape}{\@nomath\sc}
\makeatother

% List

\RequirePackage{enumitem}

% Plot

\usepackage{pgfplots}

% Authors

\newcommand{\authorinfo}[2]{%
    \begin{tabular}[c]{@{}c@{}}
        #1\\
        \small{\href{mailto:#2}{#2}}
    \end{tabular}%
}

% ------------------------------------------------
% List formatting
% ------------------------------------------------
\setlist[itemize]{
    leftmargin=3em,
    itemsep=0.5em,
    topsep=0.3em,
    parsep=0pt
}

% ------------------------------------------------
% Encoding and page layout
% ------------------------------------------------
\RequirePackage[T1]{fontenc}
\RequirePackage[a4paper, margin=2.5cm]{geometry}
\RequirePackage{graphicx}
\RequirePackage[hyperfootnotes=false,hidelinks]{hyperref}
\RequirePackage{float}
\RequirePackage[hang,flushmargin]{footmisc}
\RequirePackage{csquotes}
\RequirePackage{xspace}
\RequirePackage{appendix}
\RequirePackage{threeparttable}

% ------------------------------------------------
% Footnotes
% ------------------------------------------------
\RequirePackage{chngcntr}
\counterwithout{footnote}{chapter}

% ------------------------------------------------
% Typography and formatting
% ------------------------------------------------
%\RequirePackage{setspace}
%\onehalfspacing

\setkomafont{chapter}{\Large\bfseries}
\setkomafont{section}{\large\bfseries}

\setkomafont{publishers}{\normalsize}
\setkomafont{author}{\normalsize}
\setkomafont{date}{\normalsize}

% ------------------------------------------------
% Chapter formatting
% ------------------------------------------------
\RedeclareSectionCommand[beforeskip=0pt]{chapter}

% ------------------------------------------------
% Page headers and footers
% ------------------------------------------------
\RequirePackage[automark]{scrlayer-scrpage}

\clearpairofpagestyles
\setlength{\footskip}{30pt}
\cfoot{\pagemark}
\pagestyle{scrheadings}
% Page numbers on chapter openings as well
\renewcommand*{\chapterpagestyle}{scrheadings}

% ------------------------------------------------
% Boxes
% ------------------------------------------------
\setlength{\fboxsep}{2pt}
\setlength{\fboxrule}{0.5pt}

% ------------------------------------------------
% Code formatting
% ------------------------------------------------
\RequirePackage{listings}
\RequirePackage{xcolor}

\lstset{
    basicstyle=\ttfamily\small,
    breaklines=true
}

\newcommand{\code}[1]{\texttt{#1}}

% ------------------------------------------------
% Dummy text (optional)
% ------------------------------------------------
\RequirePackage{blindtext}
\RequirePackage{lipsum}

\endinput
