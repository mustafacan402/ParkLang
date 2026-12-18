# ParkLang

ParkLang is a domain-specific language for simulating parking operations. A `.park` program defines the lot capacity, hourly rate, entry and exit rules, and vehicle events. The Python desktop application lets you inspect each stage of analysis and watch the program run in an animated parking lot.

Developed for **Compiler Design, Project P5 — Smart Parking Simulation**. The interface is in Turkish. This guide pairs the on-screen labels with their English meanings.

## Example program

```text
PARKING CAPACITY 2;
PRICE 50 PER HOUR;

WHEN ENTER {
    IF FREE > 0 { ASSIGN SLOT; }
    ELSE { REJECT; }
}
WHEN EXIT { CALCULATE FEE; RELEASE SLOT; }

ARRIVE car1 AT 09:00;
DEPART car1 AT 11:00;
```

At 09:00, `car1` takes space 01. At 11:00, the interpreter charges 100 TL for two hours and releases the space. Both spaces are now free.

## Installation

ParkLang was tested on Windows with 64-bit Python 3.11. The first installation requires an internet connection to download the dependencies.

The repository includes a machine-specific `.venv` directory. Create a fresh environment on your computer. To keep the bundled environment untouched, open PowerShell in the project root and run the following commands.

```powershell
python -m venv .venv-local
.\.venv-local\Scripts\python.exe -m pip install -r requirements.txt
.\.venv-local\Scripts\python.exe -m parklang
```

For subsequent launches, run the last command again. The commands below use `.venv-local`.

**Windows launcher.** If you already have a working local environment named `.venv`, double-click **ParkLang.cmd**. The launcher looks specifically for `.venv\Scripts\python.exe`. If you use that environment, replace `.venv-local` with `.venv` in the commands below.

## Run a simulation

1. Launch ParkLang. The application automatically analyzes the first example.
2. Select **Dosya aç** (Open file) and choose [08-sunum.park](ornekler/08-sunum.park).
3. Click **Çalıştır** (Run) to execute the validated program. Each run starts with an empty parking lot.
4. Open **Simülasyon** (Simulation) to watch the vehicles move. **Çıktı** (Output) shows the event log, total revenue, and final counts of occupied and available spaces.

After editing the source, click **Analiz et** (Analyze), then **Çalıştır** (Run). A lexical, syntax, or semantic error disables execution. Edits stay in memory until you open another file.

### Trace an event back to the source

Open [05-dolu-otopark.park](ornekler/05-dolu-otopark.park) and click **Çalıştır**. Then follow `car3` through its two attempts to enter the lot.

1. Switch to **Çıktı**. Playback pauses and the table selects the current event.
2. Select the rejection at 10:00. The editor highlights the corresponding command. Return to **Simülasyon** to see both spaces occupied and revenue at 0 TL.
3. In **Çıktı**, select the 11:00 entry for `car3`. The simulation now shows `car3` in space 01 and revenue of 100 TL. Click **Oynat** (Play) to resume.

**Çıktı** summarizes the entire run. **Simülasyon** shows the state immediately after the selected event. Final revenue in this example is 250 TL.

### Playback controls

- Green spaces are free. Coral spaces show the parked vehicle ID and space number.
- **Duraklat** (Pause) freezes the animation. **Oynat** (Play) resumes it. **Başa dön** (Reset) clears the lot and resets revenue.
- Use **İleri** (Next), **Geri** (Back), or the event slider to jump to the end of an event. Playback speeds range from 0.5× to 4×.
- The clock and source highlight follow the current event. Occupancy and revenue update when the movement finishes.
- For lots with more than 12 spaces, use the page arrows. Playback automatically switches to the relevant page.
- Switching tabs or opening the file picker pauses playback. Canceling the picker preserves the open program and playback position. Resume from **Simülasyon**.

## Sample programs

The [examples directory](ornekler/) contains 20 programs covering valid scenarios and intentional errors.

| File | Expected behavior |
| --- | --- |
| [01-otopark.park](ornekler/01-otopark.park) | `car1` pays 100 TL for two hours. All 12 spaces are free at the end. |
| [04-tekrar-giris.park](ornekler/04-tekrar-giris.park) | The editor highlights the second entry for `car1`. The error includes the original arrival time and line number. |
| [05-dolu-otopark.park](ornekler/05-dolu-otopark.park) | Seven events, one rejected entry, and 250 TL in revenue. On its second attempt, `car3` takes space 01. |
| [06-kapasite-asimi.park](ornekler/06-kapasite-asimi.park) | The entry rule selects `ASSIGN SLOT` when the lot is full. Semantic analysis flags `car3`. |
| [07-dakika-hesabi.park](ornekler/07-dakika-hesabi.park) | A 90-minute stay costs 75 TL. `car2` and `car3` remain parked. |
| [08-sunum.park](ornekler/08-sunum.park) | After 12 events, six spaces are occupied, six are free, and revenue is 237.50 TL. `car9` takes the newly available space 02. |

## How ParkLang works

