-- virgolette.lua — rende le citazioni marcate (Quoted) con le virgolette dello stile scelto.
-- Uso: pandoc ... --lua-filter=virgolette.lua -M virgolette=caporali|alte|originali
local stile = "caporali"

local function leggi_meta(m)
  if m.virgolette then stile = pandoc.utils.stringify(m.virgolette) end
end

local function quoted(el)
  if stile == "originali" then return nil end
  local apre, chiude
  if el.quotetype == "DoubleQuote" then
    if stile == "caporali" then apre, chiude = "«", "»" else apre, chiude = "“", "”" end
  else
    apre, chiude = "‘", "’"
  end
  local out = pandoc.Inlines({pandoc.Str(apre)})
  out:extend(el.content)
  out:insert(pandoc.Str(chiude))
  return out
end

return { {Meta = leggi_meta}, {Quoted = quoted} }
