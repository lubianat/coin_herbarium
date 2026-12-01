import re
from pathlib import Path
from jinja2 import Template
import urllib.parse
from jinja2 import Environment, FileSystemLoader


def render_url(query):
    return "https://query.wikidata.org/embed.html#" + urllib.parse.quote(query, safe="")


ROOT = Path(__file__).parent.parent.resolve()
DOCS = ROOT / "docs"
env = Environment(loader=FileSystemLoader(str(DOCS)))


def slug(name):
    """URL-safe file name: 'People's Republic of China' -> 'people-s-republic-of-china'."""
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def generate_plant_html(collected_coins, qid, name, base_class="family"):
    webpage = env.get_template("coin_by_group.html.jinja").render(
        root="../",
        title=name,
        collected_coins_query=render_url(get_collected_coins_query(collected_coins, qid, base_class)),
        missing_coins_query=render_url(get_missing_coins_query(collected_coins, qid, base_class)),
    )
    (DOCS / base_class / f"{slug(name)}.html").write_text(webpage)


def get_collected_coins_query(collected_coins, qid, base_class):
    collected_coins_query_template_path = (
        f"{ROOT}/src/templates/collected_coins_by_{base_class}.rq.jinja"
    )

    with open(collected_coins_query_template_path) as f:
        collected_coins_query_template = Template(f.read())

    collected_coins_query = collected_coins_query_template.render(
        collected_coins=collected_coins, qid=qid
    )

    return collected_coins_query


def get_missing_coins_query(collected_coins, qid, base_class):
    missing_coins_query_template_path = (
        f"{ROOT}/src/templates/missing_coins_by_{base_class}.rq.jinja"
    )

    with open(missing_coins_query_template_path) as f:
        missing_coins_query_template = Template(f.read())

    missing_coins_query = missing_coins_query_template.render(
        collected_coins=collected_coins, qid=qid
    )

    return missing_coins_query
