# EPUB 3 Structure Reference

The EPUB writer (`pdf_to_epub.py`) produces an EPUB 3.2 package conformant with
EPUBCheck and the IDPF Accessibility 1.1 guidelines. This reference documents the
exact file tree and the relevant bits of each file.

## Package tree

```
book.epub  (ZIP container, store the mimetype file first, uncompressed)
├── mimetype                      # literal "application/epub+zip"
├── META-INF/
│   └── container.xml             # locates the OPF root file
├── OEBPS/
│   ├── content.opf               # package document (metadata, manifest, spine)
│   ├── nav.xhtml                 # navigation document (TOC, landmarks, page-list)
│   ├── styles/
│   │   ├── base.css              # body typography, heading scale, paragraph rules
│   │   ├── layout.css            # page geometry for fixed-layout; empty for reflowable
│   │   └── print.css             # media-print overrides (used by epub_to_pdf)
│   ├── fonts/                    # embedded fonts (obfuscated per IDPF spec if needed)
│   ├── images/                   # figures, cover, illustrations
│   ├── text/
│   │   ├── cover.xhtml
│   │   ├── titlepage.xhtml
│   │   ├── colophon.xhtml
│   │   ├── chap01.xhtml
│   │   └── …
│   └── audio/                    # optional, for media overlays
└── mimetype, META-INF as above
```

## mimetype

Literal file, no BOM, no trailing newline, store (not deflate):

```
application/epub+zip
```

## META-INF/container.xml

```xml
<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>
```

## OEBPS/content.opf

```xml
<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0"
         unique-identifier="book-id" prefix="rendition: http://www.idpf.org/vocab/rendition/#">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="book-id">urn:uuid:…</dc:identifier>
    <dc:title>…</dc:title>
    <dc:language>it-IT</dc:language>
    <dc:creator>…</dc:creator>
    <dc:date>2026-04-24</dc:date>
    <meta property="dcterms:modified">2026-04-24T12:00:00Z</meta>
    <!-- fixed-layout only -->
    <meta property="rendition:layout">pre-paginated</meta>
    <meta property="rendition:orientation">portrait</meta>
    <meta property="rendition:spread">both</meta>
  </metadata>
  <manifest>
    <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
    <item id="cover" href="text/cover.xhtml" media-type="application/xhtml+xml" properties="svg"/>
    <item id="css-base" href="styles/base.css" media-type="text/css"/>
    <!-- one item per chapter, image, font -->
  </manifest>
  <spine>
    <itemref idref="cover"/>
    <itemref idref="titlepage"/>
    <!-- chapters in reading order -->
  </spine>
</package>
```

## nav.xhtml

Contains three `<nav>` elements with `epub:type` attributes `toc`, `landmarks` and
`page-list`. `page-list` is filled when the source PDF exposes page numbers; otherwise
it is omitted.

## base.css — default body rules

```css
@namespace epub "http://www.idpf.org/2007/ops";

html { font-size: 100%; }
body {
  font-family: "Source Serif 4", "Liberation Serif", serif;
  font-size: 1rem;
  line-height: 1.5;
  margin: 0;
  padding: 0 1em;
  hyphens: auto;
  -webkit-hyphens: auto;
  hyphenate-limit-chars: 6 3 2;
  hyphenate-limit-lines: 2;
  orphans: 2;
  widows: 2;
  text-align: justify;
}

h1, h2, h3, h4, h5, h6 {
  font-family: "Source Sans 3", "Liberation Sans", sans-serif;
  page-break-after: avoid;
  page-break-inside: avoid;
  break-after: avoid;
}

h1 { font-size: 2rem; line-height: 1.15; margin: 2em 0 0.8em; }
h2 { font-size: 1.5rem; line-height: 1.2;  margin: 1.6em 0 0.6em; }
h3 { font-size: 1.25rem; line-height: 1.25; margin: 1.3em 0 0.5em; }

p { margin: 0; text-indent: 1.2em; }
p:first-of-type, h1 + p, h2 + p, h3 + p { text-indent: 0; }

figure { margin: 1.2em 0; break-inside: avoid; page-break-inside: avoid; }
figure img { max-width: 100%; height: auto; }
figcaption { font-size: 0.85em; font-style: italic; margin-top: 0.4em; text-align: center; }
```

## Fixed-layout considerations

When the user chose `fixed-layout`, each page is a single XHTML file whose viewport
is locked to the source page dimensions:

```xml
<meta name="viewport" content="width=1200, height=1800"/>
```

Then the body uses absolute-positioned `<div>`s with `page-break-after: always`. Text
blocks are positioned by original PDF coordinates, images are placed with CSS
`left`/`top`/`width`/`height` in CSS pixels (computed from the PDF's 1/72" grid).

## Embedded fonts

Fonts go in `OEBPS/fonts/`. Use `@font-face` in `base.css`:

```css
@font-face {
  font-family: "Source Serif 4";
  src: url("../fonts/SourceSerif4-Regular.otf") format("opentype");
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}
```

Include only the subset of glyphs actually used (tool: `pyftsubset`) to keep the file
size reasonable.

## Accessibility metadata

Include at minimum:

```xml
<meta property="schema:accessibilityFeature">structuralNavigation</meta>
<meta property="schema:accessibilityFeature">tableOfContents</meta>
<meta property="schema:accessibilityHazard">none</meta>
<meta property="schema:accessMode">textual</meta>
<meta property="schema:accessModeSufficient">textual</meta>
```
