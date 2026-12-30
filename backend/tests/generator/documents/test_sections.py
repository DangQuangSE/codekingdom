from generator.documents.sections import read_sections

PYTHON_PAGE = """
<nav><p>Menu</p></nav>
<section id="outer"><h1>1. Functions<a href="#outer">¶</a></h1>
  <p>First   <code>def</code>
     paragraph.</p>
  <section id="inner"><h2>Defaults<a href="#inner">¶</a></h2>
    <pre>def f(x):
    return x</pre>
  </section>
  <p>After inner.</p>
  <script>ignored()</script>
</section>
"""


def test_text_belongs_to_the_nearest_section():
    sections = {section.anchor: section for section in read_sections(PYTHON_PAGE)}
    assert sections["outer"].title == "1. Functions"
    assert sections["outer"].paragraphs == ["First def paragraph.", "After inner."]
    assert sections["inner"].title == "Defaults"


def test_code_keeps_its_indentation():
    inner = next(section for section in read_sections(PYTHON_PAGE) if section.anchor == "inner")
    assert inner.paragraphs == ["def f(x):\n    return x"]


def test_each_documented_function_is_a_section():
    html = """<section id="built-in"><h1>Built-in</h1><dl>
    <dt id="round">round(number)</dt><dd><p>Rounds.</p></dd></dl><dl>
    <dt id="iter">iter(object)</dt><dt id="iter2">iter(callable, sentinel)</dt>
    <dd><p>Returns an iterator.</p></dd></dl></section>"""
    sections = read_sections(html)
    assert [(section.anchor, section.title) for section in sections] == [
        ("round", "round"),
        ("iter", "iter"),
    ]
    assert sections[1].paragraphs[-1] == "Returns an iterator."


def test_postgres_sections_are_divs():
    html = """<div class="sect1" id="JOIN"><div class="titlepage"><h2>7.2. Joins <a>#</a></h2></div>
    <p>Joins combine rows.</p><div class="note"><h3>Note</h3><p>Careful.</p></div></div>"""
    [section] = read_sections(html)
    assert (section.anchor, section.title) == ("JOIN", "7.2. Joins")
    assert section.paragraphs == ["Joins combine rows.", "Careful."]
