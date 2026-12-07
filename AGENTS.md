# AGENTS.md

## Project layout

- PRF 2025 highway-accident analysis split into staged deliverables: `py/01_prep` through `py/07_implementation`, three SQL projects under `sql/`, and Power BI artifacts under `pbi/`.
- No package manifest, build, test, lint, formatter, or CI config exists. Verification means running the affected script from its own directory.
- Python dependencies: `pandas`, `numpy`, `matplotlib`; `py/07_implementation` also needs `scikit-learn`. Versions are not pinned.

## Running Python

- Scripts use cwd-relative data paths, so run them from their own directory, not the repo root:
  - `cd py/01_prep && python u4-atvp.py`
  - `cd py/02_investigation && python u4-atv.py`
  - `cd py/03_exploration && python main.py`
  - `cd py/04_eda/notebooks && python main.py`
  - `cd py/05_decision/notebooks && python main.py`
  - `cd py/06_statistics/notebooks && python main.py`
  - `cd py/07_implementation/notebooks && python main.py`
- Set `MPLBACKEND=Agg` for headless runs; several scripts call `plt.show()`.
- Python files use jupytext percent format (`# %%`); keep the cell markers. `.ipynb` files are gitignored, so edit the `.py` source.

## Data formats

- Python/SQL raw `acidentes2025.csv`: semicolon-separated, `latin1`, 31 columns, 72,529 rows. Load with `pd.read_csv(..., sep=";", encoding="latin1", low_memory=False)`.
- The source text contains mojibake (e.g. `Interseï¿½ï¿½o`); keep `latin1` to match existing scripts and outputs.
- `py/01_prep` does not save its transformed dataframe. The canonical analytical export is `sql/01_Projeto_PRF/resultados/base_analitica_sql.csv`; copies in `py/02`, `py/04`, and `py/06` match it, while `py/03` has an older copy. Regenerate via SQL and copy it into the stage data folders if needed.
- PBI CSVs under `pbi/` use a different format: comma-separated, UTF-8, 32 columns, already including `acidente_fatal` and `mes`.
- Target is `acidente_fatal = mortos >= 1`. For modeling, exclude outcome columns (`mortos`, `feridos*`, `ilesos`, `ignorados`, `pessoas`, `classificacao_acidente`) and high-cardinality `municipio`.

## SQL

- Run SQL from each project directory because paths are relative (`dados_brutos/...`, `resultados/...`).
- `sql/01_Projeto_PRF` and `sql/02_Projeto_PRF_Inv` use DuckDB. The bundled `duckdb.exe`/`sqlite3.exe` are Windows binaries; on Linux use system tools or install DuckDB.
- `sql/03_Projeto_PRF_SQLite` is mixed: `prf_2025.sqlite` is a SQLite CLI script, while `sql/modulo3_sqlite.sql` is DuckDB SQL (`read_csv_auto`, `COPY`). Do not run the latter with `sqlite3`; it also has a `condicao_meteorologica` typo.

## Power BI

- `.pbix` and PDF files are binary deliverables; edit the Markdown/DAX notes in `pbi/01_analysis/md` or the validation script instead.
- `pbi/01_analysis/evidencias/validacao/06_relatorio.py` reads `../modelo_dados/acidentes2025.csv` with `sep=","` and `encoding="utf-8"`; run it from that folder.
