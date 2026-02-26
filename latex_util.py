replacements = (
    ('\\', '\\textbackslash{}'),
    ('#', '\\#'),
    ('$', '\\$'),
    ('%', '\\%'),
    ('&', '\\&'),
    ('_', '\\_'),
    ('{', '\\{'),
    ('}', '\\}'),
    ('^', '\\textasciicircum{}'),
    ('~', '\\textasciitilde{}')
)

def latex_escape(text):
    """Escape special LaTeX characters"""

    for char, escape in replacements:
        text = text.replace(char, escape)
    return text
