#!/usr/bin/env python3
"""Build the published ontology site in docs/ from ontology/kcro.ttl.

Writes, for the current version and for a frozen copy under docs/<version>/:
  index.html    human-readable documentation of every class and property
  kcro.ttl      Turtle (byte copy of ontology/kcro.ttl)
  kcro.owl      RDF/XML
  kcro.jsonld   JSON-LD
  kcro.nt       N-Triples

docs/ is served by GitHub Pages, and https://w3id.org/kcro redirects to it with
content negotiation (rules in perma-id/w3id.org, ids/kcro/.htaccess).

    .venv/bin/python src/make_docs.py
"""
import html
import shutil
from pathlib import Path

from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SKOS

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "ontology" / "kcro.ttl"
OUT = ROOT / "docs"

K = Namespace("https://w3id.org/kcro#")
GUFO = Namespace("http://purl.org/nemo/gufo#")
ONT = URIRef("https://w3id.org/kcro")
META_TYPES = ["Kind", "SubKind", "Category", "Phase", "RoleMixin", "Role",
              "Mixin", "EventType", "SituationType", "QualityType"]


def esc(x):
    return html.escape(str(x))


def local(u):
    s = str(u)
    return s.split("#")[-1] if "#" in s else s.rstrip("/").split("/")[-1]


class Doc:
    def __init__(self, g):
        self.g = g
        self.nm = g.namespace_manager

    def label(self, u):
        lab = self.g.value(u, RDFS.label)
        return str(lab) if lab else local(u)

    def ref(self, u):
        """Link to a term: an anchor for KCRO terms, the IRI otherwise."""
        if isinstance(u, BNode):
            return self.restriction(u)
        if str(u).startswith(str(K)):
            return f'<a href="#{esc(local(u))}"><code>kcro:{esc(local(u))}</code></a>'
        try:
            q = u.n3(self.nm)
        except Exception:
            q = str(u)
        return f'<a href="{esc(u)}"><code>{esc(q)}</code></a>'

    def restriction(self, b):
        g = self.g
        p = g.value(b, OWL.onProperty)
        for pred, word in ((OWL.someValuesFrom, "some"), (OWL.allValuesFrom, "only"),
                           (OWL.hasValue, "value")):
            v = g.value(b, pred)
            if v is not None:
                return f"{self.ref(p)} {word} {self.ref(v)}"
        for pred, word in ((OWL.minQualifiedCardinality, "min"),
                           (OWL.maxQualifiedCardinality, "max"),
                           (OWL.qualifiedCardinality, "exactly"),
                           (OWL.minCardinality, "min"), (OWL.maxCardinality, "max"),
                           (OWL.cardinality, "exactly")):
            v = g.value(b, pred)
            if v is not None:
                cls = g.value(b, OWL.onClass)
                return f"{self.ref(p)} {word} {v}" + (f" {self.ref(cls)}" if cls else "")
        return "<em>(anonymous class)</em>"

    def terms(self, rdf_type):
        return sorted((s for s in self.g.subjects(RDF.type, rdf_type)
                       if str(s).startswith(str(K))), key=lambda u: local(u).lower())

    def rows(self, u):
        g, out = self.g, []

        def add(name, values):
            values = [v for v in values if v]
            if values:
                out.append(f"<dt>{name}</dt><dd>{'<br>'.join(values)}</dd>")

        add("Definition", [esc(o) for o in g.objects(u, RDFS.comment)])
        add("gUFO meta-type", [self.ref(GUFO[m]) for m in META_TYPES
                               if (u, RDF.type, GUFO[m]) in g])
        add("Subclass of", [self.ref(o) for o in g.objects(u, RDFS.subClassOf)])
        add("Subclasses", [self.ref(s) for s in sorted(g.subjects(RDFS.subClassOf, u),
                                                       key=lambda x: local(x).lower())
                           if not isinstance(s, BNode)])
        add("Disjoint with", [self.ref(o) for o in g.objects(u, OWL.disjointWith)])
        add("Subproperty of", [self.ref(o) for o in g.objects(u, RDFS.subPropertyOf)])
        add("Inverse of", [self.ref(o) for o in g.objects(u, OWL.inverseOf)])
        add("Domain", [self.ref(o) for o in g.objects(u, RDFS.domain)])
        add("Range", [self.ref(o) for o in g.objects(u, RDFS.range)])
        add("Dataset field", [f"<code>{esc(o)}</code>" for o in g.objects(u, K.datasetKey)])
        add("Count in KubeObjects", [esc(o) for o in g.objects(u, K.corpusCount)])
        add("Grounding", [esc(o) for o in g.objects(u, K.groundingNote)])
        add("Sources", [esc(self.g.value(o, DCTERMS.bibliographicCitation) or self.label(o))
                        for o in g.objects(u, DCTERMS.source)])
        add("Scope note", [esc(o) for o in g.objects(u, SKOS.scopeNote)])
        add("Note", [esc(o) for o in g.objects(u, SKOS.note)])
        return "".join(out)

    def section(self, title, anchor, terms):
        parts = [f'<section id="{anchor}"><h2>{title} ({len(terms)})</h2>',
                 '<p class="toc">' + " · ".join(
                     f'<a href="#{esc(local(t))}">{esc(local(t))}</a>' for t in terms) + "</p>"]
        for t in terms:
            parts.append(
                f'<article id="{esc(local(t))}"><h3>{esc(self.label(t))}</h3>'
                f'<p class="iri"><code>{esc(t)}</code></p><dl>{self.rows(t)}</dl></article>')
        parts.append("</section>")
        return "\n".join(parts)

    def page(self, version, frozen):
        g = self.g
        meta = lambda p: g.value(ONT, p)
        version_iri = meta(OWL.versionIRI)
        doi = meta(DCTERMS.identifier)
        base = "../" if frozen else ""
        downloads = " · ".join(f'<a href="kcro.{ext}">{name}</a>' for ext, name in
                               (("ttl", "Turtle"), ("owl", "RDF/XML"),
                                ("jsonld", "JSON-LD"), ("nt", "N-Triples")))
        head = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(meta(DCTERMS.title))} {esc(version)}</title>
