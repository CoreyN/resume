# Resume

Generates a LaTeX resume from YAML data and a Jinja2 template.

## Prerequisites

- [uv](https://docs.astral.sh/uv/)
- A LaTeX distribution (e.g. [TeX Live](https://tug.org/texlive/), [MacTeX](https://tug.org/mactex/))

## Usage

1. Edit `resume_data.yaml` with your info
2. Generate the `.tex` file:
   ```sh
   uv run main.py
   ```
3. Compile to PDF:
   ```sh
   pdflatex -output-directory=output output/resume.tex
   ```
