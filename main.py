"""Generate a LaTeX resume from YAML data and a Jinja2 template."""

import argparse
import shutil
import subprocess
import sys

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

from filtering import resolve_profile, filter_data
from latex_util import latex_escape


def get_data():
    with open('resume_data.yaml', 'r') as file:
        data = yaml.safe_load(file)
        return data


def create_env():
    env = Environment(
        loader=FileSystemLoader("templates"),
        autoescape=select_autoescape(),
        variable_start_string='<<',
        variable_end_string='>>',
        block_start_string='<%',
        block_end_string='%>'
    )
    env.filters['latex_escape'] = latex_escape
    return env


def load_template(env):
    return env.get_template("resume_template.tex")


def render_resume(template, data):
    return template.render(data)


def write_output(text, file_path="./output/resume.tex"):
    with open(file_path, 'w') as file:
        file.write(text)


def compile_pdf():
    """Run pdflatex to compile the .tex output to PDF."""
    if not shutil.which("pdflatex"):
        print("Warning: pdflatex not found in PATH. Skipping PDF compilation.")
        return False

    result = subprocess.run(
        ["pdflatex", "-interaction=nonstopmode", "-output-directory=output", "output/resume.tex"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print("Warning: pdflatex exited with errors. Check output/resume.log for details.")
        return False

    print("Compiled output/resume.pdf")
    return True


def list_profiles(data):
    """Print available profiles and exit."""
    profiles = data.get("profiles", {})
    if not profiles:
        print("No profiles defined in resume_data.yaml.")
    else:
        print("Available profiles:")
        for name, config in profiles.items():
            tags = config.get("tags", [])
            variant = config.get("variant", "")
            parts = []
            if config.get("include_all"):
                parts.append("include all")
            if tags:
                parts.append(f"tags: {', '.join(tags)}")
            if variant:
                parts.append(f"variant: {variant}")
            detail = f" ({'; '.join(parts)})" if parts else ""
            print(f"  {name}{detail}")


def parse_args():
    parser = argparse.ArgumentParser(description="Generate a LaTeX resume from YAML data.")
    parser.add_argument("--profile", type=str, default=None,
                        help="Select a named profile for filtering")
    parser.add_argument("--no-compile", action="store_true",
                        help="Skip PDF compilation")
    parser.add_argument("--list-profiles", action="store_true",
                        help="Print available profiles and exit")
    return parser.parse_args()


def main():
    args = parse_args()
    data = get_data()

    if args.list_profiles:
        list_profiles(data)
        sys.exit(0)

    profile = resolve_profile(data, args.profile)
    filtered = filter_data(data, profile)

    env = create_env()
    template = load_template(env)
    rendered_template = render_resume(template, filtered)
    write_output(rendered_template)
    print("Generated output/resume.tex")

    if not args.no_compile:
        compile_pdf()


if __name__ == "__main__":
    main()
