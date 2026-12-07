import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = ROOT / "database" / "schema.sql"
OUTPUT = Path(__file__).resolve().parent

sql = SCHEMA.read_text(encoding="utf-8")

tables = {}

pattern = r"CREATE TABLE IF NOT EXISTS\s+(\w+)\s*\((.*?)\n\);"

for match in re.finditer(pattern, sql, re.I | re.S):
    tables[match.group(1)] = match.group(2)

relationships = []
documentation = ["# PHARMAPOS Physical Database Model\n"]

for table, body in tables.items():
    documentation.append(f"\n## {table}\n")
    documentation.append("| Column | Data Type | Constraints |")
    documentation.append("|---|---|---|")

    for line in body.splitlines():
        line = line.strip().rstrip(",")

        match = re.match(r"(\w+)\s+(.+)", line)

        if not match:
            continue

        column, definition = match.groups()

        if column.upper() in {
            "CONSTRAINT", "PRIMARY", "FOREIGN",
            "UNIQUE", "CHECK"
        }:
            continue

        data_type = definition.split()[0]
        constraints = []

        if "PRIMARY KEY" in definition.upper():
            constraints.append("PK")

        if "NOT NULL" in definition.upper():
            constraints.append("NOT NULL")

        fk = re.search(
            r"REFERENCES\s+(\w+)\s*\((\w+)\)",
            definition,
            re.I
        )

        if fk:
            relationships.append(
                (table, column, fk.group(1), fk.group(2))
            )
            constraints.append("FK")

        documentation.append(
            f"| {column} | {data_type} | "
            f"{', '.join(constraints) or '-'} |"
        )
# Detect foreign keys where REFERENCES is on a separate line.
relationships.clear()

for table, body in tables.items():
    pattern = r"(\w+)\s+[^,]*?REFERENCES\s+(\w+)\s*\((\w+)\)"

    for match in re.finditer(pattern, body, re.I | re.S):
        column, parent, parent_column = match.groups()

        relationships.append(
            (table, column, parent, parent_column)
        )
documentation.append("\n## Relationships\n")
documentation.append("| Child | Parent |")
documentation.append("|---|---|")

for child, column, parent, parent_column in relationships:
    documentation.append(
        f"| {child}.{column} | {parent}.{parent_column} |"
    )

(OUTPUT / "physical_model_documentation.md").write_text(
    "\n".join(documentation),
    encoding="utf-8"
)

print("Physical model documentation generated.")
print("Tables:", len(tables))
print("Foreign keys:", len(relationships))