# Structura Proiect

```
Lead Generator - WebClinix/
│
├── gui_app.py                    # Aplicatia GUI principala
│
├── leadgen/                      # Pachet Python principal
│   ├── __init__.py              # Initializare pachet
│   ├── crawler_listafirme.py   # Crawler automat pentru listafirme.ro
│   ├── scraper_listafirme.py   # Scraper specializat pentru pagini companii
│   ├── exporter.py              # Export CSV/JSON
│   └── utils.py                 # Functii utilitare
│
├── leads_database.json          # Baza de date permanenta cu companii
├── crawler_checkpoint.json      # Checkpoint pentru continuare crawl
│
├── requirements.txt             # Dependinte Python
├── README.md                    # Documentatie principala
└── .gitignore                   # Fisiere ignorate de Git
```

## Fisiere de date:

- **leads_database.json**: Contine toate companiile colectate (persistente)
- **crawler_checkpoint.json**: Salveaza progresul crawl-ului (URLs vizitate, companii gasite)

## Module principale:

- **gui_app.py**: Interfata grafica Tkinter cu terminal live, progress bar, tabel companii
- **crawler_listafirme.py**: Logica de crawling automat (gaseste pagini, extrage link-uri companii)
- **scraper_listafirme.py**: Parseaza paginile individuale de companii
- **exporter.py**: Exporta datele in CSV sau JSON
- **utils.py**: Validare email, normalizare URL, robots.txt checker, logging


