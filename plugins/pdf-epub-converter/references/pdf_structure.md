# PDF Structure Reference

`epub_to_pdf.py` produces PDFs using `WeasyPrint` as the HTML+CSS→PDF engine and
`pikepdf` for post-processing (PDF/A conformance, font embedding, metadata). This
reference documents the PDF object model we care about during conversion.

## Catalog and metadata

The root object is the `/Catalog`. We set:

```
/Type /Catalog
/Pages …
/Lang (it-IT)                          # drives hyphenation & accessibility
/ViewerPreferences << /DisplayDocTitle true >>
/PageLayout /TwoPageRight               # or /OneColumn for reading flow
/PageMode /UseOutlines
/Names << /Dests … /EmbeddedFiles … >>
/OpenAction [1 0 R /Fit]
/MarkInfo << /Marked true >>            # tagged PDF for accessibility
/StructTreeRoot …                       # structure tree, required for PDF/UA
/Metadata …                             # XMP packet in /Metadata stream
```

## Page tree

Each page has:

```
/Type /Page
/Parent …
/MediaBox [0 0 420.94 595.28]          # A5 portrait in points (1/72")
/CropBox [0 0 420.94 595.28]
/BleedBox                               # if bleed requested (+3mm)
/TrimBox
/Resources << /Font … /XObject … /ColorSpace … /Properties … >>
/Contents …
/StructParents …                        # links to struct tree for tagged PDF
/Tabs /S                                # structure-based tab order (accessibility)
```

## Fonts

Embed all fonts the document references. Allowed font programs:

- Type1 (`/Type /Font /Subtype /Type1`)
- TrueType (`/Subtype /TrueType`)
- OpenType CFF (`/Subtype /Type0 /DescendantFonts [ /CIDFontType0 ]`)
- OpenType TrueType (`/Subtype /Type0 /DescendantFonts [ /CIDFontType2 ]`)

Always include the `/ToUnicode` CMap so text extraction and accessibility readers work
correctly. Failure to embed `ToUnicode` is the single largest cause of criterion E3
("glyph integrity") failures on round-trip tests.

## Images

Use `/XObject /Subtype /Image` with:

```
/Width …  /Height …
/BitsPerComponent 8
/ColorSpace /DeviceRGB              # or /DeviceCMYK for print-ready-pdf
/Filter /DCTDecode                  # JPEG, preferred for photos
/Filter /FlateDecode                # PNG-equivalent, for line art
/Filter [ /JPXDecode ]              # JPEG 2000, when supported
```

For PDF/A-2b we embed an `/Intent` ICC profile (sRGB IEC61966-2.1) in the output
intent and keep all image colour spaces bound to it.

## Annotations we preserve or add

- `/Link` with `/Subtype /Link` for internal cross-references and TOC entries.
- `/Widget` for form fields — preserved, never created.
- `/Popup` with notes — preserved from EPUB's `<aside epub:type="footnote">`.

## Structure tree (tagged PDF)

Critical for accessibility and for reliable round-tripping back to EPUB. Main tag
elements we emit:

- `/Document`
- `/Part`
- `/Sect`
- `/H1`, `/H2`, `/H3`, `/H4`, `/H5`, `/H6`
- `/P`
- `/L`, `/LI`, `/Lbl`, `/LBody`
- `/Figure` with `/Alt` attribute
- `/Table`, `/TR`, `/TH`, `/TD`
- `/Note` for footnotes
- `/Quote`, `/BlockQuote`

## PDF/A-2b specifics

When `--output-profile print-ready-pdf` is selected, `epub_to_pdf.py` post-processes
the file with `pikepdf` to:

1. Strip `/XFA`, JavaScript, embedded multimedia (all forbidden in PDF/A).
2. Embed all fonts used (including the `/ToUnicode` CMap).
3. Add an `/OutputIntent` entry bound to sRGB or FOGRA39 (user-selectable).
4. Set the XMP packet metadata fields `pdfaid:part = 2` and `pdfaid:conformance = B`.
5. Validate with `veraPDF` and fail loudly if non-conformant.

## Linearization

Optional. Enable for digital-pdf profile to allow fast-web-view in browsers.
`pikepdf.save(..., linearize=True)`.
