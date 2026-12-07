# Import CSV do SQLite

Skrypt importuje dane kursantów z `data/students.csv` do `data/integration.db`. Ponowny import aktualizuje rekordy według `source_id`. Błąd zapisu wycofuje całą partię.

W katalogu projektu uruchom polecenie w Pythonie 3.11 lub nowszym.

```bash
python3 importer.py
```