<link rel="alternate" type="text/turtle" href="kcro.ttl">
<link rel="alternate" type="application/rdf+xml" href="kcro.owl">
<link rel="alternate" type="application/ld+json" href="kcro.jsonld">
<style>
body {{ font: 16px/1.5 Georgia, 'Times New Roman', serif; color: #1a1a1a;
       max-width: 52rem; margin: 2rem auto; padding: 0 1rem; }}
h1 {{ font-size: 1.7rem; margin-bottom: .2rem; }}
h2 {{ border-bottom: 1px solid #bbb; margin-top: 2.5rem; }}
h3 {{ margin: 0; font-size: 1.1rem; }}
code {{ font: 14px Menlo, Consolas, monospace; }}
a {{ color: #1d4f91; }}
article {{ border-top: 1px solid #e3e3e3; padding: .8rem 0; }}
dl {{ display: grid; grid-template-columns: 11rem 1fr; gap: .2rem 1rem; margin: .5rem 0 0; }}
dt {{ color: #555; }} dd {{ margin: 0; }}
.iri {{ margin: .1rem 0; color: #555; }}
.toc {{ font-size: .9rem; line-height: 1.8; }}
table.meta td {{ padding: .15rem .8rem .15rem 0; vertical-align: top; }}
</style></head><body>
<h1>{esc(meta(DCTERMS.title))}</h1>
<p>Version {esc(version)}{' (this exact version; the <a href="' + base + '">current version</a> may be newer)' if frozen else ''}</p>
<table class="meta">
<tr><td>Ontology IRI</td><td><code>{esc(ONT)}</code></td></tr>
<tr><td>Version IRI</td><td><code>{esc(version_iri)}</code></td></tr>
<tr><td>DOI</td><td><a href="{esc(doi)}">{esc(doi)}</a></td></tr>
<tr><td>Creator</td><td><a href="{esc(meta(DCTERMS.creator))}">{esc(meta(DCTERMS.creator))}</a></td></tr>
<tr><td>Publisher</td><td>{esc(meta(DCTERMS.publisher))}</td></tr>
<tr><td>Issued / modified</td><td>{esc(meta(DCTERMS.issued))} / {esc(meta(DCTERMS.modified))}</td></tr>
<tr><td>Licence</td><td><a href="{esc(meta(DCTERMS.license))}">CC BY 4.0</a></td></tr>
<tr><td>Imports</td><td>{" ".join(self.ref(o) for o in g.objects(ONT, OWL.imports))}</td></tr>
<tr><td>Prefix</td><td><code>kcro: &lt;https://w3id.org/kcro#&gt;</code></td></tr>
<tr><td>Download</td><td>{downloads}</td></tr>
<tr><td>Code and graphs</td><td><a href="https://github.com/endaibos/KCRO">github.com/endaibos/KCRO</a></td></tr>
</table>
<h2>Description</h2>
<p>{esc(meta(DCTERMS.description))}</p>
<p>The ontology IRI supports content negotiation: request it with an
<code>Accept</code> header of <code>text/turtle</code>, <code>application/rdf+xml</code>,
<code>application/ld+json</code> or <code>application/n-triples</code> to receive that
serialisation, and from a browser to receive this page.</p>
"""
        body = [self.section("Classes", "classes", self.terms(OWL.Class)),
                self.section("Object properties", "object-properties",
                             self.terms(OWL.ObjectProperty)),
                self.section("Datatype properties", "datatype-properties",
                             self.terms(OWL.DatatypeProperty)),
                self.section("Annotation properties", "annotation-properties",
                             self.terms(OWL.AnnotationProperty))]
        return head + "\n".join(body) + "\n</body></html>\n"


def write(dirpath, g, version, frozen):
    dirpath.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC, dirpath / "kcro.ttl")
    g.serialize(dirpath / "kcro.owl", format="pretty-xml")
    g.serialize(dirpath / "kcro.jsonld", format="json-ld", indent=1)
    g.serialize(dirpath / "kcro.nt", format="nt", encoding="utf-8")
    (dirpath / "index.html").write_text(Doc(g).page(version, frozen), encoding="utf-8")


def main():
    g = Graph().parse(SRC)
    version = str(g.value(ONT, OWL.versionInfo))
    OUT.mkdir(exist_ok=True)
    (OUT / ".nojekyll").write_text("")
    write(OUT, g, version, frozen=False)
    write(OUT / version, g, version, frozen=True)
    print(f"docs/ and docs/{version}/ written from {SRC.name} ({len(g):,} triples)")


if __name__ == "__main__":
    main()
