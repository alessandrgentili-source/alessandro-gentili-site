"""Validate one proposed Cerchi guide without changing published pages."""

import argparse
import hashlib
from html import unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import unquote, urljoin, urlsplit


BASE = "https://alessandro-gentili.it/"
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
COVER_NAME = re.compile(r"cerchi-guida-(\d+)-[a-z0-9]+(?:-[a-z0-9]+)*-1600x900\.webp\Z")
MODES = {"DRAFT", "PUBLICATION"}

# These editorial abbreviations have one specific, reviewed destination. All
# other labels still need to match their heading or be an unambiguous heading
# prefix; a valid href alone never makes a TOC label acceptable.
EDITORIAL_TOC_ALIASES = {
    "il problema umano: ordine, paura e autorità": "il problema umano — Ordine, paura e autorità",
    "weimar e la crisi dell'ordine": "Weimar — La crisi dell'ordine costituzionale",
    "faq": "Domande frequenti",
    "domande frequenti": "FAQ",
    # Mattei v3 (31 October 2026): exact manuscript index abbreviations.
    "Perché Mattei è importante": "Perché Enrico Mattei è importante",
    "Scritti, discorsi e documenti": "Scritti, discorsi e documenti principali",
    "Modulo I — La risorsa e la libertà": "Modulo proprietario I — La risorsa e la libertà",
    "Modulo II — Autonomia operativa e responsabilità": "Modulo proprietario II — Autonomia operativa e responsabilità",
    "L'accordo con l'Iran": "L'accordo con l'Iran (1957)",
    "Modulo III — Autonomia negoziale": "Modulo proprietario III — Autonomia negoziale",
    "Modulo IV — Il potere che deve rispondere": "Modulo proprietario IV — Il potere che deve rispondere",
    "Curiosità": "Curiosità e dettagli che illuminano Mattei",
    "Fonti e copyright": "Fonti, metodo e copyright",
    # Mattei EN34 approved source (16 November 2026): exact index aliases.
    "Why Mattei matters": "Why Enrico Mattei matters",
    "Writings, speeches and documents": "Principal writings, speeches and documents",
    "Sources and copyright": "Sources, method and copyright",
    "The agreement with Iran": "The agreement with Iran (1957)",
}


# Author-authorized Triad 14 compatibility, 18 November 2026.
# These exceptions are selected ONLY by the immutable original master bytes.
# General matching and all existing guide checks retain their original defaults.
TRIAD14_APPROVED = {
    "73e6baf15a751ae493af496620d0ea72a2c2ad25488520be3e1cf68d682dd3e7": {
        "number": 40,
        "language": "it",
        "toc_aliases": {
            "Eredità e ricezione": "Eredità — Le molte vite di Sofocle",
            "Percorsi di lettura": "Percorsi di studio e lettura"
        },
        "final_headings": [
            "Fonti e copyright",
            "Prosegui la lettura",
            "Chiusura editoriale — Il tempo che resta per cambiare"
        ],
        "cover_name": "cerchi-guida-40-sofocle-legge-colpa-limite-citta-1600x900.webp",
        "cover_sha256": "37bf2878d924b5f8b29153653bfb85553dec7fc4b875d6ea1798010ad5b26511"
    },
    "b6be9d78a700b2a3b12cd9f541447b3765190f9694a0b9d74d9f896cc1417610": {
        "number": 40,
        "language": "en",
        "toc_aliases": {
            "Legacy and reception": "Legacy — The many lives of Sophocles"
        },
        "final_headings": [
            "Sources and copyright",
            "Further reading",
            "Editorial conclusion — The time left to change"
        ],
        "cover_name": "cerchi-guida-40-sofocle-legge-colpa-limite-citta-1600x900.webp",
        "cover_sha256": "37bf2878d924b5f8b29153653bfb85553dec7fc4b875d6ea1798010ad5b26511"
    },
    "a4f362e0bf4d72b6e7296c974398ac636044bd0177373850b990921ba38f0ee3": {
        "number": 41,
        "language": "it",
        "toc_aliases": {
            "Errori comuni": "Errori comuni da evitare",
            "Glossario": "Glossario di orientamento",
            "Chiusura editoriale": "Chiusura — Quel che un fascicolo non può decidere"
        },
        "final_headings": [
            "Fonti, edizioni e copyright",
            "Prosegui la lettura",
            "Chiusura — Quel che un fascicolo non può decidere"
        ],
        "cover_name": "CERCHI_GUIDA_41_MICHEL_FOUCAULT_COVER_1600x900.webp",
        "cover_sha256": "f16cc60ab9909f72fd55b61e58fe86bd0690d5e76ca9e00b5177c5ad02ec5462"
    },
    "11adc46a70e33bfb66085d9486d9452590d025b48a1a0d8695631853eb322750": {
        "number": 41,
        "language": "en",
        "toc_aliases": {},
        "final_headings": [
            "Sources, editions and copyright",
            "Further reading",
            "Closing reflection — What a File Cannot Decide"
        ],
        "cover_name": "CERCHI_GUIDA_41_MICHEL_FOUCAULT_COVER_1600x900.webp",
        "cover_sha256": "f16cc60ab9909f72fd55b61e58fe86bd0690d5e76ca9e00b5177c5ad02ec5462"
    },
    "15db288984edc44fa98adf7d404488646789bffed45e958aa68468646b0e0ebc": {
        "number": 42,
        "language": "it",
        "toc_aliases": {},
        "final_headings": [
            "Fonti e copyright",
            "Prosegui la lettura",
            "Chiusura editoriale — Il tempo di rimediare"
        ],
        "cover_name": "cerchi-guida-42-cesare-beccaria-limite-diritto-punire-1600x900.webp",
        "cover_sha256": "f68dff74c4767eb629ee311e1707f2ed800c8192f6aa39b794581cc5dc490e58"
    },
    "d27a9d2da9c6b554b6508100b3a5194ca68f61559fff1fe6e68b7800016c63d3": {
        "number": 42,
        "language": "en",
        "toc_aliases": {},
        "final_headings": [
            "Sources and copyright",
            "Continue reading",
            "Closing reflection — The time to put things right"
        ],
        "cover_name": "cerchi-guida-42-cesare-beccaria-limite-diritto-punire-1600x900.webp",
        "cover_sha256": "f68dff74c4767eb629ee311e1707f2ed800c8192f6aa39b794581cc5dc490e58"
    }
}


# Triad XV profiles preserve approved index labels, nonpublic comments and
# final sequences without expanding what the generic Atlas validator accepts.
TRIAD15_APPROVED = {
    "6c7366fb0d04974595bbf0bbbd1a6ddaee3004e4f3c0e203ba9922fac2798b70": {
        "number": 43,
        "language": "it",
        "toc_aliases": {
            "Limiti e controversie": "Limiti e controversie interpretative",
            "Il pensiero in dialogo — Saggi di Alessandro Gentili": "Il pensiero in dialogo",
        },
        "final_headings": ["Fonti e copyright", "Prosegui la lettura",
                           "Chiusura editoriale — Il documento e il tempo"],
        "cover_name": "cerchi-guida-43-walter-benjamin-percezione-tecnica-memoria-it-1600x900.webp",
        "cover_sha256": "9f8ad86fdddbcbe1fefeb8f20febc4b10923e1b3d9afed3b4c2289f9038d53d4",
    },
    "be891aaebd344b023dd45e144df9b7d3ab4be41f73a5e34eff60ae5142376129": {
        "number": 43,
        "language": "en",
        "toc_aliases": {
            "Limits and controversies": "Interpretative limits and controversies",
            "Thought in dialogue — Essays by Alessandro Gentili": "Thought in dialogue",
        },
        "final_headings": ["Sources and copyright", "Further reading",
                           "Editorial conclusion — The document and time"],
        "cover_name": "cerchi-guida-43-walter-benjamin-perception-technology-memory-en-1600x900.webp",
        "cover_sha256": "48e6dcb24cce4ad14dfceaf0917c92c7692a4d717dbbd39a455e7b95bc1361ba",
    },
    "5e5beb8032b75bce890493ea35bec9012146fefd131f223c46c47e6dcbeb9a61": {
        "number": 44,
        "language": "it",
        "internal_comments": 2,
        "toc_aliases": {},
        "final_headings": ["Fonti e copyright", "Il pensiero in dialogo",
                           "Prosegui la lettura", "Chiusura editoriale"],
        "cover_name": "cerchi-guida-44-john-berger-sguardo-proprieta-mondo-visibile-it-1600x900.webp",
        "cover_sha256": "2ed64987075ab5f214a0e7fb1d18dd14ea98188ab07f99b41a14bf65d99bc093",
    },
    "59e7b95a4b4719486a13347316f3e1015587e64f0f682fe8a5f64af9cab004de": {
        "number": 44,
        "language": "en",
        "internal_comments": 2,
        "toc_aliases": {},
        "final_headings": ["Sources and copyright", "Thought in dialogue",
                           "Continue reading", "Editorial closing"],
        "cover_name": "cerchi-guida-44-john-berger-gaze-property-visible-world-en-1600x900.webp",
        "cover_sha256": "1dec7e81e69cdc486f28165fb7dfa0a4367dceb589ca387ee6f4c4acbdecc066",
    },
    "a2c99e4bf7d2a0f6c19a8eb4ea6cf300574adcdbbfd040fb796db23ced9819f0": {
        "number": 45,
        "language": "it",
        "progress_offset": -3,
        "preserve_table_ordinals": True,
        "toc_aliases": {},
        "final_headings": ["Fonti e copyright", "Prosegui la lettura",
                           "Il pensiero in dialogo — Saggi di Alessandro Gentili",
                           "Chiusura editoriale — Una città che continua a rappresentarsi"],
        "cover_name": "cerchi-guida-45-susan-sontag-immagini-responsabilita-sguardo-it-1600x900.webp",
        "cover_sha256": "4db8a8bb5a6ad69ce1e6cb4cf2b746c3a7e5e8409f10965645c5174aeca534f4",
    },
    "993a14c45fd0c916b67643979b066b738c6943d1740fbc6907ada82309757bd7": {
        "number": 45,
        "language": "en",
        "progress_offset": -3,
        "preserve_table_ordinals": True,
        "toc_aliases": {},
        "final_headings": ["Sources and Copyright", "Further Reading",
                           "Thought in Dialogue — Essays by Alessandro Gentili",
                           "Editorial Conclusion — A City That Continues to Represent Itself"],
        "cover_name": "cerchi-guida-45-susan-sontag-images-responsibility-of-looking-en-1600x900.webp",
        "cover_sha256": "a34020e0870caa11d383ef91bb075d73e2b0816a1273aa7141bcd0ee63b5bddc",
    },
}


