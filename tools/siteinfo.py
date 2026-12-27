"""Stammdaten. Quelle für Registerangaben: Mitteilung über die Eintragung im Handelsregister B Nürnberg
vom 23.09.2026 (HRB 46649). Personenangaben: veröffentlichte Profile auf schubart-dulgeridis.de.
USt-IdNr.: Angabe der Gesellschaft vom 11.12.2026.
Nichts hier ist erfunden; fehlende Registerangaben (Stammkapital, vollständiger Unternehmensgegenstand)
stehen bewusst NICHT in den öffentlichen Texten."""

import re

SITE = {
    "domain": "https://www.gap-lab.de",
    "brand": "THE GAP Lab",
    "legal_name": "The Gap Lab GmbH",
    "street": "Hessenstraße 28",
    "zip": "90518",
    "city": "Altdorf bei Nürnberg",
    "hrb": "HRB 46649",
    "vat_id": "DE467062452",
    "court": "Amtsgericht Nürnberg",
    "court_gen": "Amtsgerichts Nürnberg",
    "registered": "23.09.2026",
    "articles_date": "16.09.2026",
    "email": "info@schubart-dulgeridis.de",
    "phone": "+49 30 695 19 779",
    "phone_e164": "+493069519779",
    "parent_name": "Schubart & Dulgeridis GmbH",
    "parent_url": "https://www.schubart-dulgeridis.de/",
    "linkedin": "https://www.linkedin.com/company/the-gap-lab-gmbh/",
    "parent_id": "https://www.schubart-dulgeridis.de/#organization",
    "booking_url": "https://www.schubart-dulgeridis.de/kontakt",
    "published": "2026-10-06",
    "modified": "2026-12-10",
    "modified_de": "10. Dezember 2026",
    "org_description": (
        "The Gap Lab GmbH (THE GAP Lab) mit Sitz in Altdorf bei Nürnberg bietet Personalentwicklung in fünf "
        "Workshop-Formaten bei Kunden vor Ort an, an deren echter Aufgabe und zum Festpreis. Themen aus drei Fokusfeldern: "
        "„Strategie, Vertrieb & Innovation“, „Leadership & Organisation“ und „Finance & Transformation“. "
        "Tochtergesellschaft der Schubart & Dulgeridis GmbH."
    ),
    "llms_summary": (
        "THE GAP Lab ist die Marke der The Gap Lab GmbH (Altdorf bei Nürnberg, HRB 46649, Amtsgericht Nürnberg). "
        "Der Name steht für die Lücke zwischen dem, was beschlossen wird, und dem, was im Arbeitsalltag ankommt; THE GAP Lab schließt sie. "
        "Was: Personalentwicklung in fünf Workshop-Formaten (InnoLab) bei Kunden vor Ort, zum Festpreis. "
        "Wie: an einer echten Aufgabe des Unternehmens, mit festem Ablauf und Ergebnis, Themen aus drei Fokusfeldern: "
        "„Strategie, Vertrieb & Innovation“, „Leadership & Organisation“ und „Finance & Transformation“. "
        "Warum: drei Partner aus Hochschule und Praxis, zwei Professoren für Betriebswirtschaftslehre, Formate im "
        "Realexperiment erprobt (12 Seminarwochen im Education Innovation Lab). "
        "Tochtergesellschaft der Schubart & Dulgeridis GmbH."
    ),
    "knows_about": [
        "Personalentwicklung",
        "Führungskräfteentwicklung",
        "Strategie, Vertrieb und Innovation",
        "Vertriebstraining",
        "Verhandlungsführung und Rhetorik",
        "Leadership und Organisation",
        "Change-Management",
        "Finance und Transformation",
        "Finance für Nicht-Finanzer",
        "Innovationsworkshops",
    ],
}

