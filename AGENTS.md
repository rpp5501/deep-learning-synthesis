# Working on this book

Read README.md, knowledge/README.md and the current volume's outline first. Volume II opens with the four-part chapter From memory to attention. The second chapter develops tiled exact attention. Keep lesson tags and figure registrations in config/lessons.json. Develop one coherent lesson at a time. Keep the original four-volume goal and the two reading formats.

## Editorial method

- Start with a prediction. Trace the same numerical example through the tensors, geometry, mathematics and code. State assumptions before a proof. Include the key step and a case that tests its scope.
- Use concise prose and short recall prompts. Preserve distinct derivations, diagrams, boundary cases and exercises. Avoid forcing a perspective that adds no insight.
- Use config/notation.yaml and derive changes of convention explicitly. State the axis of normalization and whether a mask permits or excludes entries.
- Source each claim with edition, printed page, physical PDF page and locator in knowledge. Consult the printed rendering for ambiguous equations. Label official corrections and editorial conjectures separately. Do not silently rewrite a source.
- Place questions before worked solutions. Distinguish numerical experiments, proofs and unverified claims. A source identifier alone cannot demonstrate coverage.

## Build and review

Use blank lines between LaTeX blocks. The portable route supports lesson, continued, topic, focus, chart, credit, plain paragraphs and display equations. Add each lesson to book.tex and include the shared recall text in review.tex. Check equations, axes, figures and pagination visually after edits.

Run the source verifier when private books are present. Run the pytest suite, notebook runner and build commands documented in README.md. Record remaining gaps in audits. Keep source PDFs and extracted material out of commits. Inspect the staged diff. Only the reviewed chapter and recall PDFs in docs/ belong in the public tree. Keep local history containing private file pins off public branches.