# These profiles apply only to the six byte-identical Triad XVI editions.
TRIAD16_APPROVED = {
    "4007be0229aba9a4553948c178f3ba538dfdec59e5b9b618cdd705415bcc8b8f": {
        "number": 46,
        "language": "it",
        "toc_aliases": {},
        "final_headings": ["Fonti e nota editoriale", "Il pensiero in dialogo e prosegui la lettura", "Chiusura — Le mura e il mondo"],
        "cover_name": "cerchi-guida-46-tommaso-campanella-natura-sapere-costruzione-del-mondo-it-1600x900.webp",
        "cover_sha256": "82cb3662e635ab112c7309608eadc7715a6c2cc78137f5739bbf2f20bd797454",
        "index_heading": "### Indice",
        "h4_heading": "Esplorare la città: le superfici del sapere",
        "internal_workflow_line": "*Cerchi d’inchiostro — Guida 46 · Candidato finale italiano "
                                  "v0.4, non approvato · destinato al giudizio umano*",
    },
    "59c1776c7eb824412bcbb18bfb67fb3b015086ad10bb20570ddce25a8e7bca84": {
        "number": 46,
        "language": "en",
        "toc_aliases": {},
        "final_headings": ["Sources and editorial note", "Thought in dialogue and further reading", "Closing reflections — The walls and the world"],
        "cover_name": "cerchi-guida-46-tommaso-campanella-nature-knowledge-making-of-the-world-en-1600x900.webp",
        "cover_sha256": "3e136c62b5b39b31c7bcc2fc86674b888874e7f000488eaa5da160df041fd667",
        "index_heading": "### Contents",
        "h4_heading": "Exploring the city: the surfaces of knowledge",
        "internal_workflow_line": "*Cerchi d’inchiostro — Guide 46 · International v0.3 — "
                                  "final candidate for author approval · Alessandro Gentili*",
    },
    "2c1f24ec0936d45c2afe9475e81c90ac36e2b93030a563bb9d7c719eef78c3c5": {
        "number": 47,
        "language": "it",
        "toc_aliases": {},
        "final_headings": ["Fonti e copyright", "Il pensiero in dialogo e prosegui la lettura", "Chiusura editoriale"],
        "cover_name": "cerchi-guida-47-filippo-tommaso-marinetti-rivoluzione-sensibilita-futuro-it-1600x900.webp",
        "cover_sha256": "069445b52dd365e08c934d13f0ef35b1bf025f50314ac06c80cb6771f357d3f4",
        "opening_heading": "La pagina che cambia direzione",
        "faq_heading": "Domande frequenti su Marinetti",
    },
    "b244874d9d122cd51b70875fac0352746f90a7ce3aa1ba93ef966d3870530a50": {
        "number": 47,
        "language": "en",
        "toc_aliases": {},
        "final_headings": ["Sources and copyright", "Thought in dialogue and further reading", "Closing reflections"],
        "cover_name": "cerchi-guida-47-filippo-tommaso-marinetti-revolution-of-sensibility-future-en-1600x900.webp",
        "cover_sha256": "23946889dc32360effc0e3ea1b999ea33947cdcb3aded3dee14827b20d95f5e1",
        "opening_heading": "The page that changes direction",
        "faq_heading": "Frequently asked questions about Marinetti",
    },
    "bfe47638a20611ae580149929582592163fc3ef2e3e5a764669c2ae8339688d6": {
        "number": 48,
        "language": "it",
        "toc_aliases": {},
        "final_headings": ["Fonti e copyright", "Il pensiero in dialogo", "Chiusura"],
        "cover_name": "cerchi-guida-48-ernesto-de-martino-presenza-abitare-il-mondo-it-1600x900.webp",
        "cover_sha256": "a43ce9e7120f2498ce3a5d9e253844005e934cbe0374988e3828edfd80929c09",
        "opening_heading": "Il campanile che scompare",
    },
    "71473f6672c83b32df6e1de049de8331617578ab3e939943ac185280af97549b": {
        "number": 48,
        "language": "en",
        "toc_aliases": {},
        "final_headings": ["Sources and copyright", "Thought in dialogue", "Closing reflection"],
        "cover_name": "cerchi-guida-48-ernesto-de-martino-presence-inhabiting-the-world-en-1600x900.webp",
        "cover_sha256": "d3835c0bdc937bf97b8b6088745471f4f66ddd1b7695918f6bfdc3cc96cc553b",
        "opening_heading": "The disappearing bell tower",
    },
}


# Triad XVII: six approved manuscripts. Linked indexes keep their supplied
# fragments, except for the exact International aliases recorded below.
TRIAD17_APPROVED = {
    "12a573acad273f359483bb6ee3914fffc7edfa716512e06df4c1141bdcaaa3a8": {
        "number": 49,
        "language": "it",
        "slug": "alessandro-volta-elettricita-strumenti-costruzione-prova",
        "cover_name": "cerchi-guida-49-alessandro-volta-elettricita-strumenti-costruzione-prova-it-1600x900.webp",
        "cover_sha256": "d8446187798115f01f951d79de8a45d0af081842f69ec208c1307ae410bc4c20",
        "opening_heading": "Una macchina, due conoscenze",
        "index_heading": "## 2. Indice",
        "final_headings": [
            "Fonti e nota editoriale",
            "Prosegui la lettura",
            "Il posto della domanda",
        ],
        "toc_aliases": {},
        "preserve_table_ordinals": True,
        "linked_index": 28,
        "opening_ordinal": 1,
        "workflow_sha256": "dce805c48929a60e88122b5ddd356c0da53c5c6910bbadee3061105ff6e2333f",
        "faq_heading": "FAQ — Domande frequenti su Alessandro Volta",
    },
    "90b54a6c99ba2a5b7d18dd81741ea03698ba02f755cf4ab9ad6885611a057836": {
        "number": 49,
        "language": "en",
        "slug": "alessandro-volta-electricity-instruments-experimental-evidence",
        "cover_name": "cerchi-guida-49-alessandro-volta-electricity-instruments-experimental-evidence-en-1600x900.webp",
        "cover_sha256": "6b94acc70fdbca59b322bbf6646fe4cf91d5413637701c0396a32e0dbcda5896",
        "opening_heading": "One instrument, two kinds of knowledge",
        "index_heading": "## 2. Contents",
        "final_headings": [
            "Sources and editorial note",
            "Continue reading",
            "Where the question belongs",
        ],
        "toc_aliases": {},
        "preserve_table_ordinals": True,
        "linked_index": 28,
        "opening_ordinal": 1,
        "workflow_sha256": "d43ac334e9a3ec128d6652a0a8f509acdeb8ab018fbc7e377c6f4c216aaf1bf3",
        "faq_heading": "FAQ — Frequently asked questions about Alessandro Volta",
        "anchor_aliases": {
            "1-one-instrument-two-kinds-of-knowledge": "introduction",
            "27-sources-and-editorial-note": "sources",
        },
    },
    "ac77acf46e7275f125ea0a30491e47ef074ec201f9a4faef50be415e9eb16449": {
        "number": 50,
        "language": "it",
        "slug": "gilbert-simondon-genesi-oggetti-cultura-tecnica",
        "cover_name": "cerchi-guida-50-gilbert-simondon-genesi-oggetti-cultura-tecnica-it-1600x900.webp",
        "cover_sha256": "0ade3a6fb69dcaab53e971cc82950fefc98a38615c16948835c7ab92cffea001",
        "opening_heading": "Introduzione — La forma che lavora",
        "index_heading": "## Indice",
        "final_headings": [
            "Fonti e copyright",
            "Il pensiero in dialogo — Saggi di Alessandro Gentili",
            "Prosegui la lettura — Autori e Triade XVII",
            "Chiusura editoriale",
        ],
        "toc_aliases": {},
        "preserve_table_ordinals": True,
        "h2_subtitle": True,
    },
    "5625ee9d0db86600a4540f784ed92187773bf116296238ec753f0ba28003ffc8": {
        "number": 50,
        "language": "en",
        "slug": "gilbert-simondon-genesis-technical-objects-technical-culture",
        "cover_name": "cerchi-guida-50-gilbert-simondon-genesis-technical-objects-technical-culture-en-1600x900.webp",
        "cover_sha256": "8fe5759acde71d03ffa0904770bad92629ecb7ac2f2b72c6c40680aafb0f50a8",
        "opening_heading": "Introduction — Form at Work",
        "index_heading": "## Contents",
        "final_headings": [
            "Sources and copyright",
            "Thought in dialogue — Essays by Alessandro Gentili",
            "Further reading — Authors and Triad XVII",
            "Closing reflection",
        ],
        "toc_aliases": {},
        "preserve_table_ordinals": True,
        "h2_subtitle": True,
    },
    "f1f84c6e94cf2abb7df1ecf38ec492d87885b1c117857d4ffd781c636e4118dd": {
        "number": 51,
        "language": "it",
        "slug": "ivan-illich-strumenti-autonomia-monopolio-radicale",
        "cover_name": "cerchi-guida-51-ivan-illich-strumenti-autonomia-monopolio-radicale-it-1600x900.webp",
        "cover_sha256": "45e331f5f574251e4f264925ea5c1d9f56d1fad8a559d7bd267795aec3437ea0",
        "opening_heading": "Introduzione — La città dopo l’automobile",
        "index_heading": "## Indice della guida",
        "final_headings": [
            "Fonti e riferimenti",
            "Il pensiero in dialogo",
            "Prosegui la lettura",
            "La durata di una possibilità",
        ],
        "toc_aliases": {},
        "preserve_table_ordinals": True,
        "linked_index": 34,
    },
    "c8e0ceb58185033b1534827d2dd301a11fa87dac325b8dff97420262509230a7": {
        "number": 51,
        "language": "en",
        "slug": "ivan-illich-tools-autonomy-radical-monopoly",
        "cover_name": "cerchi-guida-51-ivan-illich-tools-autonomy-radical-monopoly-en-1600x900.webp",
        "cover_sha256": "951e08e7a473664a20befba29697127e3a2693f697b912ae0cc1d310251362f2",
        "opening_heading": "Introduction — The city after the automobile",
        "index_heading": "## Contents",
        "final_headings": [
            "Sources and references",
            "Thinking in dialogue",
            "Further reading",
            "How long a possibility lasts",
        ],
        "toc_aliases": {},
        "preserve_table_ordinals": True,
        "linked_index": 34,
        "anchor_aliases": {
            "sources-and-references": "sources",
        },
    },
}


# Triad XVIII EN profiles bind the approved closing sections to the exact
# manuscript, canonical guide identity and original cover.
TRIAD18_APPROVED = {
    "d6b935932c0aadcee6ac25fd1d6fd8d6deae4b9ff1b7aa55eee3756f88fa1912": {
        "number": 52,
        "language": "en",
        "slug": "benedict-of-nursia-search-for-god-life-in-common",
        "cover_name": "cerchi-guida-52-benedict-of-nursia-en-1600x900.webp",
        "cover_sha256": "896f07998b44e0140372ff377f2a7182a812edf808826e02acea967edd51a3bb",
        "final_headings": [
            "Thought in dialogue",
            "Sources and copyright",
            "Further reading",
            "Closing reflection",
        ],
        "toc_aliases": {},
    },
    "b987057d6d9c71dc1de5f172f9bc6834ebbe740c2ff286a68f8cf0ebdd76f9d3": {
        "number": 53,
        "language": "en",
        "slug": "francis-of-assisi-search-that-strips-itself-bare",
        "cover_name": "cerchi-guida-53-francis-of-assisi-en-1600x900.webp",
        "cover_sha256": "620f456ba529910faf026cb525e965df680bcdaf9ab8b1cd674d72401927bef9",
        "final_headings": [
            "Thought in dialogue",
            "Sources and copyright",
            "Further reading",
            "Editorial conclusion",
        ],
        "toc_aliases": {},
    },
    "ebc185363de3fe2fe6ea603f39991e16ab635918bb96cb9de9cd6d4f47f163e1": {
        "number": 54,
        "language": "en",
        "slug": "saint-sylvester-guzzolini",
        "cover_name": "cerchi-guida-54-saint-sylvester-guzzolini-en-1600x900.webp",
        "cover_sha256": "616cf2b31aaae1d3c7ddc6faad4a674cd3051c5e8500527c8b75e562a1dff823",
        "final_headings": [
            "Thought in dialogue",
            "Sources and copyright",
            "Further reading",
            "Editorial conclusion",
        ],
        "toc_aliases": {},
    },
}


