# 0012. A picture's bytes are stored in the database, in a table of their own

- Status: Accepted
- Date: 22 December 2026
- Decided by: the owner, in the conversation that researched issue [#390](https://github.com/pvliesdonk/whatshisname/issues/390): setting Q15's question on 22 December 2026 ("The question is not 'what is faster', but 'when do pictures in the database become unwieldy slow'", [round 2](https://github.com/pvliesdonk/whatshisname/issues/390#issuecomment-7939589448)) and agreeing to its answer the same day ("All accepted.", [round 3](https://github.com/pvliesdonk/whatshisname/issues/390#issuecomment-7941366332)); then approving the verdict on 22 December 2026, after [#396](https://github.com/pvliesdonk/whatshisname/pull/396) merged ("Q27 was agreed. Lets do this", [comment](https://github.com/pvliesdonk/whatshisname/issues/390#issuecomment-7947328366)); and keeping the columns that describe a picture in its table, declared before the bytes, the same day, in the conversation that orchestrated [#404](https://github.com/pvliesdonk/whatshisname/pull/404) (Q30, "Yes to the questions"); recorded by the agent

## Context

The model page asks that data and pictures can be copied together, consistently, while the server runs ([model page](../superpowers/specs/2026-12-19-domain-model.md), section 7). Decision [0007](0007-sqlite.md) left open whether pictures sit in the database file or in a folder beside it, "open until Pictures", and noted that the answer decides whether one copy covers both. On 21 December 2026 the roadmap moved the question to research issue #390, since it decides what a backup copies.

The owner, 19 December 2026: "Volumes are likely small be enough that a picture inside a data blob *could* work. Not saying that I want that. Just that it is also on the table". On 22 December 2026 they asked not which is faster but when pictures in the database become slow, quoted above.

The evidence is in two references, read on 21 and 22 December 2026:

- [when pictures in an SQLite database become slow](../design/reference/sqlite-pictures-at-scale.md), measured with 10 to 5,000 phone pictures of 2 to 5 MB each, with smaller copies, on one machine's SATA SSDs;
- [copying, restoring and checking a database while the server runs](../design/reference/sqlite-backup-and-blobs.md).

The [storage design](../superpowers/specs/2026-12-22-storage-design.md), section 9, holds the details.

## Options considered

The summaries below are the record writer's, from the design page and the references.

- **In the database, in a table of their own.** One copy of the file holds rows and pictures in the same snapshot. Reading a picture by its id stayed flat from 0.39 GB to 18.7 GB, about 12 ms cold for an original, against about 8 ms for the same bytes as a file.
- **Columns after the bytes, or only before them.** A small column stored after a 3 MB value read in 10.4 ms cold, against 0.36 ms for one stored before it and 0.22 ms with the value in a table of its own.
- **Files in a folder beside the database.** Reads are a little faster. A backup must copy the folder and the database separately, which do not share a snapshot, and copying the folder grew with its size just as a backup of the database did.
- **An attached picture database.** In WAL mode a database transaction across attached files is atomic only per file: "some of those files might get the changes where others might not".

## Decision

A picture's bytes are stored in the notebook's database file, in a table of their own. Each row is written once and never changed or removed. No column comes after the bytes: the columns that describe the picture, its media type and, provisionally, its width and height, are declared before them, because a small column stored after a large value is slow to read. Versions of a picture point at these rows, which have no versions of their own.

## Consequences

The reasoning below is the record writer's.

- **One copy covers both.** A backup of the file holds every row and every picture as they stood at one moment, which decision 0007's open question asked for.
- **A backup grows with the pictures.** On the disk measured, at about 170 MB a second, a one-step backup passed 10 seconds at about 500 pictures (1.9 GB) and a minute at about 2,900 (11 GB). Those figures hold for that disk; another disk changes them.
- **`VACUUM` in place is the one operation that grows badly**: a minute at about 1,300 pictures, with free space of about twice the database's size. Nothing in the design needs it routinely.
- **A small write waits behind a picture's insert**, about 65 to 70 ms at every size measured.
- **Left to Pictures:** what phones send, the smaller sizes (provisional in the design page) and removing location data.
- **Revisit** if any of these turns out otherwise:
  - reading a picture by its id slows as the database grows, which it did not up to 5,000 pictures;
  - something the notebook does routinely needs `VACUUM` in place;
  - the pictures grow towards the terabyte range in which sqlite.org says a client/server database is worth considering.

  A backup that has grown too slow is not by itself a reason: the same pictures copied as a folder took as long.
