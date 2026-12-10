<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf"
         version="3.0"
         unique-identifier="book-id"
         prefix="rendition: http://www.idpf.org/vocab/rendition/#">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="book-id">{IDENTIFIER}</dc:identifier>
    <dc:title>{TITLE}</dc:title>
    <dc:language>{LANGUAGE}</dc:language>
    <dc:creator>{CREATOR}</dc:creator>
    <dc:date>{DATE}</dc:date>
    <meta property="dcterms:modified">{MODIFIED_ISO}</meta>
    <meta property="schema:accessibilityFeature">structuralNavigation</meta>
    <meta property="schema:accessibilityFeature">tableOfContents</meta>
    <meta property="schema:accessibilityHazard">none</meta>
    <meta property="schema:accessMode">textual</meta>
    <meta property="schema:accessModeSufficient">textual</meta>
    {FIXED_LAYOUT_META}
  </metadata>
  <manifest>
    <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
    <item id="css-base" href="styles/base.css" media-type="text/css"/>
    {MANIFEST_ITEMS}
  </manifest>
  <spine>
    {SPINE_ITEMS}
  </spine>
</package>