def approved_source_profile(source):
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    return (TRIAD14_APPROVED.get(digest) or TRIAD15_APPROVED.get(digest)
            or TRIAD16_APPROVED.get(digest) or TRIAD17_APPROVED.get(digest)
            or TRIAD18_APPROVED.get(digest))


def source_text(source):
    text = source.read_text(encoding="utf-8")
    # Only these hash-pinned masters may exclude their original YAML workflow
    # frontmatter. No derived or changed manuscript acquires an exception.
    profile = approved_source_profile(source)
    if profile and profile["number"] in {40, 41, 42} and text.startswith("---\n"):
        text = re.sub(r"\A---\n.*?\n---\n", "", text, count=1, flags=re.S)
    if profile and "internal_comments" in profile:
        text, removed = re.subn(r"(?m)^[ \t]*<!--.*?-->[ \t]*(?=\n|\Z)", "", text, flags=re.S)
        if removed != profile["internal_comments"]:
            raise ValueError("pinned manuscript internal comments do not match the approved layout")
    if profile and "internal_workflow_line" in profile:
        # Preserve the frozen source and leave credits to the Atlas byline.
        lines = text.splitlines(keepends=True)
        if len(lines) < 4 or lines[3] != profile["internal_workflow_line"] + "\n":
            raise ValueError("pinned manuscript workflow line does not match the approved layout")
        del lines[3]
        text = "".join(lines)
    if profile and "workflow_sha256" in profile:
        # Volta has one approved archival blockquote at line seven. Pin the
        # exact UTF-8 bytes including the line ending and reject ambiguity.
        lines = source.read_bytes().splitlines(keepends=True)
        matches = [i for i, line in enumerate(lines)
                   if hashlib.sha256(line).hexdigest() == profile["workflow_sha256"]]
        if matches != [6]:
            raise ValueError("pinned Volta workflow line does not match the approved layout")
        del lines[6]
        return b"".join(lines).decode("utf-8")
    return text


def approved_cover_matches(profile, cover, number, language):
    return bool(profile and profile["number"] == number
                and profile["language"] == language
                and cover.name == profile["cover_name"]
                and hashlib.sha256(cover.read_bytes()).hexdigest() == profile["cover_sha256"])


class Node:
    def __init__(self, tag="", attrs=()):
        self.tag = tag
        self.attrs = dict(attrs)
        self.children = []

    def find(self, tag=None, css_class=None):
        for node in walk(self):
            if (tag is None or node.tag == tag) and (css_class is None or css_class in node.attrs.get("class", "").split()):
                yield node


def walk(node):
    yield node
    for child in node.children:
        if isinstance(child, Node):
            yield from walk(child)


def content(node):
    return "".join(content(child) if isinstance(child, Node) else child for child in node.children)


def visible_text(node):
    """Extract readable text with boundaries between HTML blocks and list items."""
    if not isinstance(node, Node):
        return node
    value = "".join(visible_text(child) for child in node.children)
    return f" {value} " if node.tag in {"br", "p", "li", "h1", "h2", "h3", "h4", "blockquote", "td", "th", "tr"} else value


def normalized(value):
    return " ".join(unicodedata.normalize("NFC", unescape(value)).split())


class Tree(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.root = Node()
        self.stack = [self.root]
        self.comments = []
        self.malformed = []
        self.feed(html)
        if len(self.stack) > 1:
            self.malformed.append("unclosed HTML elements")

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs)
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                if index != len(self.stack) - 1:
                    self.malformed.append(f"misnested </{tag}>")
                del self.stack[index:]
                return
        self.malformed.append(f"unmatched </{tag}>")

    def handle_data(self, data):
        self.stack[-1].children.append(data)

    def handle_comment(self, data):
        self.comments.append(data)


def webp_size(path):
    raw = path.read_bytes()
    if len(raw) < 20 or raw[:4] != b"RIFF" or raw[8:12] != b"WEBP" or int.from_bytes(raw[4:8], "little") + 8 != len(raw):
        raise ValueError("cover must be a complete WebP file")
    offset = 12
    while offset + 8 <= len(raw):
        kind = raw[offset:offset + 4]
        length = int.from_bytes(raw[offset + 4:offset + 8], "little")
        data = raw[offset + 8:offset + 8 + length]
        if len(data) != length:
            raise ValueError("truncated WebP chunk")
        if kind == b"VP8X" and len(data) >= 10:
            return int.from_bytes(data[4:7], "little") + 1, int.from_bytes(data[7:10], "little") + 1
        if kind == b"VP8L" and len(data) >= 5 and data[0] == 0x2F:
            bits = int.from_bytes(data[1:5], "little")
            return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
        if kind == b"VP8 " and len(data) >= 10 and data[3:6] == b"\x9d\x01\x2a":
            return int.from_bytes(data[6:8], "little") & 0x3FFF, int.from_bytes(data[8:10], "little") & 0x3FFF
        offset += 8 + length + (length % 2)
    raise ValueError("unsupported WebP image data")


def markdown_plain(value):
    value = re.sub(r"!?\[([^]]+)\]\([^)]+\)", r"\1", value)
    value = re.sub(r"(?<!\w)[*_`~]+|[*_`~]+(?!\w)", "", value)
    return normalized(value)


def manuscript_blocks(lines, *, preserve_table_ordinals=False):
    blocks = []
    for block in re.split(r"\n\s*\n", "\n".join(lines)):
        if block.strip() == "---":
            continue
        clean = []
        for line in block.splitlines():
            line = line.strip()
            if not line or line == "---":
                continue
            table_row = line.startswith("|") and line.endswith("|")
            if "|" in line:
                cells = [cell.strip() for cell in line.strip("|").split("|")]
                if cells and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
                    continue
                line = " ".join(cells)
            if not (preserve_table_ordinals and table_row):
                line = re.sub(r"^\s*(?:#{3,6}\s+|>\s*|[-*+]\s+|\d+[.)]\s+)", "", line)
            clean.append(line)
        value = markdown_plain(" ".join(clean))
        if value:
            blocks.append(value)
    return blocks


def manuscript_opening_heading(line, profile):
    named = profile.get("opening_heading")
    if named:
        ordinal = f'{profile["opening_ordinal"]}. ' if "opening_ordinal" in profile else ""
        return line == f"## {ordinal}{named}"
    return bool(re.fullmatch(r"##\s+(?:Introduzione|Introduction)(?:\s*[—:–-].*)?", line, re.I))


def is_faq_heading(heading, profile):
    return heading == profile.get("faq_heading") or toc_key(heading) in {
        toc_key("FAQ"), toc_key("Domande frequenti"), toc_key("Frequently asked questions")
    }


def manuscript_index(lines, profile):
    """Read the visible index labels and the original fragments, if supplied."""
    entries = []
    supplied = profile.get("linked_index")
    for line in lines:
        if not line.strip() or line.strip() == "---":
            continue
        if supplied:
            match = re.fullmatch(r"\s*- \[(.+)\]\(#([^\s)]+)\)\s*", line)
            if not match:
                raise ValueError("pinned linked index requires a label and local fragment")
            entries.append((markdown_plain(match[1]), unquote(match[2])))
        else:
            match = re.fullmatch(r"\s*(\d+)\.\s+(.+?)\s*", line)
            if not match or int(match[1]) != len(entries) + 1:
                raise ValueError("manuscript index must be a consecutive numbered list")
            entries.append((markdown_plain(match[2]), None))
    if supplied and (len(entries) != supplied or len({anchor for _, anchor in entries}) != supplied):
        raise ValueError("pinned linked index length or fragment uniqueness differs")
    if "opening_ordinal" in profile:
        ordinals = [re.match(r"(\d+)\. ", label) for label, _ in entries]
        if [int(m[1]) if m else None for m in ordinals] != [1, *range(3, 30)]:
            raise ValueError("pinned Volta index ordinals differ")
    if not entries:
        raise ValueError("manuscript index is empty")
    return entries


