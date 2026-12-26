# The paper

[`main.pdf`](main.pdf) is the condensed paper with the results: ten pages of text and three of references, in the form of a journal article. **It is a draft for review by a supervisor, and has not been submitted anywhere.** The [thesis](../thesis/00-front-matter.md) holds everything that it leaves out.

- `main.tex`, `references.bib`: the source. Build with `latexmk -pdf main.tex`.
- `make_tables_and_figures.py`: writes the four tables of results and the two charts from [`results/`](../results/README.md), so that no number in them is typed by hand. It needs numpy and matplotlib. Numbers in the sentences are typed.
