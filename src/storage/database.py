
import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATABASE_PATH = PROJECT_ROOT / "data" / "farm.db"


def initialize_database(
    database_path: str | Path = DEFAULT_DATABASE_PATH,
) -> None:

    database_path = Path(database_path)
    database_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(database_path)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS animals (
                id INTEGER PRIMARY KEY,
                tag_number TEXT NOT NULL UNIQUE
                    CHECK (length(trim(tag_number)) > 0),
                name TEXT NOT NULL DEFAULT '',
                species TEXT NOT NULL
                    CHECK (species IN ('корова', 'коза', 'овца')),
                sex TEXT NOT NULL
                    CHECK (sex IN ('female', 'male')),
                birth_date TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'active'
                    CHECK (status IN ('active', 'archived'))
            );

            CREATE TABLE IF NOT EXISTS milk_records (
                id INTEGER PRIMARY KEY,
                animal_id INTEGER NOT NULL,
                record_date TEXT NOT NULL,
                liters REAL NOT NULL CHECK (liters > 0),

                FOREIGN KEY (animal_id)
                    REFERENCES animals(id)
                    ON DELETE RESTRICT,

                UNIQUE (animal_id, record_date)
            );

            CREATE TABLE IF NOT EXISTS procedures (
                id INTEGER PRIMARY KEY,
                animal_id INTEGER NOT NULL,
                procedure_date TEXT NOT NULL,
                title TEXT NOT NULL
                    CHECK (length(trim(title)) > 0),
                notes TEXT NOT NULL DEFAULT '',

                FOREIGN KEY (animal_id)
                    REFERENCES animals(id)
                    ON DELETE RESTRICT
            );
            """
        )
        connection.commit()
    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
    print(f"База данных подготовлена: {DEFAULT_DATABASE_PATH}")