def manuscript_structure(source):
    """Parse the supported H1, opening, numbered index and H2/H3 guide layout."""
    lines = source_text(source).splitlines()
    profile = approved_source_profile(source) or {}
    allowed_h4 = profile.get("h4_heading")
    if any(re.match(r"^\s*(?:```|~~~|<(?!!--)|#{4,6}\s)", line)
           and not (allowed_h4 and line == f"#### {allowed_h4}") for line in lines):
        raise ValueError("unsupported Markdown structure; human review is required")
    nonblank = [index for index, line in enumerate(lines) if line.strip()]
    if not nonblank or not re.fullmatch(r"# (?!#).+", lines[nonblank[0]]):
        return None
    first = nonblank[0]
    title = markdown_plain(lines[first][2:])
    subtitle_at = next((i for i in range(first + 1, len(lines)) if lines[i].strip()), None)
    if subtitle_at is None:
        raise ValueError("full manuscript needs a subtitle after its H1")
    subtitle_line = lines[subtitle_at].strip()
    h2_subtitle = re.fullmatch(r"## (?!#).+", subtitle_line)
    if h2_subtitle and not profile.get("h2_subtitle"):
        subtitle = markdown_plain(subtitle_line[3:])
        intro_start = subtitle_at + 1
    elif h2_subtitle or re.fullmatch(r"(?:\*\*.+\*\*|\*.+\*|__.+__|_.+_)", subtitle_line):
        subtitle = markdown_plain(subtitle_line[3:] if h2_subtitle else subtitle_line)
        intro_heading_at = next((i for i in range(subtitle_at + 1, len(lines))
                                 if manuscript_opening_heading(lines[i].strip(), profile)), None)
        if intro_heading_at is None:
            raise ValueError("emphasized subtitle needs an explicit Introduzione heading")
        intro_start = intro_heading_at + 1
    else:
        raise ValueError("full manuscript needs an H2 or emphasized subtitle after its H1")
    index_headings = {"## Indice", "## Indice della guida", "## Contents", "## Guide contents"}
    if "index_heading" in profile:
        index_headings = {profile["index_heading"]}
    indexes = [i for i in range(subtitle_at + 1, len(lines)) if lines[i].strip() in index_headings]
    if len(indexes) != 1:
        raise ValueError("full manuscript needs exactly one numbered contents section")
    index_at = indexes[0]
    contents_first = index_at < intro_start
    if contents_first:
        # Olivetti EN36: Contents → explicit Introduction → numbered body.
        # Recognise the two boundaries without moving or consuming prose.
        h2_before_opening = [i for i in range(subtitle_at + 1, intro_start) if re.match(r"^## (?!#)", lines[i])]
        if h2_before_opening != [index_at, intro_start - 1]:
            raise ValueError("contents-first layout needs Contents immediately followed by Introduction")
        if not re.fullmatch(r"##\s+(?:Introduzione|Introduction)(?:\s*[—:–-].*)?", lines[intro_start - 1], re.I):
            raise ValueError("contents-first layout needs an explicit Introduction")
        first_section = next((i for i in range(intro_start, len(lines)) if re.match(r"^## (?!#)", lines[i])), None)
        index_lines = lines[index_at + 1:intro_start - 1]
        intro = manuscript_blocks(lines[intro_start:first_section])
    else:
        # A named opening follows edition/byline lines that are part of the source.
        intro = manuscript_blocks(lines[intro_start:index_at])
        if "opening_heading" in profile:
            intro = manuscript_blocks(lines[subtitle_at + 1:intro_start - 1]) + intro
        first_section = next((i for i in range(index_at + 1, len(lines)) if re.match(r"^## (?!#)", lines[i])), None)
        index_lines = lines[index_at + 1:first_section]
    if first_section is None:
        raise ValueError("full manuscript has no guide sections after the index")
    # An explicit opening subtitle repeats the H1 subtitle field. Recognise it
    # in either legitimate layout and require the remaining prose unchanged.
    opening_lines = [line.strip() for line in lines[intro_start:first_section if contents_first else index_at] if line.strip()]
    if opening_lines and re.fullmatch(r"(?:\*[^*]+\*|_[^_]+_)", opening_lines[0]) and markdown_plain(opening_lines[0]) == subtitle:
        intro = intro[1:]
    if contents_first and not intro:
        raise ValueError("contents-first layout needs nonempty introductory prose")
    entries = manuscript_index(index_lines, profile)
    if "opening_ordinal" in profile:
        opening_label, _ = entries.pop(0)
        if re.sub(r"^1\. ", "", opening_label) != profile["opening_heading"]:
            raise ValueError("pinned Volta index opening label differs")
    index = [re.sub(r"^\d+[.)]\s*", "", label) if profile.get("linked_index") else label
             for label, _ in entries]
    sections = []
    preserve_table_ordinals = profile.get("preserve_table_ordinals", False)
    starts = [i for i in range(first_section, len(lines)) if re.match(r"^## (?!#)", lines[i])]
    for start, end in zip(starts, starts[1:] + [len(lines)]):
        heading = markdown_plain(lines[start][3:])
        heading = re.sub(r"^\d+[.)]\s*", "", heading)
        body_lines = lines[start + 1:end]
        subheadings = [markdown_plain(line[4:]) for line in body_lines if re.match(r"^### (?!#)", line)]
        if allowed_h4:
            # Keep H4 distinct from H3 in the ordered heading comparison.
            subheadings = [markdown_plain(line[4:]) if line.startswith("### ")
                           else "#### " + markdown_plain(line[5:])
                           for line in body_lines if line.startswith(("### ", "#### "))]
        if allowed_h4 and heading == "FAQ":
            questions = []
            for block in re.split(r"\n\s*\n", "\n".join(body_lines).strip()):
                match = re.fullmatch(r"\*\*([^*]+\?)\*\* (\S[^\n]*)", block)
                if not match:
                    raise ValueError("Campanella FAQ needs a bold question followed by its inline answer")
                questions.append(markdown_plain(match[1]))
            if len(questions) != 12 or len(set(questions)) != 12:
                raise ValueError("Campanella FAQ needs its twelve distinct questions")
            subheadings = questions
        elif is_faq_heading(heading, profile):
            # Some definitive manuscripts use isolated, fully bold numbered
            # questions. Interpret those as semantic H3 without altering any
            # source block, and never infer headings outside the FAQ section.
            bold_questions = []
            for offset, line in enumerate(body_lines):
                stripped = line.strip()
                if (not re.match(r"^(?:\*\*|__)\d+[.)]\s", stripped)
                        or not re.search(r"\?(?:\*\*|__)$", stripped)):
                    continue
                # Merloni EN35 uses a single emphasis span inside one bold
                # question. Accept balanced inline emphasis, never a partial
                # outer marker, nested strong text or a multiline question.
                match = re.fullmatch(r"(\*\*|__)([1-9]\d*)\. ((?:[^*_\n]|\*[^*_\n]+\*|_[^*_\n]+_)+\?)\1", stripped)
                if (not match or not match.group(3).strip(" ?")
                        or (offset and body_lines[offset - 1].strip())
                        or (offset + 1 < len(body_lines) and body_lines[offset + 1].strip())):
                    raise ValueError("FAQ bold question must be a complete isolated numbered question")
                if int(match.group(2)) != len(bold_questions) + 1:
                    raise ValueError("FAQ bold questions must be numbered consecutively from 1")
                bold_questions.append((offset, markdown_plain(stripped)))
            if bold_questions:
                if subheadings:
                    raise ValueError("mixed H3 and bold FAQ questions require human review")
                for (offset, _), boundary in zip(bold_questions, [p for p, _ in bold_questions[1:]] + [len(body_lines)]):
                    if not manuscript_blocks(body_lines[offset + 1:boundary]):
                        raise ValueError("FAQ bold question needs a nonempty answer")
                subheadings = [question for _, question in bold_questions]
        sections.append((heading, subheadings, manuscript_blocks(
            body_lines, preserve_table_ordinals=preserve_table_ordinals)))
    return title, subtitle, intro, index, sections


def toc_key(value):
    value = unicodedata.normalize("NFC", unescape(value)).casefold()
    value = value.replace("’", "'").replace("‘", "'").replace("ʼ", "'")
    value = re.sub(r"\s*[:—–-]\s*", " — ", value)
    return " ".join(value.split())


def editorial_text_key(value):
    return normalized(value).replace("’", "'").replace("‘", "'").replace("ʼ", "'")


def toc_label_matches(label, heading, approved_profile=None):
    if approved_profile and approved_profile["toc_aliases"].get(normalized(label)) == normalized(heading):
        return True
    label_key, heading_key = toc_key(label), toc_key(heading)
    if label_key == heading_key:
        return True
    if label_key in {toc_key("FAQ"), toc_key("Domande frequenti"), toc_key("Frequently asked questions")} and heading_key in {toc_key("FAQ"), toc_key("Domande frequenti"), toc_key("Frequently asked questions")}:
        return True
    alias_heading = next((expected for alias, expected in EDITORIAL_TOC_ALIASES.items()
                          if toc_key(alias) == label_key), None)
    if alias_heading is not None:
        return heading_key == toc_key(alias_heading)
    return heading_key.startswith(label_key + " — ") and bool(heading_key[len(label_key) + 3:].strip())


def final_headings_valid(headings, language="it", approved_profile=None):
    """Check final sections without accepting omissions or premature endings.

    >>> close = "Editorial conclusion — The future enters the accounts"
    >>> end = ["Sources and copyright", "Continue reading", close]
    >>> final_headings_valid(end, "en")
    True
    >>> final_headings_valid(["Sources", "Continue reading", "Editorial conclusion"], "en")
    True
    >>> final_headings_valid(["Sources and methodological notes", "Copyright", "Continue reading", close], "en")
    True
    >>> final_headings_valid(["Sources and copyright", "Continue reading", "Editorial close — Test"], "en")
    True
    >>> final_headings_valid(["Fonti", "Prosegui la lettura", "Chiusura editoriale"], "it")
    True
    >>> final_headings_valid(end[1:], "en")
    False
    >>> final_headings_valid([end[1], end[0], end[2]], "en")
    False
    >>> final_headings_valid([end[0], end[0], *end[1:]], "en")
    False
    >>> final_headings_valid([close, "Main argument", *end], "en")
    False
    >>> final_headings_valid(["Sources and methodological notes", "Continue reading", close], "en")
    False
    >>> final_headings_valid(["Sources", "Continue reading", "Editorial conclusion —   "], "en")
    False
    """
    if approved_profile and approved_profile["language"] == language:
        expected = approved_profile["final_headings"]
        if (approved_profile in TRIAD18_APPROVED.values()
                or approved_profile["number"] in {43, 44, 45, 46, 47, 48, 49, 50, 51}):
            return (list(headings[-len(expected):]) == expected
                    and not any(heading in expected for heading in headings[:-len(expected)]))
        if list(headings[-3:]) == expected:
            return True
    if language == "en":
        # Normalize the approved English title before every final-order check.
        headings = ["Closing" if re.fullmatch(r"Editorial conclusion(?: — \S(?:.*\S)?)?", h)
                    else h for h in headings]
    if language == "en" and any(heading in {"Sources and methodological notes", "Copyright"} for heading in headings):
        if len(headings) < 4:
            return False
        sources, copyright_heading, progress, closing = headings[-4:]
        return (not any(heading in {"Sources", "Sources and copyright", "Sources, method and copyright",
                                   "Sources and methodological notes", "Copyright", "Continue reading"}
                        or re.match(r"^(?:Editorial closing|Editorial close|Closing)(?=$| — )", heading)
                        for heading in headings[:-4])
                and sources == "Sources and methodological notes"
                and copyright_heading == "Copyright"
                and progress == "Continue reading"
                and (closing == "Closing"
                     or bool(re.fullmatch(r"Closing — [^—]+", closing))))
    if language == "it" and any(heading in {"Fonti e note di metodo", "Copyright"} for heading in headings):
        if len(headings) < 4:
            return False
        fonts, copyright_heading, progress, closing = headings[-4:]
        return (not any(heading in {"Fonti", "Fonti e copyright", "Fonti, metodo e copyright",
                                   "Fonti e note di metodo", "Copyright", "Prosegui la lettura"}
                        or heading == "Chiusura editoriale"
                        or heading.startswith("Chiusura editoriale — ") for heading in headings[:-4])
                and fonts == "Fonti e note di metodo"
                and copyright_heading == "Copyright"
                and progress == "Prosegui la lettura"
                and (closing == "Chiusura editoriale"
                     or bool(re.fullmatch(r"Chiusura editoriale — [^—]+", closing))))
    if language == "en":
        headings = [{"Sources": "Fonti", "Sources and copyright": "Fonti e copyright", "Sources, method and copyright": "Fonti, metodo e copyright", "Continue reading": "Prosegui la lettura"}.get(h, re.sub(r"^(?:Editorial closing|Editorial close|Closing)(?=$| — )", "Chiusura editoriale", h)) for h in headings]
    if len(headings) < 3:
        return False
    fonts, progress, closing = headings[-3:]
    return (not any(heading in {"Fonti", "Fonti e copyright", "Fonti, metodo e copyright", "Prosegui la lettura"}
                    or heading == "Chiusura editoriale"
                    or heading.startswith("Chiusura editoriale — ") for heading in headings[:-3])
            and fonts in {"Fonti", "Fonti e copyright", "Fonti, metodo e copyright"}
            and progress == "Prosegui la lettura"
            and (closing == "Chiusura editoriale"
                 or bool(re.fullmatch(r"Chiusura editoriale — [^—]+", closing))))