# Startseite, Sektion „Branchen und Partner“.
# Branchen: nur Zielgruppen, die bereits auf der Website stehen (KI-Check-FAQ, InnoLab-Formate).
BRANCHEN = ["Finanzdienstleister", "Mittelstand", "Kammern und Bildungszentren", "Kanzleien", "Professional Services"]
# Partnerorganisationen als (Name, URL oder None), Stand Dezember 2026 laut Geschäftsführung, nach Bekanntheit sortiert.
# Solange die Liste leer ist, zeigt die Startseite Platzhalter und tools/audit.py meldet einen Fehler.
PARTNER_ORGS = [
    ("Sparkasse", None),
    ("Volks- und Raiffeisenbanken", None),
    ("Handwerkskammer", None),
    ("PSD Banken", None),
    ("Jost AG", None),
    ("Future Founders Initiative", None),
    ("Iurratio Media GmbH", None),
]

# Digitalisierungspartner (drittes Kästchen der Sektion). Logo aus dem Partner-Paket von Replain, Dezember 2026;
# Wortlaut wie im Replain-Block auf schubart-dulgeridis.de, deutsch und englisch (tools/i18n/en.json).
IMPL_PARTNER = {
    "name": "Replain",
    "url": "https://www.replain.de/",
    "logo": "/assets/img/replain-logo.png",  # 512 × 97 px, Petrol auf transparent: steht deshalb auf einer hellen Fläche
    "label": "Digitalisierungspartner für den Mittelstand.",
    "claim": "Befund und Umsetzung aus einer Hand.",
    "satz": "Wo aus unserem Befund ein Digitalisierungsprojekt wird, setzt Replain es gemeinsam mit uns um.",
}

PARTNERS = {
    "constantin-schubart": {
        "name": "Prof. Dr. Constantin Schubart",
        "role": "Geschäftsführer",
        "focus": "Leadership & Organisation",
        "job_title": "Geschäftsführer und Partner für Leadership & Organisation",
        "short_bio": "Professor für BWL an der IU Internationalen Hochschule. Rollen im Zusammenspiel von Strategie, Kultur und Führung.",
        "long_bio": "Professor für Betriebswirtschaftslehre an der IU Internationalen Hochschule. Betrachtet Rollen im Zusammenspiel von Strategie, Kultur und Führung.",
        "schema_desc": "Professor für Betriebswirtschaftslehre an der IU Internationalen Hochschule und Geschäftsführer der The Gap Lab GmbH. Fokus: Leadership & Organisation.",
        "img": "/assets/img/portrait-constantin-schubart.webp",
        "sd_url": "https://www.schubart-dulgeridis.de/constantin-schubart",
        "linkedin": "https://www.linkedin.com/in/constantin-schubart-384ab517/",
        "same_as": [
            "https://www.schubart-dulgeridis.de/constantin-schubart",
            "https://www.linkedin.com/in/constantin-schubart-384ab517/",
        ],
        "fokus_path": "/fokusfelder/leadership-organisation",
        "knows_about": ["Leadership", "Organisation", "Betriebswirtschaftslehre"],
    },
    "oliver-meschkat": {
        "name": "Dr. Oliver Meschkat",
        "role": "Partner",
        "focus": "Strategie, Vertrieb & Innovation",
        "job_title": "Partner für Strategie, Vertrieb & Innovation",
        "short_bio": "Marketing- und Sales-Management, Personalentwicklung, Innovations- und Change-Management.",
        "long_bio": "Marketing- und Sales-Management, Personalentwicklung, Innovations- und Change-Management. Trainer und Berater seit 2010 zu Leadership, Teambuilding, Verhandlungsführung, Verkaufstraining, Konfliktmanagement, strategischem Management, Rhetorik, Moderation und Kommunikation.",
        "schema_desc": "Partner der The Gap Lab GmbH für Marketing- und Sales-Management, Personalentwicklung sowie Innovations- und Change-Management. Trainer und Berater seit 2010.",
        "img": "/assets/img/portrait-oliver-meschkat.jpg",
        "sd_url": None,  # kein Profil auf schubart-dulgeridis.de
        "linkedin": "https://www.linkedin.com/in/dr-oliver-meschkat-a8a80b58/",
        "same_as": [
            "https://www.linkedin.com/in/dr-oliver-meschkat-a8a80b58/",
        ],
        "fokus_path": "/fokusfelder/strategie-vertrieb-innovation",
        "knows_about": ["Marketing- und Sales-Management", "Personalentwicklung", "Innovationsmanagement", "Change-Management", "Strategisches Management", "Verhandlungsführung", "Verkaufstraining", "Rhetorik", "Moderation", "Konfliktmanagement", "Teambuilding"],
    },
    "marcel-dulgeridis": {
        "name": "Prof. Dr. Marcel Dulgeridis",
        "role": "Partner",
        "focus": "Finance & Transformation",
        "job_title": "Partner für Finance & Transformation",
        "short_bio": "Professor für BWL an der IU Internationalen Hochschule. Schwerpunkt Rechnungswesen und Finanzberichterstattung.",
        "long_bio": "Professor für Betriebswirtschaftslehre an der IU Internationalen Hochschule (Campus Regensburg). Schwerpunkt Rechnungswesen und Finanzberichterstattung.",
        "schema_desc": "Professor für Betriebswirtschaftslehre an der IU Internationalen Hochschule mit Schwerpunkt Rechnungswesen und Finanzberichterstattung. Partner der The Gap Lab GmbH.",
        "img": "/assets/img/portrait-marcel-dulgeridis.webp",
        "sd_url": "https://www.schubart-dulgeridis.de/marcel-dulgeridis",
        "linkedin": "https://www.linkedin.com/in/marceldulgeridis/",
        "same_as": [
            "https://www.schubart-dulgeridis.de/marcel-dulgeridis",
            "https://orcid.org/0009-0009-4248-3067",
            "https://www.linkedin.com/in/marceldulgeridis/",
            "https://www.iu.de/hochschule/lehrende/dulgeridis-marcel/",
        ],
        "fokus_path": "/fokusfelder/finance-transformation",
        "knows_about": ["Rechnungswesen", "Finanzberichterstattung", "Transformation"],
    },
}

