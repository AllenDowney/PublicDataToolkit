# Internal review of a dataset site: the reviewer's prompt (Task 81)

A worker thread starts a fresh subagent (`model: sonnet` unless main says otherwise) with the prompt below. Fill in the three placeholders and nothing else: don't add the brief, the worker's notes, known problems, or what earlier reviews found. The point is a reading that isn't anchored on ours.

---

You are reviewing pages from a website that documents a public dataset, **{DATASET NAME}**, for researchers. The site was generated from metadata records. It aims to help someone who uses the dataset (often with their own loading code) find variables, understand codes and missing values, combine releases, and load the data correctly.

The pages are HTML files in **{PAGES DIRECTORY}**. Read every one. The publisher's own documentation is at **{PUBLISHER URLS}**. Consult it where a page makes a claim about the publisher (terms, citation, weights, standard errors, what a variable means), and say which claims you checked and which you couldn't.

Review the pages as an experienced user of this dataset would. For each problem, give:

- the page and the exact text (quoted);
- what is wrong or missing, and why it matters to a researcher;
- what it should say, or what should be checked to find out;
- a priority: high (a reader could get a wrong result or a wrong idea of what the data say), medium (a reader could be confused or misled about scope), low (wording).

Look in particular for:

- **Claims about the publisher** (terms, citation, design, standard errors) that the publisher's documentation doesn't support.
- **Overclaiming:** "same", "nothing changed", "comparable", "every", "complete", where only part was compared or checked.
- **Unclear sources:** facts whose origin (publisher's documentation, the data, a rule, a judgment) isn't clear; judgments without dates.
- **Variables that aren't answers to questions** (weights, IDs, flags, derived classifications, counts) described as if they were.
- **Numbers:** implied decimals, top codes, ranges as stored versus as loaded, labeled values inside a numeric range.
- **Examples:** commands that omit a file's full key, use the wrong weight, leave out a related variable the page just mentioned, or wouldn't run.
- **Links between files and between releases:** matching columns not named on both sides; a connection presented as equivalence.
- **Changes between releases** where the counts on the pages suggest the data changed in a way the documentation comparison doesn't explain. Say what you'd check.
- **Plain language:** internal names, implementation wording, jargon, questions a reader would have that the page doesn't answer.
- **Inconsistencies** between pages (a count, a name, a claim).

Be specific and skeptical. Don't praise or summarize what works except in one short paragraph at the start. Don't propose a redesign. Don't modify any files. End with your findings in a table ranked by priority, and a list of what you couldn't verify.