def validate(page, cover, source, root, mode="DRAFT", release_guides=(), report=None, *, historical_html=None):
    errors = []
    report = report if report is not None else []

    def require(ok, message):
        if not ok:
            errors.append(message)

    slug = page.parent.name
    is_english = page.parent.parent.name == "guides" and page.parent.parent.parent.name == "cerchi" and page.parent.parent.parent.parent.name == "en"
    language = "en" if is_english else "it"
    guide_directory = "en/cerchi/guides" if is_english else "cerchi/guide"
    hub_path = "en/cerchi/" if is_english else "cerchi/"
    triads_path = "en/cerchi/triads/" if is_english else "cerchi/triadi/"
    hub_label = "Circles of Ink hub" if is_english else "Hub Cerchi d’inchiostro"
    toc_title = "In this guide" if is_english else "Indice della guida"
    require(mode in MODES, f"mode must be one of {', '.join(sorted(MODES))}")
    require(page.name == "index.html" and page.parent.parent.parent.name == "cerchi" and page.parent.parent.name == ("guides" if is_english else "guide") and bool(SLUG.fullmatch(slug)), "page must be cerchi/guide/<unique-slug>/index.html")
    existing = root / guide_directory / slug / "index.html"
    require(not existing.exists() or existing.resolve() == page.resolve(), f"slug already published: {slug}")
    for label, path in (("page", page), ("cover", cover), ("source", source)):
        require(path.is_file(), f"{label} not found: {path}")
    if not all(path.is_file() for path in (page, cover, source)):
        return errors

    approved_profile = approved_source_profile(source)
    html = page.read_text(encoding="utf-8") if historical_html is None else historical_html
    tree = Tree(html)
    nodes = list(walk(tree.root))
    atlas = any(node.tag == "body" and {"international-atlas", "atlas-guide"}.issubset(node.attrs.get("class", "").split()) for node in nodes)
    require(not tree.malformed, "malformed HTML: " + ", ".join(tree.malformed))
    ids = [node.attrs["id"] for node in nodes if "id" in node.attrs]
    require(len(ids) == len(set(ids)), "duplicate HTML IDs")
    require(not tree.comments and not re.search(r"\b(?:TODO|PLACEHOLDER|NOME AUTORE|Guida NN|Lorem ipsum|sezione-uno)\b", html, re.I), "template placeholder or HTML comment remains")
    canonical = BASE + f"{guide_directory}/{slug}/"
    sitemap = root / "sitemap.xml"
    sitemap_text = sitemap.read_text(encoding="utf-8") if sitemap.is_file() else ""
    sitemap_urls = {normalized(unescape(item)) for item in re.findall(r"<loc>\s*(.*?)\s*</loc>", sitemap_text, re.I | re.S)}
    if mode == "DRAFT":
        require(canonical not in sitemap_urls, "DRAFT candidate must remain absent from the public sitemap")
        report.append(f"PUBLICATION STATUS: NON PUBBLICATA (DRAFT; {canonical} absent from sitemap)")
    elif mode == "PUBLICATION":
        require(canonical in sitemap_urls, "PUBLICATION candidate canonical must be included in sitemap")

    release_urls = set()
    for value in release_guides:
        url = urljoin(BASE, value)
        parsed = urlsplit(url)
        local = root / unquote(parsed.path).lstrip("/")
        if parsed.path.endswith("/"):
            local = local / "index.html"
        require(parsed.netloc == "alessandro-gentili.it" and parsed.path.startswith(("/cerchi/guide/", "/en/cerchi/guides/")) and local.is_file(), f"release guide must be an existing local guide URL: {value}")
        release_urls.add(url if url.endswith("/") else url + "/")

    def one(tag, attr, value):
        found = [node for node in nodes if node.tag == tag and node.attrs.get(attr) == value]
        require(len(found) == 1, f"expected one {tag}[{attr}={value}]")
        return found[0] if len(found) == 1 else None

    titles = [node for node in nodes if node.tag == "title"]
    require(len(titles) == 1 and bool(normalized(content(titles[0])) if titles else ""), "missing or duplicate meta title")
    description = one("meta", "name", "description")
    canonical_node = one("link", "rel", "canonical")
    require(bool(description and normalized(description.attrs.get("content", ""))), "missing meta description")
    require(bool(canonical_node and canonical_node.attrs.get("href") == canonical), "canonical must self-reference the candidate URL")
    for prop, expected in (("og:url", canonical), ("twitter:url", canonical)):
        node = one("meta", "property" if prop.startswith("og:") else "name", prop)
        require(bool(node and node.attrs.get("content") == expected), f"{prop} must match the self-canonical URL")
    require(not any(node.tag == "meta" and node.attrs.get("name") == "robots" and "noindex" in node.attrs.get("content", "").lower() for node in nodes), "public guide must not have noindex")
    require(any(node.tag == "header" and "site-header" in node.attrs.get("class", "").split() for node in nodes), "shared site header missing")
    require(any(node.tag == "footer" and "footer" in node.attrs.get("class", "").split() for node in nodes), "shared site footer missing")
    header = next((node for node in nodes if node.tag == "header" and "site-header" in node.attrs.get("class", "").split()), None)
    require(bool(header and any(n.tag == "nav" and "primary-nav" in n.attrs.get("class", "").split() for n in walk(header))
            and any(n.tag == "ul" and "primary-nav-list" in n.attrs.get("class", "").split() for n in walk(header))), "shared primary navigation structure missing")
    if header:
        require(any(n.tag == "a" and "brand" in n.attrs.get("class", "").split() for n in walk(header)), "shared brand link missing from primary navigation")
        nav_lists = [n for n in walk(header) if n.tag == "ul" and "primary-nav-list" in n.attrs.get("class", "").split()]
        if nav_lists:
            nav_items = [n for n in nav_lists[0].children if isinstance(n, Node) and n.tag == "li"]
            require(bool(nav_items) and all("primary-nav-item" in n.attrs.get("class", "").split() for n in nav_items), "primary navigation items need .primary-nav-item")
            nav_links = [n for n in walk(nav_lists[0]) if n.tag == "a"]
            require(bool(nav_links) and all({"primary-nav-link", "primary-nav-dropdown-link"}.intersection(n.attrs.get("class", "").split()) for n in nav_links), "primary navigation links need the established primary-nav link classes")
    footer = next((node for node in nodes if node.tag == "footer" and "footer" in node.attrs.get("class", "").split()), None)
    require(bool(footer and any(n.tag == "nav" and "footer-nav" in n.attrs.get("class", "").split() for n in walk(footer))), "shared footer navigation structure missing")
    stylesheet_path = root / "assets/style.css"
    stylesheet_text = stylesheet_path.read_text(encoding="utf-8") if stylesheet_path.is_file() else ""
    for selector in (".guide-page-main .guide-index", ".guide-page-main .guide-body",
                     ".guide-page-main .guide-section", ".guide-page-main .guide-section h2",
                     ".guide-page-main .guide-section h3", ".guide-page-main .guide-toc",
                     ".guide-page-main .guide-toc a", ".actions", ".btn,.btn-secondary"):
        require(selector in stylesheet_text, f"shared stylesheet is missing required guide selector: {selector}")
    require(any(node.tag == "link" and node.attrs.get("rel") == "stylesheet" and urljoin(canonical, node.attrs.get("href", "")) == BASE + "assets/style.css" for node in nodes), "shared stylesheet missing")
    require(any(node.tag == "script" and urljoin(canonical, node.attrs.get("src", "")) == BASE + "assets/script.js" for node in nodes), "shared script missing")

    cover_url = BASE + f"assets/img/cerchi/{cover.name}"
    for key, expected in {"og:type": "article", "og:title": None, "og:description": None, "og:image": cover_url}.items():
        node = one("meta", "property", key)
        require(bool(node and (node.attrs.get("content") == expected if expected else normalized(node.attrs.get("content", "")))), f"invalid {key}")
        if key == "og:title" and node and titles:
            require(node.attrs.get("content") == normalized(content(titles[0])), "og:title must match meta title")
        if key == "og:description" and node and description:
            require(node.attrs.get("content") == description.attrs.get("content"), "og:description must match meta description")
    for key, expected in {"twitter:card": "summary_large_image", "twitter:title": None, "twitter:description": None, "twitter:image": cover_url}.items():
        node = one("meta", "name", key)
        require(bool(node and (node.attrs.get("content") == expected if expected else normalized(node.attrs.get("content", "")))), f"invalid {key}")
        if key == "twitter:title" and node and titles:
            require(node.attrs.get("content") == normalized(content(titles[0])), "twitter:title must match meta title")
        if key == "twitter:description" and node and description:
            require(node.attrs.get("content") == description.attrs.get("content"), "twitter:description must match meta description")

    mains = [node for node in nodes if node.tag == "main"]
    require(len(mains) == 1, "expected one main element")
    if len(mains) != 1:
        return errors
    main = mains[0]
    main_nodes = list(walk(main))
    require({"page", "guide-page-main"}.issubset(set(main.attrs.get("class", "").split())), "main needs .page and .guide-page-main")
    heroes = list(main.find(css_class="hero"))
    require(len(heroes) == 1, "expected one compact hero")
    require(len(list(main.find(css_class="guide-hero"))) == 1, "hero needs .guide-hero")
    h1s = [node for node in main_nodes if node.tag == "h1"]
    require(len(h1s) == 1 and bool(normalized(content(h1s[0])) if h1s else ""), "expected one nonempty H1")
    number = None
    if len(heroes) == 1:
        eyebrow = list(heroes[0].find(css_class="eyebrow"))
        match = re.fullmatch(r"Guide (\d+) · Circles of Ink" if is_english else r"Guida (\d+) · Cerchi d’inchiostro", normalized(content(eyebrow[0]))) if len(eyebrow) == 1 else None
        require(bool(match), "hero eyebrow must be 'Guida NN · Cerchi d’inchiostro'")
        number = int(match.group(1)) if match else None
        if number is not None:
            for published in (root / guide_directory).glob("*/index.html"):
                if published.resolve() == page:
                    continue
                published_number = re.search(r"Guide\s+(\d+)\s*·\s*Circles of Ink" if is_english else r"Guida\s+(\d+)\s*·\s*Cerchi d.inchiostro", published.read_text(encoding="utf-8"))
                if published_number and int(published_number.group(1)) == number:
                    errors.append(f"guide number already published: {number}")
                    break
        leads = [node for node in heroes[0].find("p") if node not in eyebrow and not list(node.find("a"))]
        title_only = atlas and heroes[0].attrs.get("data-atlas-hero") == "title-only"
        if title_only:
            require(not leads, "title-only Atlas hero must not duplicate the title with a lead")
        else:
            require(len(leads) == 1 and 1 <= len(normalized(content(leads[0]))) <= 100, "hero needs one short lead (about 90 characters)")
            require(bool(leads and "lead" in leads[0].attrs.get("class", "").split()), "hero lead needs .lead")
        actions = [node for node in heroes[0].find(css_class="actions")]
        require(len(actions) == 1, "hero CTA wrapper needs .actions")
        hero_links = list(heroes[0].find("a"))
        require(len([link for link in hero_links if "btn" in link.attrs.get("class", "").split()]) == 1
                and len([link for link in hero_links if "btn-secondary" in link.attrs.get("class", "").split()]) == 1,
                "hero CTAs need .btn and .btn-secondary")
        require(len(hero_links) == 2 and normalized(content(hero_links[0])) == hub_label and urljoin(canonical, hero_links[0].attrs.get("href", "")) == BASE + hub_path, "hero needs the Hub CTA and one secondary CTA")
        if len(hero_links) == 2:
            second_url = urljoin(canonical, hero_links[1].attrs.get("href", ""))
            require(second_url == BASE + triads_path or second_url.startswith(BASE + guide_directory + "/"), "secondary hero CTA must point to Triadi or an existing guide")

    if number in {40, 41, 42, 43, 44, 45, 46, 47, 48}:
        triad = (number - 1) // 3 + 1
        require(bool(approved_profile and approved_profile["number"] == number
                     and approved_profile["language"] == language),
                f"Triad {triad} requires the hash-pinned original approved master")
        require(approved_cover_matches(approved_profile, cover, number, language),
                f"Triad {triad} cover must match the approved original filename and SHA-256")
    if approved_profile and approved_profile["number"] in {43, 44, 45, 46, 47, 48}:
        require(approved_profile["number"] == number and approved_profile["language"] == language,
                f"Triad {(approved_profile['number'] - 1) // 3 + 1} master must match its guide number and language")
    xviii_profile = approved_profile in TRIAD18_APPROVED.values()
    xviii_en = (xviii_profile or (is_english and number in {52, 53, 54})
                or any(p["slug"] == slug for p in TRIAD18_APPROVED.values()))
    if xviii_en:
        require(atlas and xviii_profile
                and approved_profile["slug"] == slug and approved_profile["number"] == number
                and approved_profile["language"] == language,
                "Triad XVIII requires the hash-pinned master at its approved number, language and path")
        require(approved_cover_matches(approved_profile, cover, number, language),
                "Triad XVIII cover must match the approved original filename and SHA-256")
    xvii = (number in {49, 50, 51}
            or (not xviii_profile and (approved_profile or {}).get("slug") is not None)
            or any(p["slug"] == slug for p in TRIAD17_APPROVED.values()))
    if xvii:
        require(bool(atlas and approved_profile and approved_profile.get("slug") == slug
                     and approved_profile["number"] == number and approved_profile["language"] == language),
                "Triad XVII requires the hash-pinned master at its approved number, language and path")
        require(approved_cover_matches(approved_profile, cover, number, language),
                "Triad XVII cover must match the approved original filename and SHA-256")
    name_match = COVER_NAME.fullmatch(cover.name)
    require(bool(name_match and number is not None and int(name_match.group(1)) == number)
            or (number == 41 and approved_cover_matches(approved_profile, cover, number, language)), "cover filename must use the standard guide number and 1600x900 WebP naming")
    try:
        require(webp_size(cover) == (1600, 900), "cover must be a genuine 1600x900 WebP")
    except ValueError as error:
        errors.append(str(error))
    images = [node for node in main_nodes if node.tag == "img"]
    require(bool(images), "visible cover image missing")
    if images:
        image = images[0]
        require(urljoin(canonical, image.attrs.get("src", "")) == cover_url, "visible cover does not match supplied WebP")
        require(len(normalized(image.attrs.get("alt", ""))) >= 20, "cover needs descriptive alt text")
        require(image.attrs.get("width") == "1600" and image.attrs.get("height") == "900", "cover HTML dimensions must be 1600x900")

    schemas = {}
    for script in [node for node in nodes if node.tag == "script" and node.attrs.get("type") == "application/ld+json"]:
        try:
            value = json.loads(content(script))
            schema_type = value.get("@type")
            require(isinstance(schema_type, str) and schema_type not in schemas, "duplicate or missing JSON-LD @type")
            if isinstance(schema_type, str):
                schemas[schema_type] = value
        except (json.JSONDecodeError, AttributeError) as error:
            errors.append(f"invalid JSON-LD: {error}")
    article = schemas.get("Article", {})
    breadcrumb = schemas.get("BreadcrumbList", {})
    require(bool(article and article.get("url") == canonical and article.get("mainEntityOfPage") == canonical and normalized(article.get("headline", ""))), "Article JSON-LD missing or inconsistent")
    html_languages = [node.attrs.get("lang", "") for node in nodes if node.tag == "html"]
    html_language = html_languages[0] if len(html_languages) == 1 else ""
    schema_language = article.get("inLanguage", "") if isinstance(article, dict) else ""
    require(bool(re.fullmatch(r"[a-z]{2}(?:-[A-Z]{2})?", html_language)), "html element needs a valid lang attribute")
    require(bool(article.get("@context") == "https://schema.org" and normalized(article.get("description", ""))
                 and schema_language.split("-")[0].lower() == html_language.split("-")[0].lower()),
            "Article JSON-LD needs context, description and an inLanguage matching the document language")
    alternates = [node for node in nodes if node.tag == "link" and node.attrs.get("rel") == "alternate" and node.attrs.get("hreflang")]
    alternate_by_lang = {node.attrs.get("hreflang"): node.attrs.get("href") for node in alternates}
    document_language = html_language.split("-")[0].lower()
    require(document_language == language, "document language must match its IT/EN guide path")
    if alternates and document_language in {"it", "en"}:
        require(alternate_by_lang.get(document_language) == canonical,
                f"{document_language} hreflang must self-reference the guide canonical")
    for alternate in alternates:
        hreflang = alternate.attrs.get("hreflang", "").lower()
        alternate_url = alternate.attrs.get("href", "")
        if hreflang == "x-default":
            require(alternate_url in {canonical, alternate_by_lang.get("it")}, "x-default must point to the self-canonical or actual Italian counterpart")
            continue
        parsed_alternate = urlsplit(alternate_url)
        require(parsed_alternate.netloc == "alessandro-gentili.it", f"hreflang target must use the canonical site: {alternate_url}")
        if parsed_alternate.netloc == "alessandro-gentili.it":
            alternate_path = unquote(parsed_alternate.path)
            alternate_file = page if alternate_url.rstrip("/") == canonical.rstrip("/") else root / alternate_path.lstrip("/")
            if alternate_path.endswith("/"):
                alternate_file = alternate_file / "index.html" if alternate_file != page else page
            require(alternate_file.is_file(), f"hreflang target does not exist locally: {alternate_url}")
            if alternate_file.is_file() and alternate_file != page:
                alternate_tree = Tree(alternate_file.read_text(encoding="utf-8"))
                alternate_nodes = list(walk(alternate_tree.root))
                canonical_values = [n.attrs.get("href") for n in alternate_nodes if n.tag == "link" and n.attrs.get("rel") == "canonical"]
                target_langs = [n.attrs.get("lang", "").split("-")[0].lower() for n in alternate_nodes if n.tag == "html"]
                require(len(canonical_values) == 1 and canonical_values[0] == alternate_url,
                        f"hreflang target must self-canonicalize: {alternate_url}")
                require(len(target_langs) == 1 and target_langs[0] == hreflang.split("-")[0],
                        f"hreflang target language does not match {hreflang}: {alternate_url}")
                returned_alternates = {n.attrs.get("hreflang"): n.attrs.get("href") for n in alternate_nodes
                                       if n.tag == "link" and n.attrs.get("rel") == "alternate" and n.attrs.get("hreflang")}
                require(returned_alternates.get(document_language) == canonical,
                        f"hreflang relation is not reciprocal: {alternate_url}")
    require(bool(isinstance(article.get("author"), dict) and article["author"].get("name") == "Alessandro Gentili"), "Article JSON-LD author must be Alessandro Gentili")
    require(bool(isinstance(article.get("publisher"), dict) and normalized(article["publisher"].get("name", ""))), "Article JSON-LD publisher missing")
    article_image = article.get("image") if isinstance(article, dict) else None
    image_url = article_image.get("url") if isinstance(article_image, dict) else article_image
    require(image_url == cover_url, "Article JSON-LD image must match the cover")
    if isinstance(article_image, dict):
        require(article_image.get("width") == 1600 and article_image.get("height") == 900, "Article JSON-LD image dimensions must be 1600x900")
    crumbs = breadcrumb.get("itemListElement", []) if isinstance(breadcrumb, dict) else []
    require(isinstance(crumbs, list) and len(crumbs) >= 3 and isinstance(crumbs[-1], dict) and crumbs[-1].get("item") == canonical, "BreadcrumbList JSON-LD missing or inconsistent")
    if isinstance(crumbs, list) and len(crumbs) >= 3 and all(isinstance(item, dict) for item in crumbs):
        require([item.get("position") for item in crumbs] == list(range(1, len(crumbs) + 1)) and crumbs[0].get("item") == BASE + ("en/" if is_english else "") and crumbs[1].get("item") == BASE + hub_path, "BreadcrumbList positions and parent URLs are inconsistent")

    bodies = [node for node in main_nodes if "guide-body" in node.attrs.get("class", "").split()]
    indexes = [node for node in main_nodes if "guide-index" in node.attrs.get("class", "").split()]
    require(len(bodies) == 1, "guide needs exactly one .guide-body")
    atlas_contents = list(main.find("aside", "atlas-contents"))
    if atlas:
        require(not indexes, "Atlas uses .atlas-contents, not a legacy .guide-index card")
        require(len(bodies) == 1 and "atlas-reading" in bodies[0].attrs.get("class", "").split(), "Atlas reading class must be on the single guide body")
        for css in ("atlas-main", "atlas-guide-opening", "atlas-reader", "atlas-reading"):
            require(len(list(main.find(css_class=css))) == 1, f"Atlas needs exactly one .{css}")
        require(len(atlas_contents) == 1, "Atlas needs one aside.atlas-contents")
        details = list(atlas_contents[0].find("details")) if atlas_contents else []
        require(len(details) == 1 and "open" in details[0].attrs, "Atlas contents must stay open without JS")
        summaries = list(details[0].find("summary")) if len(details) == 1 else []
        require(len(summaries) == 1 and normalized(content(summaries[0])) == toc_title, "Atlas needs a localized contents summary")
        styles = [urljoin(canonical, n.attrs.get("href", "")) for n in nodes if n.tag == "link" and n.attrs.get("rel") == "stylesheet"]
        require(BASE + "assets/international-atlas.css" in styles and BASE + "assets/style.css" in styles and styles.index(BASE + "assets/style.css") < styles.index(BASE + "assets/international-atlas.css"), "Atlas CSS must follow the shared stylesheet")
        scripts = [n for n in nodes if n.tag == "script" and n.attrs.get("src")]
        atlas_scripts = [n for n in scripts if urljoin(canonical, n.attrs["src"]) == BASE + "assets/international-atlas.js"]
        require(len(atlas_scripts) == 1 and "defer" in atlas_scripts[0].attrs and any(urljoin(canonical, n.attrs["src"]) == BASE + "assets/script.js" for n in scripts[:scripts.index(atlas_scripts[0])]), "Atlas JS must be deferred after the shared script")
        require(any(n.tag == "a" and n.attrs.get("href") == "#" + main.attrs.get("id", "") for n in nodes), "Atlas needs a static skip link")
    else:
        require(len(indexes) == 1, "guide needs exactly one .guide-index")
        require(len(indexes) == 1 and indexes[0].tag == "article", ".guide-index must use the established article card wrapper")
    sections = [node for node in main_nodes if node.tag == "article" and "guide-section" in node.attrs.get("class", "").split()]
    require(len(sections) >= 5, "guide needs opening, body and three final sections")
    require(bool(sections) and all(any(section in list(walk(body)) for body in bodies) for section in sections), "all .guide-section blocks must be inside .guide-body")
    if atlas and len(bodies) == 1:
        require(all(section in bodies[0].children for section in sections), "Atlas sections must be direct children of the reading column")
    headings = []
    for section in sections:
        h2 = list(section.find("h2"))
        require(bool(section.attrs.get("id") and len(h2) == 1), "each guide section needs an ID and one H2")
        heading = normalized(content(h2[0])) if h2 else ""
        require(not re.match(r"\d+[.)]\s", heading), f"numbered body H2: {heading}")
        headings.append(heading)
    require(final_headings_valid(headings, language, approved_profile), "final sections must be Fonti → Prosegui la lettura → Chiusura editoriale")
    if len(sections) >= 3:
        progress_offset = (approved_profile or {}).get("progress_offset", -2)
        progress_links = list(sections[progress_offset].find("a"))
        require(any(urljoin(canonical, link.attrs.get("href", "")) == BASE + hub_path for link in progress_links), "Prosegui la lettura needs the Cerchi hub link")
        require(not any("lettera-periodica" in link.attrs.get("href", "") for link in progress_links), "newsletter link belongs outside Prosegui la lettura")

    tocs = list(main.find("nav", "guide-toc"))
    require(len(tocs) == 1, "expected one .guide-toc")
    if len(tocs) == 1:
        toc = tocs[0]
        require((toc.attrs.get("aria-label", "").endswith(" guide contents") if is_english else toc.attrs.get("aria-label", "").startswith("Indice della guida ")), "TOC needs author-specific aria-label")
        require(atlas or any(normalized(content(h)) == toc_title for h in toc.find("h2")), "TOC needs visible title 'Indice della guida'")
        require(not any(normalized(content(h)) == "Indice" for h in main.find("h2")), "remove separate 'Indice' heading")
        toc_links = list(toc.find("a"))
        targets = [link.attrs.get("href", "")[1:] for link in toc_links if link.attrs.get("href", "").startswith("#")]
        require(len(targets) == len(toc_links) and len(targets) == len(set(targets)), "TOC links must be unique local anchors")
        section_by_id = {section.attrs.get("id"): heading for section, heading in zip(sections, headings)}
        for link in toc_links:
            target = link.attrs.get("href", "").removeprefix("#")
            label = re.sub(r"^\d+[.)]\s*", "", normalized(content(link)))
            require(target in section_by_id and toc_label_matches(label, section_by_id.get(target, ""), approved_profile), f"TOC label/section mismatch: #{target}")
        opening_links = [link for link in toc_links if "data-atlas-opening" in link.attrs]
        require(not opening_links or (atlas and len(opening_links) == 1 and toc_links[0] is opening_links[0] and bool(sections) and opening_links[0].attrs.get("href") == "#" + sections[0].attrs.get("id", "")), "supplementary TOC opening must uniquely target the actual introduction first")
        numbered_targets = targets[len(opening_links):]
        require(numbered_targets == [section.attrs.get("id") for section in sections[1:]], "TOC targets must follow every body section in order after the editorial opening")
        require((len(atlas_contents) == 1 and toc in list(walk(atlas_contents[0]))) if atlas else (len(indexes) == 1 and toc in list(walk(indexes[0]))), ".guide-toc must be inside .guide-index")
        if heroes and images and sections:
            require(main_nodes.index(heroes[0]) < main_nodes.index(images[0]) < main_nodes.index(toc) < main_nodes.index(sections[0]), "required order: hero → cover → TOC → editorial opening")

    faq_headings = {heading for heading in headings if is_faq_heading(heading, approved_profile or {})}
    faq_visible = bool(faq_headings)
    require(faq_visible == ("FAQPage" in schemas), "FAQPage JSON-LD is required exactly when visible FAQ exists")
    if faq_visible and "FAQPage" in schemas:
        faq_section = sections[next(index for index, heading in enumerate(headings) if heading in faq_headings)]
        questions = {normalized(content(h)) for h in faq_section.find("h3")}
        entries = schemas["FAQPage"].get("mainEntity", [])
        schema_questions = {normalized(item.get("name", "")) for item in entries if isinstance(item, dict)} if isinstance(entries, list) else set()
        require(bool(questions) and questions == schema_questions, "FAQPage questions must match visible FAQ H3")
        if isinstance(entries, list):
            visible_faq = normalized(content(faq_section))
            require(all(isinstance(item, dict) and item.get("@type") == "Question" and isinstance(item.get("acceptedAnswer"), dict)
                and item["acceptedAnswer"].get("@type") == "Answer"
                and bool(normalized(item["acceptedAnswer"].get("text", "")))
                and normalized(item["acceptedAnswer"].get("text", "")) in visible_faq for item in entries), "FAQPage needs a visible answer for each question")

    if atlas and faq_visible and "FAQPage" in schemas:
        visible_answers = {}
        question = None
        for node in faq_section.children:
            if not isinstance(node, Node):
                continue
            if node.tag == "h3":
                question = normalized(content(node))
                visible_answers[question] = []
            elif question:
                visible_answers[question].append(visible_text(node))
        require(isinstance(entries, list) and len(entries) == len(visible_answers), "Atlas FAQ entries must be unique and complete")
        if isinstance(entries, list):
            if xvii:
                require([normalized(e.get("name", "")) for e in entries if isinstance(e, dict)]
                        == list(visible_answers), "Triad XVII FAQPage questions must follow the visible order")
            for entry in entries:
                if isinstance(entry, dict) and isinstance(entry.get("acceptedAnswer"), dict):
                    question = normalized(entry.get("name", ""))
                    require(normalized(entry["acceptedAnswer"].get("text", "")) == normalized(" ".join(visible_answers.get(question, []))),
                            f"Atlas FAQ answer does not match its visible question: {question}")

    for figure in [n for n in nodes if n.tag == "figure" and "data-editorial-figure" in n.attrs]:
        require(atlas and "atlas-figure" in figure.attrs.get("class", "").split(), "editorial figure needs the Atlas semantic shell")
        require(bool(figure.attrs.get("id")) and figure.attrs.get("data-editorial-figure") == figure.attrs.get("id"), "editorial figure needs an explicit stable ID")
        local_ids = {n.attrs.get("id") for n in walk(figure) if n.attrs.get("id")}
        require(bool(figure.attrs.get("aria-labelledby")) and figure.attrs.get("aria-labelledby") in local_ids, "editorial figure needs an internal accessible title")
        captions = list(figure.find("figcaption"))
        require(len(captions) == 1 and bool(normalized(content(captions[0]))) and captions[0].attrs.get("id") == figure.attrs.get("aria-describedby"), "editorial figure needs a visible linked caption")
        require(not list(figure.find("script")), "editorial figures must remain static")

    for node in nodes:
        attribute = "href" if node.tag == "a" or (node.tag == "link" and node.attrs.get("rel") == "stylesheet") else "src" if node.tag in {"img", "script", "source"} else None
        if not attribute or not node.attrs.get(attribute):
            continue
        value = node.attrs[attribute]
        if value.lower().split("#", 1)[0].split("?", 1)[0].endswith(".pdf"):
            errors.append(f"unrequested PDF link: {value}")
        if value.startswith(("mailto:", "tel:")):
            continue
        if value.startswith(("javascript:", "data:")):
            errors.append(f"unsupported local reference: {value}")
            continue
        url = urlsplit(urljoin(canonical, value))
        if url.netloc != "alessandro-gentili.it":
            continue
        path = unquote(url.path)
        require(not any(part in {"prototipi", "private", "test", "tests"} for part in Path(path).parts) and not path.endswith("delos-reference.html"), f"nonpublic target is forbidden: {value}")
        if path.startswith(("/cerchi/guide/", "/en/cerchi/guides/")):
            guide_url = BASE + path.lstrip("/").removesuffix("index.html")
            if not guide_url.endswith("/"):
                guide_url += "/"
        if path in {f"/{guide_directory}/{slug}/", f"/{guide_directory}/{slug}/index.html"}:
            target = page
        elif path == f"/assets/img/cerchi/{cover.name}":
            target = cover
        elif path.startswith("/assets/") and path.endswith(".css") and not (root / path.lstrip("/")).exists():
            target = page.parents[4 if is_english else 3] / path.lstrip("/")
        else:
            target = root / path.lstrip("/")
            if path.endswith("/"):
                target = target / "index.html"
        require(target.is_file(), f"missing local target: {value}")
        if path.startswith(("/cerchi/guide/", "/en/cerchi/guides/")) and target.is_file() and guide_url != canonical:
            if mode == "DRAFT" and guide_url not in sitemap_urls:
                report.append(f"LOCAL CANDIDATE LINK: {guide_url} exists locally but is not published")
            elif mode == "PUBLICATION":
                require(guide_url in sitemap_urls or guide_url in release_urls, f"PUBLICATION guide link must be published or included in --release-guide: {value}")
        if url.fragment and target.is_file():
            target_ids = ids if target == page else [item.attrs["id"] for item in walk(Tree(target.read_text(encoding="utf-8")).root) if "id" in item.attrs]
            require(unquote(url.fragment) in target_ids, f"missing local fragment: {value}")

    if mode == "PUBLICATION":
        index_paths = [root / hub_path / "index.html"]
        triads_referenced = any(urljoin(canonical, node.attrs.get("href", "")) == BASE + triads_path
                                for node in main_nodes if node.tag == "a")
        if triads_referenced:
            index_paths.append(root / triads_path / "index.html")
        for index_path in index_paths:
            if not index_path.is_file():
                errors.append(f"PUBLICATION index page missing: {index_path.relative_to(root)}")
                continue
            index_tree = Tree(index_path.read_text(encoding="utf-8"))
            index_links = [node.attrs.get("href", "") for node in walk(index_tree.root) if node.tag == "a"]
            index_urls = {urljoin(BASE + str(index_path.relative_to(root)), link) for link in index_links}
            require(canonical in index_urls, f"PUBLICATION candidate must be linked from {index_path.relative_to(root)}")
        for italian, english, it_url, en_url in (
            (root / "cerchi/index.html", root / "en/cerchi/index.html", BASE + "cerchi/", BASE + "en/cerchi/"),
            (root / "cerchi/triadi/index.html", root / "en/cerchi/triads/index.html", BASE + "cerchi/triadi/", BASE + "en/cerchi/triads/"),
        ):
            for path in (italian, english):
                require(path.is_file(), f"PUBLICATION language overview missing: {path.relative_to(root)}")
            if not italian.is_file() or not english.is_file():
                continue
            pages = [(italian, it_url, "it"), (english, en_url, "en")]
            for path, expected_url, lang in pages:
                page_tree = Tree(path.read_text(encoding="utf-8"))
                page_nodes = list(walk(page_tree.root))
                canonical_values = [n.attrs.get("href") for n in page_nodes if n.tag == "link" and n.attrs.get("rel") == "canonical"]
                require(canonical_values == [expected_url], f"{path.relative_to(root)} canonical must be {expected_url}")
                language = next((n.attrs.get("lang", "").split("-")[0].lower() for n in page_nodes if n.tag == "html"), "")
                require(language == lang, f"{path.relative_to(root)} html lang must be {lang}")
                alternates = {n.attrs.get("hreflang"): n.attrs.get("href") for n in page_nodes if n.tag == "link" and n.attrs.get("rel") == "alternate" and n.attrs.get("hreflang")}
                require(alternates.get("it") == it_url and alternates.get("en") == en_url, f"{path.relative_to(root)} IT/EN hreflang pair is inconsistent")

    try:
        structure = manuscript_structure(source)
        if structure is None:
            require(not atlas, "Atlas drafts require a full structured definitive manuscript")
            legacy_lines = [re.sub(r"^\s*#{1,6}\s+", "", line) for line in source.read_text(encoding="utf-8").splitlines()]
            source_blocks = manuscript_blocks(legacy_lines)
            require(bool(source_blocks), "definitive source is empty")
            body_text = normalized(" ".join(visible_text(section) for section in sections))
            cursor = 0
            for index, block in enumerate(source_blocks, 1):
                found = body_text.find(block, cursor)
                if found < 0:
                    errors.append(f"source block {index} missing or altered in guide body: {block[:72]}")
                else:
                    cursor = found + len(block)
        else:
            title, subtitle, intro, index, source_sections = structure
            require(len(h1s) == 1 and normalized(content(h1s[0])) == title, "manuscript H1 differs from guide H1")
            require(len(sections) == len(source_sections) + 1, "manuscript section count differs from guide body")
            if sections:
                opening = normalized(visible_text(sections[0]))
                cursor = opening.find(subtitle)
                require(cursor >= 0, "original manuscript subtitle missing from editorial opening")
                cursor = max(0, cursor + len(subtitle))
                for block_number, block in enumerate(intro, 1):
                    found = opening.find(block, cursor)
                    if found < 0:
                        errors.append(f"introduction block {block_number} missing, altered or out of order: {block[:72]}")
                    else:
                        cursor = found + len(block)
            if len(tocs) == 1:
                labels = [re.sub(r"^\d+[.)]\s*", "", normalized(content(link))) for link in tocs[0].find("a") if "data-atlas-opening" not in link.attrs]
                require(len(labels) == len(index) and all(toc_key(actual) == toc_key(expected) for actual, expected in zip(labels, index)),
                        "TOC labels differ from the manuscript index or are out of order")
            require(len(index) == len(source_sections), "manuscript index does not cover every source section")
            for position, (expected, subheadings, blocks) in enumerate(source_sections, 1):
                if position >= len(sections):
                    break
                section = sections[position]
                actual = headings[position]
                require(editorial_text_key(actual) == editorial_text_key(expected), f"manuscript H2 {position} missing, altered or out of order: {expected}")
                if (approved_profile or {}).get("h4_heading"):
                    actual_subheadings = [("#### " if h.tag == "h4" else "") + normalized(content(h))
                                          for h in walk(section) if h.tag in {"h3", "h4"}]
                else:
                    actual_subheadings = [normalized(content(h)) for h in section.find("h3")]
                require(actual_subheadings == subheadings, f"manuscript H3/FAQ list differs in section {position}: {expected}")
                section_text = normalized(visible_text(section))
                cursor = 0
                for block_number, block in enumerate(blocks, 1):
                    found = section_text.find(block, cursor)
                    if found < 0:
                        errors.append(f"source block {position}.{block_number} missing, altered or out of order: {block[:72]}")
                    else:
                        cursor = found + len(block)
            if atlas:
                source_lines = source_text(source).splitlines()
                opening_heading = next((markdown_plain(line[3:]) for line in source_lines if manuscript_opening_heading(line, approved_profile or {})),
                                       next((markdown_plain(line[3:]) for line in source_lines if line.startswith("## ")), ""))
                if (approved_profile or {}).get("opening_ordinal"):
                    opening_heading = re.sub(r"^1\. ", "", opening_heading)
                if (approved_profile or {}).get("linked_index") and len(tocs) == 1:
                    start = source_lines.index(approved_profile["index_heading"]) + 1
                    end = next(i for i in range(start, len(source_lines)) if source_lines[i].startswith("## "))
                    supplied = manuscript_index(source_lines[start:end], approved_profile)
                    linked = list(tocs[0].find("a"))
                    matching_sections = sections if approved_profile.get("opening_ordinal") else sections[1:]
                    require(len(linked) == len(supplied), "Triad XVII must retain all linked contents entries")
                    if approved_profile.get("opening_ordinal"):
                        require(bool(linked and "data-atlas-opening" in linked[0].attrs),
                                "Volta must keep its numbered opening in the index")
                    aliases = approved_profile.get("anchor_aliases", {})
                    for (label, anchor), link, section in zip(supplied, linked, matching_sections):
                        target = aliases.get(anchor, anchor)
                        heading = next(section.find("h2"), None)
                        require(normalized(content(link)) == label and link.attrs.get("href") == "#" + target
                                and section.attrs.get("id") == target
                                and (target == anchor or (heading and heading.attrs.get("id") == anchor)),
                                f"Triad XVII contents label or editorial fragment changed: #{anchor}")
                require(bool(headings) and editorial_text_key(headings[0]) == editorial_text_key(opening_heading),
                        "Atlas introduction heading differs from the manuscript")
                def editorial_only(section):
                    return normalized(" ".join(visible_text(n) for n in section.children
                        if isinstance(n, Node) and n.tag != "h2" and "actions" not in n.attrs.get("class", "").split()
                        and not (n.tag == "figure" and n.attrs.get("data-editorial-figure"))))
                if sections:
                    require(editorial_only(sections[0]) == normalized(" ".join([subtitle, *intro])),
                            "Atlas opening has missing, added or altered editorial text")
                for position, (_, _, blocks) in enumerate(source_sections, 1):
                    if position < len(sections):
                        require(editorial_only(sections[position]) == normalized(" ".join(blocks)),
                                f"Atlas section {position} has missing, added or altered editorial text")
            for position, (label, (heading, _, _)) in enumerate(zip(index, source_sections), 1):
                require(toc_label_matches(label, heading, approved_profile), f"manuscript index item {position} does not match its source H2: {label}")
    except (UnicodeError, ValueError) as error:
        errors.append(f"source cannot be fully checked: {error}")
    return errors