1. **Scanner.** The scanner converts source text into tokens and records each token’s lexeme, line, and column.
2. **Canonical LR(1) parser.** The parser builds a parse tree from the [BNF grammar](grammar/ParkLang.bnf). An `Accept` decision confirms that the syntax is valid.
3. **Semantic analysis.** A temporary record of active vehicles lets the analyzer check entry conditions, timestamps, and event order. It stops at the first error. The parse tree remains available for inspection, but the program cannot run. Editing the source clears the previous validation result and output.
4. **Interpreter.** The interpreter visits events in source order and evaluates the selected branch of `WHEN ENTER` for each arrival. `ASSIGN SLOT` selects the lowest-numbered available space. `REJECT` records a denied entry without changing occupancy or revenue.
5. **Exit and billing.** The `WHEN EXIT` block runs `CALCULATE FEE` before `RELEASE SLOT`. The interpreter calculates each fee by the minute, rounds it to the nearest kuruş (0.01 TL), and adds it to revenue.

### Inspect the parse tree

Click a green branch in **Parse Tree** to highlight its source text and display the grammar rule below the tree. Blue leaves represent tokens. Orange ε represents an empty production.

Use **Tümünü aç** (Expand all) to view the full tree or **Özet** (Overview) to return to the main branches. Zoom with the mouse wheel and drag the background to pan. Editing the source clears the tree. Click **Analiz et** to rebuild it.

### Explore tokens, parser steps, and errors

- Select a row in **Token** to highlight the corresponding source text.
- Open [02-hatali-saat.park](ornekler/02-hatali-saat.park). Change `09:7` to `09:07` on line 5 and analyze again. The scanner requires two minute digits. By contrast, `25:85` has the correct shape for a `TIME` token but fails the semantic range check.
- Open [03-eksik-noktali-virgul.park](ornekler/03-eksik-noktali-virgul.park). The parser encounters `DEPART` on line 6 while expecting a semicolon. Add `;` at the end of line 5 and analyze again.
- Select a **Reduce** row in **LR(1) adımları** (LR(1) steps) to see the production below the table. The editor highlights the current lookahead token.
- Open **Grammar**, **Item Sets**, and **ACTION / GOTO** to inspect the productions, item sets, and parsing tables.

### Regenerate the parser tables

The application rebuilds its tables from the BNF file at startup. Run the following command from the project root to overwrite the [LR(1) table export](grammar/LR1-Tablolar.txt).

```powershell
.\.venv-local\Scripts\python.exe -m parklang.parser
```

## Tests and validation

Check installed dependencies, run the full test suite, and validate the grammar with these commands.

```powershell
.\.venv-local\Scripts\python.exe -m pip check
.\.venv-local\Scripts\python.exe -m unittest discover -s tests -v
.\.venv-local\Scripts\python.exe grammar/dogrula.py
```

To run only the 20 sample programs, use the scenario test suite.

```powershell
.\.venv-local\Scripts\python.exe -m unittest tests.test_senaryolar -v
```

To regenerate the HTML report and PNG images, open a separate PowerShell window in the project root. The following command replaces the existing test report after the tests pass.

```powershell
.\.venv-local\Scripts\python.exe -m tests.kanitlar
```

## Project files

- [Grammar](grammar/ParkLang.bnf), [language specification](grammar/Dil-Tanimi.md), and [grammar validation results](grammar/Grammar-Dogrulama.md)
- [Application entry point](parklang/__main__.py), [main window](parklang/ui.py), and [setup tests](tests/test_kurulum.py)
- [Scanner](parklang/scanner.py), [DFA transitions](grammar/Scanner.md), and [scanner tests](tests/test_scanner.py)
- [Parser](parklang/parser.py) and [parser conflict tests](tests/test_parser.py)
- [Parse tree viewer](parklang/agac.py) and [tree tests](tests/test_agac.py)
- [Semantic analysis](parklang/semantic.py) and [event validation tests](tests/test_semantic.py)
- [Interpreter](parklang/interpreter.py), [output panel](parklang/cikti.py), and [execution tests](tests/test_interpreter.py)
- [Simulation](parklang/simulasyon.py), [parking lot renderer](parklang/otopark.py), [editor](parklang/editor.py), and [playback tests](tests/test_simulasyon.py)
- [End-to-end integration tests](tests/test_entegrasyon.py) and [pinned dependencies](requirements.txt)

## Local course materials

These local materials are not included in the repository. Keep the original directory structure when viewing local materials.

- **Stage 12 — Test results.** Open `output/testler/Test-Sonuclari.html` after generating the report. Select a scenario in the first table to compare its source, expected result, and actual result. The report includes event logs and parse tree images for eight valid programs and error messages for twelve invalid programs.
- **Stage 13 — Technical report.** Read `output/rapor/ParkLang-Teknik-Rapor.pdf` or edit `output/rapor/ParkLang-Teknik-Rapor.docx` if you have the course materials.
- **Stage 14 — Presentation and rehearsal.** Open `output/sunum/ParkLang-Sunum.html` if available. Navigate with the arrow keys. Press **N** for speaker notes, **F** for full screen with notes hidden, and **Esc** to exit full screen. **Canlı demo** (Live demo) opens the rehearsal steps on the final slide. Launch ParkLang separately for the demonstration.
- **Project tracking guide.** The local PDF is `output/pdf/ParkLang-Proje-Takip-Rehberi.pdf`.
