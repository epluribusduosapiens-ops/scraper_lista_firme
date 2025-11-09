# Lead Generator - ListaFirme.ro

Aplicatie GUI pentru colectarea automata de lead-uri (companii cu email si website) de pe listafirme.ro.

## Instalare

```bash
pip install -r requirements.txt
```

## Utilizare

Porneste aplicatia GUI:

```bash
python gui_app.py
```

### Functionalitati:

- **START CRAWLING**: Porneste colectarea automata de companii
- **STOP CRAWLING**: Opreste procesul (datele sunt salvate automat)
- **EXPORT CSV**: Exporta companiile gasite in format CSV
- **CLEAR DATABASE**: Sterge toate companiile din baza de date

### Caracteristici:

- Colecteaza doar companii cu EMAIL si WEBSITE
- Protectie impotriva duplicatelor
- Checkpoint automat (continua de unde a ramas)
- Baza de date persistenta (leads_database.json)
- Rate limiting (2s intre cereri)
- Terminal live cu progres in timp real

## Fisiere importante:

- `gui_app.py` - Interfata grafica principala
- `leads_database.json` - Baza de date cu toate companiile
- `crawler_checkpoint.json` - Checkpoint pentru continuare
- `requirements.txt` - Dependinte Python

## Structura date:

Fiecare companie contine:
- Nume firma
- Email
- Website
- Oras
- Telefon
- URL profil ListaFirme

## Note:

- Aplicatia respecta robots.txt si foloseste rate limiting
- Datele sunt salvate automat la fiecare 5 companii
- La restart, aplicatia continua de unde a ramas


