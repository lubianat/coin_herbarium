from login_info import api_key
from helper import env, slug, generate_plant_html, DOCS
from wikidata2df import wikidata2df
import json
import requests
from pathlib import Path

HERE = Path(__file__).parent.resolve()
DATA = HERE.parent / "data"
QUERIES = HERE / "queries"


def render(name, **kwargs):
    (DOCS / f"{name}.html").write_text(env.get_template(f"{name}.html.jinja").render(root="", **kwargs))


def load_groups(query_file, id_col, label_col):
    groups, seen = [], set()
    for _, row in wikidata2df((QUERIES / query_file).read_text()).iterrows():
        if row[id_col] in seen:
            continue
        seen.add(row[id_col])
        groups.append(
            {"name": row[label_col], "slug": slug(row[label_col]), "qid": row[id_col], "pic_urls": row["pics"].split("|")}
        )
    return groups


def main():
    response = requests.get(
        "https://api.numista.com/api/v2/users/231967/collected_coins",
        params={"lang": "en"},
        headers={"Numista-API-Key": api_key},
    )
    response.raise_for_status()
    collected_coins = response.json()["collected_coins"]

    render("all", coins=json.loads((DATA / "coin_images.json").read_text()), title="All coins")
    render("index")

    families = load_groups("get_families.rq", "family", "family_name")
    render("family", plant_families=families)
    countries = load_groups("get_countries.rq", "country", "countryLabel")
    render("country", countries=countries)

    for kind, groups in [("family", families), ("country", countries)]:
        (DOCS / kind).mkdir(exist_ok=True)
        for g in groups:
            generate_plant_html(collected_coins, qid=g["qid"], name=g["name"], base_class=kind)


if __name__ == "__main__":
    main()
