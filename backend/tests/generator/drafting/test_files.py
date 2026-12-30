from generator.drafting.constants import IDEA_FILE
from generator.drafting.files import write_template
from generator.drafting.ideas import read_ideas
from generator.variants.templates import QuestionTemplate, read_templates


def test_a_written_template_reads_back_the_same(tmp_path):
    template = QuestionTemplate(
        key="sql-quotes",
        skill="sql_null",
        difficulty="MEDIUM",
        prompt="Trả về gì?",
        code="SELECT '{{a}}',\n  E'\\n';",
        explanation='Dấu "nháy" và \\ giữ nguyên.',
        source="https://example.com",
        variants=[
            {"values": {"a": "Huế", "b": -3}, "distractors": ["Huế | 1\nHà Nội | 2"]},
            {"values": {"a": "x", "b": 0}},
        ],
    )
    path = write_template(template, tmp_path)
    assert path == tmp_path / "sql" / "quotes.toml"
    [read] = read_templates(tmp_path)
    assert read.model_copy(update={"code": read.code.strip("\n")}) == template


def test_triple_quotes_in_the_code_are_kept(tmp_path):
    code = "print('''{{a}}''')"
    template = QuestionTemplate(
        key="py-quotes",
        skill="python_types",
        difficulty="EASY",
        prompt="In ra gì?",
        code=code,
        explanation="Chuỗi.",
        variants=[{"values": {"a": 1}}],
    )
    write_template(template, tmp_path)
    assert read_templates(tmp_path)[0].code == code


def test_every_idea_has_its_own_key_for_its_topic():
    ideas = read_ideas(IDEA_FILE)
    assert len({idea.key for idea in ideas}) == len(ideas)
    prefixes = {"python": "py", "sql": "sql"}
    assert all(idea.key.split("-")[0] == prefixes[idea.skill.split("_")[0]] for idea in ideas)
