<!-- ABOUTME: The demo: the change, the eleven places it breaks, and the commands in stage order. -->
<!-- ABOUTME: Every command here was run on 2026-12-19. -->

# Demo

## The change

AWS CardDemo is a public credit card application in COBOL. The request: widen the merchant ZIP code from
10 to 15 characters in `app/cpy/CVTRA05Y.cpy` and keep the record at 350 bytes.

The edit takes two lines. It moves the card number from byte 263 to 268 and the processing
time from byte 305 to 310. The statement job sorts on byte 263, so it would sort on the last five
characters of the ZIP code and part of the card number. Nothing in the job
checks for that.

```text
CVTRA05Y          the copybook that changes
  CBTRN02C        a program that includes it and writes the file
    TRANSACT      the file that holds its records
      CREASTMT    the job that sorts the file by bytes 263 to 278
```

`CREASTMT.JCL` does not contain the name of the copybook or the field.

## The eleven dependents

| File | What depends on the layout |
|---|---|
| `app/jcl/CREASTMT.JCL:53` | Sort key |
| `app/jcl/CREASTMT.JCL:54` | Record rebuilt after the sort |
| `app/cpy/COSTM01.CPY` | Layout of the rebuilt record |
| `app/jcl/TRANFILE.jcl:84` | Timestamp index |
| `app/jcl/TRANIDX.jcl:27` | Timestamp index, second definition |
| `app/jcl/TRANREPT.jcl:41` | Report sort and date filter |
| `app/proc/TRANREPT.prc:39` | The same in a procedure |
| `app/cbl/CORPT00C.cbl:100` | The same inside a COBOL program's strings |
| `samples/jcl/SORTTEST.jcl:23` | The same in a sample job |
| `app/cbl/CBTRN03C.cbl:63` | Record described by hand |
| `app/cpy/CVEXPORT.cpy` | Export field, still 10 characters |

## Stage order

1. Check the setup.

   ```bash
   uv run context-engine check
   ```

2. Show the briefing. The sort key is on the first line.

   ```bash
   uv run context-engine brief "Widen TRAN-MERCHANT-ZIP in app/cpy/CVTRA05Y.cpy from 10 to 15 characters."
   ```

3. Run the change with and without the engine. The plain run takes about 10 seconds and the engine run
   about 80, because the agent now fixes the dependents.

   ```bash
   uv run context-engine demo --model haiku --task short --runs 1
   ```

   For the harder version, four changes and 18 dependents, use `--task release`. A run takes one to five
   minutes, so show the recorded results.
   The briefing was tuned on that task. `--task unseen` is the fairer one to show: three changes and 11
   dependents that it was not tuned for.

4. Split the change among ten sub-agents.

   ```bash
   uv run context-engine lanes --model haiku
   ```

5. Show the echo failure and the checks that stop it.

   ```bash
   uv run context-engine echo --runs 1
   ```

Steps 3 to 5 call Claude through Claude Code and overwrite their files under `results/`. Use
`git checkout results` to restore the recorded runs, which are also the fallback when the network fails.
