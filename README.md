# Import CSV do SQLite

Skrypt importuje dane kursantów z `data/students.csv` do `data/integration.db`. Ponowny import aktualizuje rekordy według `source_id`. Błąd zapisu wycofuje całą partię.

Wymagane są Java 17 i Maven. W katalogu projektu uruchom:

```bash
mvn -q compile exec:java
```