# (Label, Pfad, ist_CTA)
NAV = [
    ("Leistungen", "/leistungen", False),
    ("Fokusfelder", "/fokusfelder", False),
    ("InnoLab", "/innolab", False),
    ("KI-Readiness", "/ki-readiness", False),
    ("Über uns", "/ueber-uns", False),
    ("FAQ", "/faq", False),
    ("Erstgespräch", "/kontakt", True),
]

FOOTER_LINKS = [
    ("Leistungen", [
        ("InnoLab", "/innolab"),
        ("Konzeption", "/leistungen#konzeption"),
        ("Entwicklung", "/leistungen#entwicklung"),
        ("Durchführung", "/leistungen#durchfuehrung"),
        ("Vermarktung", "/leistungen#vermarktung"),
    ]),
    ("Fokusfelder", [
        ("Strategie, Vertrieb & Innovation", "/fokusfelder/strategie-vertrieb-innovation"),
        ("Leadership & Organisation", "/fokusfelder/leadership-organisation"),
        ("Finance & Transformation", "/fokusfelder/finance-transformation"),
    ]),
    ("Unternehmen", [
        ("Über uns", "/ueber-uns"),
        ("KI-Readiness Check", "/ki-readiness"),
        ("Glossar", "/glossar"),
        ("FAQ", "/faq"),
        ("Kontakt", "/kontakt"),
        ("Impressum", "/impressum"),
        ("Datenschutz", "/datenschutz"),
        ("LinkedIn", "https://www.linkedin.com/company/the-gap-lab-gmbh/"),
        ("Schubart & Dulgeridis GmbH", "https://www.schubart-dulgeridis.de/"),
    ]),
]


for _p in PARTNERS.values():
    _p["img_sm"] = re.sub(r"\.(jpg|webp)$", "-sm.jpg", _p["img"])
