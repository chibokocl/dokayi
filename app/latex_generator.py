"""
IRDP Dissertation Format Converter - LaTeX Generator
Converts Word documents to LaTeX following IRDP dissertation guidelines
"""

import os
import re
from typing import Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime
from docx import Document


@dataclass
class DissertationMetadata:
    """Store dissertation metadata"""
    title: str = ""
    author_name: str = ""
    department: str = ""
    programme: str = ""
    supervisor: str = ""
    date: str = ""
    degree_type: str = "BACHELOR DEGREE"  # or "POSTGRADUATE DIPLOMA"
    abstract: str = ""
    acknowledgement: str = ""


class IRDPLaTeXGenerator:
    """Generate LaTeX code following IRDP dissertation guidelines"""
    
    def __init__(self):
        self.metadata = DissertationMetadata()
        self.chapters = []
        self.references = []
        self.tables = []
        self.figures = []
        self.appendices = []
        
    def generate_preamble(self) -> str:
        """Generate LaTeX preamble with IRDP specifications"""
        return r"""\documentclass[12pt,a4paper,oneside]{report}

% IRDP formatting requirements
\usepackage[left=4.0cm, right=2.5cm, top=4.0cm, bottom=2.5cm]{geometry}
\usepackage{setspace}
\doublespacing

% Required packages
\usepackage[utf8]{inputenc}
\usepackage{times}  % Times New Roman font
\usepackage{graphicx}
\usepackage{float}
\usepackage{longtable}
\usepackage{array}
\usepackage{booktabs}
\usepackage{caption}
\usepackage{subcaption}
\usepackage{amsmath}
\usepackage{amsfonts}
\usepackage{amssymb}
\usepackage{url}
\usepackage{hyperref}
\usepackage{natbib}
\usepackage{fancyhdr}
\usepackage{titlesec}
\usepackage{tocloft}
\usepackage{enumitem}
\usepackage{etoolbox}

% IRDP specific formatting
\renewcommand{\rmdefault}{ptm} % Times font
\setlength{\parindent}{0pt}
\setlength{\parskip}{6pt}

% Smart formatting for lists
\setlist[itemize]{leftmargin=2em, itemsep=0.5em}
\setlist[enumerate]{leftmargin=2em, itemsep=0.5em}

% Chapter formatting - proper font and spacing
\titleformat{\chapter}[display]
{\normalfont\bfseries\centering\fontsize{16pt}{20pt}\selectfont}
{\MakeUppercase{\chaptertitlename} \thechapter}
{0pt}
{\MakeUppercase}

% Section formatting - proper hierarchy
\titleformat{\section}
{\normalfont\bfseries\fontsize{14pt}{18pt}\selectfont}
{\thesection}
{1em}
{}

\titleformat{\subsection}
{\normalfont\bfseries\fontsize{12pt}{16pt}\selectfont}
{\thesubsection}
{1em}
{}

\titleformat{\subsubsection}
{\normalfont\bfseries\fontsize{12pt}{16pt}\selectfont}
{\thesubsubsection}
{1em}
{}

% Page numbering - different styles for different sections
\fancypagestyle{preliminary}{
    \fancyhf{}
    \fancyfoot[C]{\thepage}
    \renewcommand{\headrulewidth}{0pt}
}

\fancypagestyle{main}{
    \fancyhf{}
    \fancyfoot[C]{\thepage}
    \renewcommand{\headrulewidth}{0pt}
}

% Table and figure captions with proper formatting
\captionsetup[table]{
    labelsep=period, 
    justification=centering,
    font=small,
    labelfont=bf
}
\captionsetup[figure]{
    labelsep=period, 
    justification=centering,
    font=small,
    labelfont=bf
}

% List of tables and figures formatting
\renewcommand{\listtablename}{LIST OF TABLES}
\renewcommand{\listfigurename}{LIST OF FIGURES}

% Custom table and figure numbering
\renewcommand{\thetable}{\arabic{table}}
\renewcommand{\thefigure}{\arabic{figure}}

% Bibliography style - APA with proper formatting
\bibliographystyle{apa}
\setlength{\bibsep}{0.5em}

% Hyperref setup
\hypersetup{
    colorlinks=true,
    linkcolor=black,
    filecolor=black,      
    urlcolor=black,
    citecolor=black,
    pdfborder={0 0 0}
}

% Custom commands for consistent formatting
\newcommand{\irdpchapter}[1]{\clearpage\chapter{#1}}
\newcommand{\irdpsection}[1]{\section{#1}}
\newcommand{\irdpsubsection}[1]{\subsection{#1}}

"""

    def generate_title_page(self) -> str:
        """Generate IRDP-compliant title page"""
        return rf"""
\begin{{titlepage}}
\begin{{center}}

\vspace*{{1cm}}

\textbf{{\Large INSTITUTE OF RURAL DEVELOPMENT PLANNING, DODOMA}}

\vspace{{1cm}}

% Add IRDP logo here if available
% \includegraphics[width=3cm]{{irdp_logo.png}}

\vspace{{1cm}}

\textbf{{\large DEPARTMENT OF {self.metadata.department.upper()}}}

\vspace{{2cm}}

\textbf{{\Large {self.metadata.title.upper()}}}

\vspace{{2cm}}

\textbf{{BY}}

\vspace{{0.5cm}}

\textbf{{\large {self.metadata.author_name.upper()}}}

\vspace{{2cm}}

A DISSERTATION SUBMITTED IN PARTIAL FULFILLMENT FOR THE \\
REQUIREMENTS OF THE AWARD OF {self.metadata.degree_type} IN \\
{self.metadata.programme.upper()} OF THE \\
INSTITUTE OF RURAL DEVELOPMENT PLANNING, DODOMA, \\
TANZANIA

\vspace{{2cm}}

\textbf{{\large {self.metadata.date.upper()}}}

\end{{center}}
\end{{titlepage}}

\newpage
"""

    def generate_preliminaries(self) -> str:
        """Generate preliminary pages (abstract, declaration, etc.)"""
        abstract_content = self.metadata.abstract if self.metadata.abstract else "[Abstract content - maximum 300 words summarizing the study location, objectives, methodology, key findings, conclusions and recommendations]"
        acknowledgement_content = self.metadata.acknowledgement if self.metadata.acknowledgement else "[Acknowledgement content - expressing gratitude to individuals and organizations who assisted in the research. Should not exceed one page.]"
        
        return rf"""
% Set Roman numeral page numbering for preliminaries
\pagenumbering{{roman}}
\setcounter{{page}}{{2}}
\pagestyle{{preliminary}}

% ABSTRACT
\chapter*{{ABSTRACT}}
\addcontentsline{{toc}}{{chapter}}{{ABSTRACT}}

{abstract_content}

\newpage

% DECLARATION
\chapter*{{DECLARATION}}
\addcontentsline{{toc}}{{chapter}}{{DECLARATION}}

I \textbf{{{self.metadata.author_name}}} declare that this dissertation is my own original work and that it has not been presented to any other Institute for a similar or any other degree award.

\vspace{{2cm}}

Candidate Name: \dotfill \\[0.5cm]
Signature: \dotfill \\[0.5cm]
Date: \dotfill

\newpage

% COPYRIGHT
\chapter*{{COPYRIGHT}}
\addcontentsline{{toc}}{{chapter}}{{COPYRIGHT}}

No part of this paper may be produced or transmitted in any form and by any means without permission of the writer or the Institute of Rural Development Planning.

\newpage

% RESEARCH SUPERVISOR'S CERTIFICATION
\chapter*{{RESEARCH SUPERVISOR'S CERTIFICATION}}
\addcontentsline{{toc}}{{chapter}}{{RESEARCH SUPERVISOR'S CERTIFICATION}}

I \textbf{{{self.metadata.supervisor}}} certify that I have read and hereby recommend for acceptance by the Institute of Rural Development Planning the dissertation entitled \textbf{{{self.metadata.title}}} in fulfilment of the requirements for the {self.metadata.degree_type} of the Institute of Rural Development Planning.

\vspace{{2cm}}

Name of the supervisor: \dotfill \\[0.5cm]
Signature: \dotfill \\[0.5cm]
Date: \dotfill

\newpage

% ACKNOWLEDGEMENT
\chapter*{{ACKNOWLEDGEMENT}}
\addcontentsline{{toc}}{{chapter}}{{ACKNOWLEDGEMENT}}

{acknowledgement_content}

\newpage

% TABLE OF CONTENTS
\tableofcontents
\newpage

% LIST OF TABLES
\listoftables
\newpage

% LIST OF FIGURES
\listoffigures
\newpage

% LIST OF ABBREVIATIONS AND ACRONYMS
\chapter*{{LIST OF ABBREVIATIONS AND ACRONYMS}}
\addcontentsline{{toc}}{{chapter}}{{LIST OF ABBREVIATIONS AND ACRONYMS}}

% TODO: Insert abbreviations list here
\begin{{tabular}}{{ll}}
% Example format:
% AIDS & Acquired Immune Deficiency Syndrome \\
% IRDP & Institute of Rural Development Planning \\
\end{{tabular}}

\newpage

% Start Arabic numbering for main content
\pagenumbering{{arabic}}
\setcounter{{page}}{{1}}
\pagestyle{{main}}
"""

    def generate_main_content(self, chapters: List[Dict]) -> str:
        """Generate main dissertation content"""
        content = ""
        
        for i, chapter in enumerate(chapters, 1):
            content += f"""
\\irdpchapter{{{chapter.get('title', f'Chapter {i}').upper()}}}

{chapter.get('content', '')}

"""
        return content

    def generate_references(self) -> str:
        """Generate references section"""
        return r"""
\clearpage
\chapter*{REFERENCES}
\addcontentsline{toc}{chapter}{REFERENCES}

% References formatting
\setlength{\parindent}{0pt}
\setlength{\parskip}{0.5em}

% TODO: Insert references here
% References should be in alphabetical order following IRDP citation style
% At least 40% should be journal articles published within the last 5 years

\bibliography{references}

% If no bibliography file exists, provide template
\ifx\bibliography\undefined
\begin{thebibliography}{99}

\bibitem{example2023}
Author, A. (2023). Example Article Title. \textit{Journal Name}, 1(1), 1--10.

\bibitem{example2022}
Author, B. (2022). \textit{Example Book Title}. Publisher Name.

\end{thebibliography}
\fi

"""

    def generate_appendices(self) -> str:
        """Generate appendices section"""
        return r"""
\appendix

% TODO: Insert appendices here
% Include questionnaires, checklists, large tables, maps, etc.

"""

    def generate_complete_document(self, chapters: List[Dict], include_abstract: bool = True, 
                                 include_acknowledgement: bool = True, include_references: bool = True,
                                 include_appendices: bool = True) -> str:
        """Generate complete LaTeX document"""
        latex_content = ""
        latex_content += self.generate_preamble()
        latex_content += "\\begin{document}\n"
        latex_content += self.generate_title_page()
        
        if include_abstract or include_acknowledgement:
            latex_content += self.generate_preliminaries()
        
        latex_content += self.generate_main_content(chapters)
        
        if include_references:
            latex_content += self.generate_references()
        
        if include_appendices:
            latex_content += self.generate_appendices()
        
        latex_content += "\\end{document}\n"
        
        return latex_content


