\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{presentation}[2026/11/30 Custom Beamer Class]

% ------------------------------------------------
% Base Beamer class
% ------------------------------------------------

\LoadClass[aspectratio=169,12pt,t]{beamer}

\usetheme{default}

% ------------------------------------------------
% Packages
% ------------------------------------------------

\RequirePackage{tikz}
\usetikzlibrary{arrows.meta, positioning, fit, backgrounds}

\RequirePackage{booktabs}
\RequirePackage{fontspec}
\RequirePackage{stackengine}
\RequirePackage{xcolor}
\RequirePackage{hyperref}
\RequirePackage{setspace}
\RequirePackage{graphicx}

% ------------------------------------------------
% Fonts and spacing
% ------------------------------------------------

\setsansfont{Trebuchet MS}
\renewcommand{\familydefault}{\sfdefault}

\setstretch{1.5}

\AtBeginEnvironment{frame}{\setstretch{1.5}}

\renewcommand{\arraystretch}{1.1}

% ------------------------------------------------
% Beamer colors and fonts
% ------------------------------------------------

\setbeamercolor{enumerate item}{fg=black}
\setbeamercolor{enumerate subitem}{fg=black}
\setbeamercolor{enumerate subsubitem}{fg=black}

\setbeamercolor{frametitle}{fg=green!85!black}
\setbeamercolor{title}{fg=green!85!black}

\setbeamerfont{caption}{size=\footnotesize}
\setbeamerfont{footnote}{size=\scriptsize}
\setbeamerfont{footnote mark}{size=\tiny}

\setbeamerfont{frametitle}{
    size=\Huge,
    series=\bfseries
}

% ------------------------------------------------
% Global list spacing and alignment
% ------------------------------------------------

\setlength{\leftmargini}{1.5em}
\setlength{\leftmarginii}{1.5em}
\setlength{\leftmarginiii}{1.5em}

\setlength{\itemsep}{0pt}
\setlength{\parsep}{0pt}
\setlength{\topsep}{0pt}

\AtBeginEnvironment{enumerate}{
    \setlength{\itemsep}{0pt}
    \setlength{\parsep}{0pt}
    \setlength{\topsep}{0pt}
}

\AtBeginEnvironment{itemize}{
    \setlength{\itemsep}{0pt}
    \setlength{\parsep}{0pt}
    \setlength{\topsep}{0pt}
}

% ------------------------------------------------
% General configuration
% ------------------------------------------------

\setbeamertemplate{navigation symbols}{}

\setbeamersize{
    text margin left=0.85cm,
    text margin right=0.85cm
}

\setbeamertemplate{caption}{\insertcaption}

% ------------------------------------------------
% Course metadata
% ------------------------------------------------

\newcommand{\universitylogo}{university-logo.png}

% ------------------------------------------------
% Custom environments and commands
% ------------------------------------------------

\newenvironment{ruledtabular}[1]
    {\begin{tabular}{#1}\toprule}
    {\bottomrule\end{tabular}}

\newcommand{\tableheader}[1]{%
    #1\\\midrule
}

\newenvironment{invisible-table}
    {%
        \begin{tabular}{@{}l@{ }l@{}}%
    }
    {%
        \end{tabular}%
    }

% ------------------------------------------------
% Frame title
% ------------------------------------------------

\setbeamertemplate{frametitle}{
    \nointerlineskip
    \begin{beamercolorbox}[
        wd=\paperwidth,
        ht=1.25cm,
        dp=0cm,
        leftskip=0.55cm,
        rightskip=2cm
    ]{frametitle}
        \usebeamerfont{frametitle}
        \insertframetitle
    \end{beamercolorbox}
}

% ------------------------------------------------
% Footer: title slide
% ------------------------------------------------

\newcommand{\titlefootline}{
    \leavevmode
    \begin{beamercolorbox}[
        wd=\paperwidth,
        ht=0.5cm,
        dp=0.55cm,
        sep=0pt
    ]{normal text}
        \hbox to \paperwidth{
            % Left box
            \makebox[0.25\paperwidth][l]{%
                \hspace{0.8cm}\insertshortdate
            }
            % Center box
            \makebox[0.5\paperwidth][c]{%
                \course
            }
            % Right box
            \makebox[0.25\paperwidth][r]{%
            	\hspace{0pt}%
            	                \raisebox{-0.15cm}{%
            	                    \includegraphics[width=1.5cm]{university-logo}%
            	                }%
            	                \hspace{0.8cm}%
            }
        }
    \end{beamercolorbox}
}

% ------------------------------------------------
% Footer: content slides
% ------------------------------------------------

\newcommand{\mainfootline}{
    \leavevmode
    \hbox{
        \begin{beamercolorbox}[
            wd=\paperwidth,
            ht=0.5cm,
            dp=0.55cm,
            leftskip=0.8cm,
            rightskip=0.8cm
        ]{normal text}
            \insertshortdate
            \hfill
            \insertframenumber/\inserttotalframenumber
        \end{beamercolorbox}
    }
}

% ------------------------------------------------
% Default footer
% ------------------------------------------------

\setbeamertemplate{footline}{\titlefootline}

% ------------------------------------------------
% Title page
% ------------------------------------------------

\newcommand{\makemytitlepage}{%
    {
        \begin{frame}
            \begin{center}
                {\fontsize{30}{30}\selectfont
                \bfseries
                \usebeamercolor[fg]{title}
                \inserttitle}
            \end{center}

            \vspace{0.67cm}

            \begin{flushleft}
                {\small\insertauthor}
            \end{flushleft}
        \end{frame}
    }
    \setbeamertemplate{footline}{\mainfootline}
}