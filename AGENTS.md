# Working on this book

Check the branch, working tree and recent diff. Read README.md, knowledge/README.md, the current volume outline and the relevant audit. Consult Deep-Learning-Project-Instructions.md and Deep-Learning-Project-Plan.md when available in the project workspace. On “continue”, compare the live manuscript and topic branches with the handoff before choosing the first open repair or lesson. A workflow change alone does not finish a lesson. Volume II opens with the four-part chapter From memory to attention. The second chapter develops tiled exact attention. Keep lesson tags and figure registrations in config/lessons.json. Develop one coherent lesson at a time. Keep the original four-volume goal and the two reading formats.

## Editorial method

- Start with a prediction. Trace the same numerical example through the tensors, geometry, mathematics and code. State assumptions before a proof. Include the key step and a case that tests its scope.
- Use concise prose and short recall prompts. Preserve distinct derivations, diagrams, boundary cases and exercises. Avoid forcing a perspective that adds no insight.
- Use config/notation.yaml and derive changes of convention explicitly. State the axis of normalization and whether a mask permits or excludes entries.
- Source each claim with edition, printed page, physical PDF page and locator in knowledge. Consult the printed rendering for ambiguous equations. Label official corrections and editorial conjectures separately. Do not silently rewrite a source.
- Place questions before worked solutions. Distinguish numerical experiments, proofs and unverified claims. A source identifier alone cannot demonstrate coverage.

Use short, substantive bullets in main lessons and shared recall. Keep proofs connected. Carry a numerical example through shapes, an original labeled diagram, arithmetic, code and one changed assumption. Give conceptual questions before calculations, separate solutions and a transfer problem. Keep the compact serif layout legible in print and on narrow screens.

Update affected practice, shared recall, CPU labs, tests, passage rows, coverage and page references together. Check each source objective against its original edition before promoting a partial decision. Distinguish proof, numerical checks, reader evidence and hardware measurements.

Keep the approved introduction intact unless the user requests an edit to it. Compact the full teaching text by trimming repeated setup and letting related sections share a page. Preserve complete arguments, examples, figures and practice. Keep the short recall edition separate. In the annotated edition give the reader a prediction, a check and room to write in a coverable margin. Match each lesson tag to an original prompt in knowledge/compact-notes.txt. Keep the interactive checks and lesson links usable on narrow screens.

## Build and review

Use blank lines between LaTeX blocks. The portable route supports lesson, continued, topic, focus, chart, credit, plain paragraphs and display equations. Add each lesson to book.tex and include the shared recall text in review.tex. Check equations, axes, figures and pagination visually after edits.

Run the source verifier when private books are present. Run the pytest suite, notebook runner and build commands documented in README.md. Record remaining gaps in audits. Keep source PDFs and extracted material out of commits. Inspect the staged diff. Only the reviewed chapter and recall PDFs in docs/ belong in the public tree. Keep local history containing private file pins off public branches.

Run the coverage audit, both public builds and `python scripts/check_navigation.py`. After both builds, run `python -m scripts.compact` when a Chromium browser is available. Inspect changed pages in grayscale and narrow HTML, follow the links and record evidence, limitations and the next task in the audit. After each completed project change, commit the verified project files and push to main unless the user asks otherwise. Check the remote tip first, preserve newer work and verify the resulting commit on GitHub. Keep private files and unrelated changes out of the commit.

## Required milestone review

Before publishing any milestone, follow the rendered-source and errata procedure in knowledge/README.md. Record a dated audit for every affected part. Run python -m scripts.source_review. If originals or corrections are unavailable, keep the review pending and report the missing evidence. Never refresh the input digest merely to pass a check.