class WordDocumentParser:
    """Parse Word documents and extract content"""
    
    def __init__(self, doc_path: str):
        self.doc_path = doc_path
        self.document = Document(doc_path)
        
    def extract_metadata(self) -> DissertationMetadata:
        """Extract metadata from document properties and content"""
        metadata = DissertationMetadata()
        
        # Try to extract from document properties
        props = self.document.core_properties
        if props.title:
            metadata.title = props.title
        if props.author:
            metadata.author_name = props.author
            
        # Extract from document content (look for title page patterns)
        text = self.get_full_text()
        
        # Look for common patterns
        title_patterns = [
            r"Title[:\s]+(.+?)(?:\n|\r)",
            r"TITLE[:\s]+(.+?)(?:\n|\r)",
        ]
        
        for pattern in title_patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match and not metadata.title:
                metadata.title = match.group(1).strip()
                
        # Set default date if not found
        if not metadata.date:
            metadata.date = datetime.now().strftime("%B, %Y")
            
        return metadata
    
    def get_full_text(self) -> str:
        """Get all text from the document"""
        full_text = []
        for paragraph in self.document.paragraphs:
            full_text.append(paragraph.text)
        return '\n'.join(full_text)
    
    def extract_chapters(self) -> List[Dict]:
        """Extract chapters from the document"""
        chapters = []
        current_chapter = None
        
        for paragraph in self.document.paragraphs:
            text = paragraph.text.strip()
            
            # Check if this is a chapter heading
            if self.is_chapter_heading(text):
                if current_chapter:
                    chapters.append(current_chapter)
                current_chapter = {
                    'title': self.clean_chapter_title(text),
                    'content': ''
                }
            elif current_chapter and text:
                current_chapter['content'] += f"{text}\n\n"
        
        if current_chapter:
            chapters.append(current_chapter)
            
        return chapters
    
    def is_chapter_heading(self, text: str) -> bool:
        """Determine if text is a chapter heading"""
        patterns = [
            r"^CHAPTER\s+\w+",
            r"^\d+\.\s*[A-Z\s]+$",
            r"^[IVX]+\.\s*[A-Z\s]+$",
        ]
        
        for pattern in patterns:
            if re.match(pattern, text.upper()):
                return True
                
        # Check if text is all caps and reasonably short
        if text.isupper() and len(text) < 100 and len(text.split()) < 10:
            return True
            
        return False
    
    def clean_chapter_title(self, text: str) -> str:
        """Clean and format chapter title"""
        # Remove chapter numbering
        text = re.sub(r"^CHAPTER\s+\w+\s*[:.]*\s*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"^\d+\.\s*", "", text)
        text = re.sub(r"^[IVX]+\.\s*", "", text)
        
        return text.strip()
