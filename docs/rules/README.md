# Working rules

How the team makes and changes the project's inputs. Each rule set is short; read it before the matching work.

| Rules | Read before |
|---|---|
| [`SYNTHETIC_NOTES.md`](SYNTHETIC_NOTES.md) | Designing scenarios, changing a generation prompt, or touching pilot data |
| [`EVAL_ANSWERS.md`](EVAL_ANSWERS.md) | Writing, editing or freezing reference answers in `eval/answers/` |
| [`SOURCE_REGISTER.md`](SOURCE_REGISTER.md) | Adding a dated source to `research/source_register.csv` |
| [`SPEC_UPDATES.md`](SPEC_UPDATES.md) | Recording an agreed decision in `docs/SPEC.md` and `docs/ASSUMPTIONS.md` |

The rules the code itself enforces (no future leakage, safety kept separate, evidence quoted word for word, and the
rest) are listed in the main README and checked by `tests/test_invariants.py`.
