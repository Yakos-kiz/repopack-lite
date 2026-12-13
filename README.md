# repopack-lite
[![DOI](https://zenodo.org/badge/github/1492491176.svg)](https://doi.org/10.5281/zenodo.25087096)

A zero-dependency Python CLI that packs any local repository into a single, structured Markdown file ready for LLM prompts—complete with directory tree, `.gitignore` filtering, binary skipping, and token estimation.

## Installation

Install directly from GitHub using `pipx` or `pip`:

```bash
pipx install git+https://github.com/Yakos-kiz/repopack-lite.git
```

Or clone and install locally:

```bash
git clone https://github.com/Yakos-kiz/repopack-lite.git
cd repopack-lite
pip install .
```

## Usage

Pack the current directory into `repo-context.md`:

```bash
repopack
```

Pack a specific project with a custom output file and size cap:

```bash
repopack ./my-project -o prompt.md --max-kb 250
```
---
*Developed by [Yakos-kiz](https://github.com/Yakos-kiz).*
