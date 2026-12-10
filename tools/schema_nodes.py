"""Schema.org-Personenknoten (von Seitenmodulen und Generator gemeinsam genutzt)."""
import re

from siteinfo import SITE, PARTNERS

DOMAIN = SITE["domain"]


def person_node(key, full=True):
    p = PARTNERS[key]
    m = re.match(r"((?:(?:Prof|Dr)\.\s*)+)(.+)", p["name"])
    prefix, plain = (m.group(1).strip(), m.group(2)) if m else ("", p["name"])
    node = {"@type": "Person", "@id": f"{DOMAIN}/ueber-uns#{key}", "name": plain}
    if prefix:
        node["honorificPrefix"] = prefix
    if not full:
        node["url"] = f"{DOMAIN}/ueber-uns#{key}"
        return node
    node.update({
        "jobTitle": p["job_title"],
        "description": p["schema_desc"],
        "image": f"{DOMAIN}{p['img']}",
        "worksFor": {"@id": f"{DOMAIN}/#organization"},
        "url": f"{DOMAIN}/ueber-uns#{key}",
        "sameAs": p["same_as"],
        "knowsAbout": p["knows_about"],
    })
    if "IU Internationalen Hochschule" in p["schema_desc"]:
        node["affiliation"] = {"@type": "CollegeOrUniversity", "name": "IU Internationale Hochschule", "url": "https://www.iu.de/"}
    return node


def person_nodes():
    return [person_node(k, full=True) for k in PARTNERS]
