from docutils import nodes

project = "Virtual I/O Device (VIRTIO) 1.4 非官方简体中文译本"
copyright = "OASIS Open 2023. All Rights Reserved"
author = "OASIS Virtual I/O Device (VIRTIO) TC"
version = "1.4-cs01"
release = "1.4 (CS01, 2026-04-08)"

extensions = [
    "myst_parser",
    "sphinx_copybutton",
]

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

language = "zh_CN"
html_search_language = "zh"
root_doc = "index"

numfig = True
numfig_secnum_depth = 2
numfig_format = {
    "figure": "图 %s",
    "table": "表 %s",
    "code-block": "代码清单 %s",
    "section": "第 %s 节",
}

myst_enable_extensions = [
    "colon_fence",
    "deflist",
]
myst_heading_anchors = 4

html_theme = "pydata_sphinx_theme"
html_title = "VIRTIO 1.4 非官方简体中文译本"
html_static_path = ["_static"]
html_css_files = ["custom.css"]

html_sidebars = {
    "**": ["sidebar-full-toc"],
}

html_theme_options = {
    "logo": {
        "text": "VIRTIO 1.4 非官方简体中文译本",
    },
    "navbar_start": ["navbar-logo"],
    "navbar_center": [],
    "navbar_persistent": ["search-button-field"],
    "navbar_end": ["theme-switcher"],
    "primary_sidebar_end": [],
    "show_nav_level": 1,
    "navigation_depth": 4,
    "collapse_navigation": False,
    "show_toc_level": 3,
    "secondary_sidebar_items": ["page-toc"],
    "footer_start": ["copyright"],
    "footer_end": ["theme-version"],
    "pygments_light_style": "tango",
    "pygments_dark_style": "monokai",
}

latex_engine = "xelatex"
latex_use_xindy = False

latex_documents = [
    (
        root_doc,
        "virtio-v1.4-cs01-zh-CN.tex",
        "Virtual I/O Device (VIRTIO) 1.4 非官方简体中文译本",
        "OASIS Virtual I/O Device (VIRTIO) TC \\\\ Committee Specification 01 (8 April 2026)",
        "manual",
        False,
    ),
]

latex_appendices = [
    "appendices/a-headerfile",
    "appendices/b-newdevice",
    "appendices/c-newtransport",
    "appendices/d-acknowledgements",
    "appendices/e-changelog",
]

latex_elements = {
    "papersize": "a4paper",
    "pointsize": "10.5pt",
    "extraclassoptions": "openany,oneside",
    "fontpkg": r"""
\usepackage{xeCJK}
\setCJKmainfont[AutoFakeBold=2.5,AutoFakeSlant=0.2]{Noto Serif CJK SC}
\setCJKsansfont[AutoFakeBold=2.5]{Noto Sans CJK SC}
\setCJKmonofont{Noto Sans Mono CJK SC}
\setmainfont{DejaVu Serif}
\setsansfont{DejaVu Sans}
\setmonofont[Scale=0.85]{DejaVu Sans Mono}
""",
    "preamble": r"""
\setcounter{secnumdepth}{5}
\setcounter{tocdepth}{3}
\XeTeXlinebreaklocale "zh"
\XeTeXlinebreakskip = 0pt plus 1pt minus 0.1pt
\usepackage{etoolbox}
\AtBeginEnvironment{tabular}{\small}
\AtBeginEnvironment{longtable}{\small}
\AtBeginEnvironment{tabulary}{\small}
\sloppy
""",
    "sphinxsetup": r"""
verbatimwithframe=true,
verbatimwrapslines=true,
verbatimforcewraps=true,
TitleColor={RGB}{31,78,121},
InnerLinkColor={RGB}{31,78,121},
OuterLinkColor={RGB}{24,100,171},
""",
    "printindex": "",
}


def format_latex_appendices(app, doctree, _docname):
    if app.builder.format != "latex":
        return

    for appendix in doctree.findall(nodes.document):
        if appendix.get("docname") not in app.config.latex_appendices:
            continue

        # Sphinx starts a footnote scope for each included file, but skips appendices.
        appendix.insert(0, nodes.raw("", r"\sphinxstepscope", format="latex"))

        # A longtable row cannot break across pages. Some revisions span several.
        for table in list(appendix.findall(nodes.table)):
            if "virtio-changelog" not in table["classes"]:
                continue
            # Keep ASCII diagrams together and allow breaks in long message URLs.
            entries = [
                nodes.raw(
                    "",
                    r"\begingroup\small\sphinxverbatimwithminipagetrue"
                    r"\appto\UrlBreaks{\do\-}",
                    format="latex",
                )
            ]
            for revision, date, editor, changes in next(table.findall(nodes.tbody)):
                heading = "　·　".join(cell.astext() for cell in (revision, date, editor))
                entries.append(nodes.rubric("", heading))
                entries.extend(changes.children)
            entries.append(nodes.raw("", r"\par\endgroup", format="latex"))
            table.replace_self(entries)


def setup(app):
    app.connect("doctree-resolved", format_latex_appendices)
