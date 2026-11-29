[Türkçe](README.md) · **English** · [Portfolio](../../README.en.md)

# Arama Defterim | Reliable local saves

I wanted to save a call note, close the tool and reopen it in another browser. Each session reads the same JSON file from the application folder. A local Python service writes to a temporary file and atomically replaces the original when the write completes. Each edit also carries the revision the user opened.

On **29 November 2026**, the folder-save edition’s Python `unittest` suite ran on Linux with temporary directories and synthetic records. **7 passed, 0 failed.**

| Scenario | Observed result |
| --- | --- |
| Save and reopen | Turkish characters, additional fields and the previous backup were preserved. |
| Disk full | The error propagated and the existing file remained intact. |
| Damaged JSON | Reading raised an error and preserved the damaged file for inspection. |
| Two tabs editing the same record | The first save succeeded. The stale second revision was rejected. |
| First run and update | The first run created a file. An update preserved existing records. |
| Second writer process | A folder lock blocked the second writer and was released after the first closed. |
| Local service access | A valid session could read the records. Unauthorized requests and requests from other origins were rejected. |
