# Career library

One place for every project, job, course, ability and story. Resumes, the portfolio and application forms take facts from here.
This repo is public. `visibility = "private"` only keeps a fact out of exports: anyone can still read it here.

| File | Holds |
| --- | --- |
| `entries/*.toml` | One project or job each: role, date, link, and its facts |
| `education.toml` | Schools and courses |
| `claimed-skills.toml` | The skills that each resume names |
| `stories/*.md` | True answers for forms and interviews |

## A fact

| Field | Meaning |
| --- | --- |
| `text` | The claim, ready for a resume. Two facts may tell the same work for different roles |
| `skills` | The abilities that this fact proves |
| `part` | `mine`, `shared` or `team` |
| `tracks` | The resumes that use it now |
| `visibility` | `public` or `private`. New facts start as `private` until the owner says yes. A public job with only private facts shows its company, title and dates |
| `evidence`, `checked` | Where the proof is, and the date when someone compared the claim with it. Empty means not checked yet |
| `verdict`, `better` | The result of the check (`supported`, `confirmed` by the owner without public proof, `partly`, `not found`, `contradicted`), and a text that the proof supports |

Phone, email, address, transcript and work authorization do not belong here. Keep them in a local ignored file.
Application status belongs in `applications`.

## Commands

Python 3.11 or later, no packages.

```sh
python3 library.py check
python3 library.py skills
python3 library.py export ../resume/data/experience.json          # show the differences
python3 library.py export ../resume/data/experience.json --write  # apply them
python3 -m unittest
```

`export` copies only public facts, and never copies notes, repo names or evidence.

## Choose and order facts for a resume

1. **Required first.** Lead with the project that proves what the posting requires.
2. **Closest work.** Then the project that is most like the daily work of the role.
3. **Strongest proof.** Prefer a result, a number, an award or a shipped product.
4. **My part.** Prefer `mine` over `shared`, and `shared` over `team`.
5. **Newest.** Use the date only to break a tie.
6. **New information.** Drop a fact that proves something the page already shows.

Inside a project, the first bullet says what I built and with which tools. The next ones say what changed for players or the team.

## Next

- Add the portfolio projects, the older jobs and the undergraduate work.
- Find evidence for the facts whose `checked` field is empty.
