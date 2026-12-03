# Repository conventions

## Hardware layer

- Keep Raspberry Pi GPIO and peripheral calls in `backend/hardware/` modules named `hw_*.py`.
- Call hardware operations from services; controllers and repositories must not access hardware directly.

## Repository layer

- Keep all SQL execution in the repository layer; other layers must call repository methods instead of accessing the database directly.
- Define each SQL query as a named local variable inside the repository function, separately from its `execute()` call.
- Use SQLite named placeholders such as `:ip_address` with an explicit parameter mapping; avoid positional `?` placeholders and never interpolate values into SQL.
- Format SQL as readable, consistently indented multi-line statements when practical.
- In `CREATE TABLE` statements, declare columns first, then place table-level `CHECK`, `FOREIGN KEY`, `UNIQUE`, and other constraints on separate lines after the column declarations.
- Execute no more than one SQL statement in each repository function. Combine related work into one SQL statement when needed.
