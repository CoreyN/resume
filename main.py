"""Generate a LaTeX resume from YAML data and a Jinja2 template."""

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

from latex_util import *

def get_data():
    with open('resume_data.yaml', 'r') as file:
        data = yaml.safe_load(file)
        return data

def load_template():
    template = env.get_template("resume_template.tex")
    return template

def render_resume(template, data):
    return template.render(data)

def write_output(text, file_path="./output/resume.tex"):
    with open(file_path, 'w') as file:
        file.write(text)

def main():
    data = get_data()
    template = load_template()
    rendered_template = render_resume(template, data)
    write_output(rendered_template)




env = Environment(
    loader=FileSystemLoader("templates"),
    autoescape=select_autoescape(),
    variable_start_string='<<',
    variable_end_string='>>',
    block_start_string='<%',
    block_end_string='%>'
)

# Register the filter
env.filters['latex_escape'] = latex_escape


if __name__ == "__main__":
    main()
