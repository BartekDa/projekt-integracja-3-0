# Import CSV do SQLite

Skrypt odczytuje dane kursantów z `data/students.csv` i zapisuje je w bazie SQLite. Ponowny import aktualizuje rekordy według `source_id`. W przypadku błędu skrypt wyświetla komunikat, a błąd zapisu wycofuje całą partię.

W katalogu projektu uruchom polecenie w Pythonie 3.11 lub nowszym.

```bash
python3 importer.py
```

Wynik importu znajdziesz w `data/integration.db`.