def triad14_self_test(bundle, candidates, root):
    """Exercise all six original masters and rejection mutations without writes to the site.

    The author-approved ZIP and generated candidate tree stay outside the public
    repository. Call this function with their paths; no fixture weakens a gate.
    """
    import tempfile
    tests = []
    for source in sorted(Path(bundle).glob("*/*/*.md")):
        profile = approved_source_profile(source)
        if not profile:
            continue
        language, number = profile["language"], profile["number"]
        directory = "cerchi/guide" if language == "it" else "en/cerchi/guides"
        matching = [p for p in (Path(candidates) / directory).glob("*/index.html")
                    if f"{'Guida' if language == 'it' else 'Guide'} {number} ·" in p.read_text(encoding="utf-8")]
        assert len(matching) == 1, (number, language, "candidate missing or ambiguous")
        original = matching[0]
        cover = Path(bundle) / str(number) / "cover" / profile["cover_name"]
        original_html = original.read_text(encoding="utf-8")
        def check(page, asset=cover, master=source):
            return validate(page.resolve(), asset.resolve(), master.resolve(), Path(root).resolve())
        assert not check(original), (number, language, check(original))
        tests.append((number, language, "original master and HTML", True))
        # A pin grants only its declared aliases; ordinary callers retain the
        # old matching behavior. The final-order exception is an exact tuple.
        for label, heading in profile["toc_aliases"].items():
            assert not toc_label_matches(label, heading)
            assert toc_label_matches(label, heading, profile)
            assert not toc_label_matches(label, heading + " ALTERED", profile)
        with tempfile.TemporaryDirectory(prefix="triad14-rejection-") as temp:
            temp = Path(temp)
            page = temp / directory / original.parent.name / "index.html"
            page.parent.mkdir(parents=True)
            def reject(label, html):
                assert html != original_html, label
                page.write_text(html, encoding="utf-8")
                assert check(page), (number, language, "mutation escaped", label)
                tests.append((number, language, label, True))
            reject("altered H1", original_html.replace("<h1>", "<h1>ALTERED ", 1))
            sections = re.findall(r'<article class="item guide-section[^"\n]*"[^>]*>.*?</article>', original_html, re.S)
            assert len(sections) >= 3
            reject("section order", original_html.replace(sections[1], "SWAP-TEMP", 1).replace(sections[2], sections[1], 1).replace("SWAP-TEMP", sections[2], 1))
            reject("missing section", original_html.replace(sections[2], "", 1))
            reject("altered closing heading", original_html.replace(sections[-1], sections[-1].replace("<h2>", "<h2>ALTERED ", 1), 1))
            faq = next(x for x in sections if 't14-faq' in x)
            reject("altered FAQ", original_html.replace(faq, faq.replace("<h3>", "<h3>ALTERED ", 1), 1))
            reject("missing FAQ answer", original_html.replace(faq, re.sub(r'<p>.*?</p>', '', faq, count=1, flags=re.S), 1))
            reject("table cell", re.sub(r'(<td\b[^>]*>)', r'\1ALTERED ', original_html, count=1))
            page.write_text(original_html, encoding="utf-8")
            master = temp / source.name
            master.write_bytes(source.read_bytes() + b"\n")
            assert approved_source_profile(master) is None
            assert any("hash-pinned original" in e for e in check(page, master=master))
            tests.append((number, language, "unapproved source bytes", True))
            image = temp / cover.name
            raw = bytearray(cover.read_bytes()); raw[-1] ^= 1; image.write_bytes(raw)
            assert any("approved original filename and SHA-256" in e for e in check(page, asset=image))
            tests.append((number, language, "altered original image", True))
            renamed = temp / ("renamed-" + cover.name); renamed.write_bytes(cover.read_bytes())
            assert any("approved original filename and SHA-256" in e for e in check(page, asset=renamed))
            tests.append((number, language, "renamed image", True))
    assert len([t for t in tests if t[2] == "original master and HTML"]) == 6
    return tests


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("page", type=Path, help="new cerchi/guide/<slug>/index.html, including temporary candidates")
    parser.add_argument("--cover", type=Path, required=True, help="supplied WebP cover; may be in a temporary directory")
    parser.add_argument("--source", type=Path, required=True, help="definitive UTF-8 manuscript; full H1/subtitle/index structure is checked when present")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent, help="repository root for existing local links")
    parser.add_argument("--mode", choices=sorted(MODES | {"EN_REVISION"}), default="DRAFT", help="DRAFT/PUBLICATION validate new IT/EN guides; EN_REVISION validates the pinned existing Plato EN revision")
    parser.add_argument("--release-guide", action="append", default=[], help="additional existing guide URL included in the same authorized publication release; repeat as needed")
    parser.add_argument("--base", help="immutable pre-revision ref; required only for EN_REVISION")
    args = parser.parse_args()
    if args.mode == "EN_REVISION":
        if not args.base:
            parser.error("EN_REVISION requires --base")
        from international_revision import verify
        verify(args.page, args.base, args.source, args.cover)
        return 0
    report = []
    errors = validate(args.page.resolve(), args.cover.resolve(), args.source.resolve(), args.root.resolve(), args.mode, args.release_guide, report)
    for line in dict.fromkeys(report):
        print(line)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"{args.mode} checks passed: {args.page} (source blocks, cover, metadata, visual structure and links checked)")
    print("REVIEW REQUIRED: normalized source checks cannot prove identical emphasis, semantic markup or editorial equivalence; compare the rendered guide with the definitive manuscript.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
