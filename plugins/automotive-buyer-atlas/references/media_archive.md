# Archivio manuali, articoli e video

Creare `media_manifest.json` prima dell’acquisizione. Registrare ogni risorsa trovata, anche se non scaricabile. Usare `scripts/archive_media.py` per acquisire soltanto `download_policy=authorized` con URL diretto pubblico.

Non aggirare DRM, paywall, login, token, streaming protetto o restrizioni della piattaforma. Per articoli e video senza download autorizzato conservare URL, metadati, abstract originale e stato `link_only`. Non ripubblicare testo integrale o video protetti.

Ogni file locale deve avere MIME, byte, SHA-256, origine e data. Distinguere manuale utente, guida rapida, brochure, manuale tecnico pubblico, bollettino, articolo e video. Non chiamare “manuale d’officina” un documento che non lo è.

Il gate è verde soltanto se tutti i record hanno una decisione di download esplicita, i file autorizzati sono acquisiti o motivati come falliti, i checksum coincidono e nessun record `downloaded` punta a un file mancante.
