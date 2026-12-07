import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.DriverManager;
import java.time.LocalDate;
import java.util.HashSet;
import java.util.List;
import org.apache.commons.csv.CSVFormat;

public class Importer {
    private static final List<String> HEADER = List.of(
        "source_id", "first_name", "last_name", "email",
        "course_category", "status", "registered_at"
    );
    private static final String UPSERT = """
        INSERT INTO students (source_id, first_name, last_name, email,
                              course_category, status, registered_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(source_id) DO UPDATE SET
            first_name = excluded.first_name, last_name = excluded.last_name,
            email = excluded.email, course_category = excluded.course_category,
            status = excluded.status, registered_at = excluded.registered_at,
            imported_at = CURRENT_TIMESTAMP
        """;

    public static void main(String[] args) {
        try {
            System.out.println("Zaimportowano rekordy: " + importStudents() + ".");
        } catch (Exception error) {
            throw new IllegalStateException("Błąd importu: " + error.getMessage(), error);
        }
    }

    private static int importStudents() throws Exception {
        var format = CSVFormat.DEFAULT.builder().setDelimiter(';').setTrim(true)
            .setHeader().setSkipHeaderRecord(true).get();
        try (var reader = Files.newBufferedReader(Path.of("data/students.csv"));
             var csv = format.parse(reader);
             var db = DriverManager.getConnection("jdbc:sqlite:data/integration.db")) {
            if (!csv.getHeaderNames().equals(HEADER)) {
                throw new IllegalArgumentException("Niepoprawny nagłówek CSV.");
            }
            try (var statement = db.createStatement()) {
                statement.execute(Files.readString(Path.of("schema.sql")));
            }
            db.setAutoCommit(false);
            try (var statement = db.prepareStatement(UPSERT)) {
                var ids = new HashSet<String>();
                for (var row : csv) {
                    if (row.size() != HEADER.size() || row.toList().stream().anyMatch(String::isBlank)) {
                        throw new IllegalArgumentException("Niepoprawne pola rekordu " + row.getRecordNumber());
                    }
                    if (!ids.add(row.get(0)) || !row.get(3).matches("[^\\s@]+@[^\\s@]+\\.[^\\s@]+")) {
                        throw new IllegalArgumentException("Powtórzony identyfikator lub błędny e-mail w rekordzie "
                            + row.getRecordNumber());
                    }
                    LocalDate.parse(row.get(6));
                    for (int i = 0; i < HEADER.size(); i++) {
                        statement.setString(i + 1, row.get(i));
                    }
                    statement.executeUpdate();
                }
                if (ids.isEmpty()) {
                    throw new IllegalArgumentException("Plik CSV nie zawiera danych.");
                }
                db.commit();
                return ids.size();
            } catch (Exception error) {
                db.rollback();
                throw error;
            }
        }
    }
}
