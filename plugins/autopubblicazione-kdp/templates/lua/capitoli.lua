-- capitoli.lua — etichetta di capitolo negli ebook ("Capitolo 1", "Capitolo I", "Capitolo uno").
-- I titoli con classe .unnumbered o .unlisted (pagine di servizio) non sono numerati.
local modo, etichetta, parole = "arabi", "Capitolo", {}
local n = 0
local romani = {"I","II","III","IV","V","VI","VII","VIII","IX","X","XI","XII","XIII","XIV","XV","XVI","XVII",
  "XVIII","XIX","XX","XXI","XXII","XXIII","XXIV","XXV","XXVI","XXVII","XXVIII","XXIX","XXX","XXXI","XXXII",
  "XXXIII","XXXIV","XXXV","XXXVI","XXXVII","XXXVIII","XXXIX","XL","XLI","XLII","XLIII","XLIV","XLV","XLVI",
  "XLVII","XLVIII","XLIX","L"}

local function leggi_meta(m)
  if m.numerazione_capitoli then modo = pandoc.utils.stringify(m.numerazione_capitoli) end
  if m.etichetta_capitolo then etichetta = pandoc.utils.stringify(m.etichetta_capitolo) end
  if m.numeri_in_lettere then
    for _, v in ipairs(m.numeri_in_lettere) do table.insert(parole, pandoc.utils.stringify(v)) end
  end
end

local function numero(k)
  if modo == "romani" then return romani[k] or tostring(k) end
  if modo == "parole" then return parole[k] or tostring(k) end
  return tostring(k)
end

local function header(h)
  if h.level ~= 1 or modo == "nessuna" then return nil end
  if h.classes:includes("unnumbered") or h.classes:includes("unlisted") then return nil end
  n = n + 1
  local et = pandoc.Span({pandoc.Str(etichetta .. " " .. numero(n))}, {class = "etichetta-capitolo"})
  local contenuto = pandoc.Inlines({et, pandoc.Space()})
  contenuto:extend(h.content)
  h.content = contenuto
  return h
end

return { {Meta = leggi_meta}, {Header = header} }
