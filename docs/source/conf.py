import os
import sys
from pathlib import Path
import re
import io
import pathlib
import contextlib
import textwrap

# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information
project = 'dcmri'
copyright = '2024-2026, dcmri contributors'
author = 'dcmri contributors'
release = '0.7.0'

#import dcmri

# -- Path setup --------------------------------------------------------------
# If extensions (or modules to document with autodoc) are in another directory,
# add these directories to sys.path here. If the directory is relative to the
# documentation root, use os.path.abspath to make it absolute, like shown here
# sys.path.insert(0, os.path.abspath('../../src'))
#sys.path.insert(0, Path(dcmri.__file__).parent.parent)

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

# Add any Sphinx extension module names here, as strings. They can be
# extensions coming with Sphinx (named 'sphinx.ext.*') or your custom ones
extensions = [
    'sphinx.ext.napoleon', # parsing of NumPy and Google style docstrings
    'sphinx.ext.autodoc', # sphinx autodocumentation generation
    'sphinx.ext.autosummary', # generates function/method/attribute summary lists
    'sphinx.ext.viewcode', # viewing source code
    'sphinx.ext.intersphinx', # generate links to the documentation of objects in external projects
    'autodocsumm',
    'myst_parser', # parser for markdown language
    'sphinx_copybutton', # copy button for code blocks
    'sphinx_design', # sphinx web design components
    #'sphinx_remove_toctrees', # selectively remove toctree objects from pages
    'sphinx_gallery.gen_gallery', # thumbnail galleries
    'matplotlib.sphinxext.plot_directive', # to show plots in docstrings
    'sphinx_exec_code', # To execute code in rst files.
    "jupyter_sphinx", # Jupyter notebook style rst files executed at every build
]

# Due to the case insensitivity of the file system, functions 
# that differ only in case are not natively distinguished. This 
# mapping ensures that they are represented by unique file strings:
autosummary_filename_map = {
    'dcmri.R1': 'dcmri.r1_upper',
    'dcmri.r1': 'dcmri.r1_lower',
    'dcmri.R1s': 'dcmri.r2s_upper',
    'dcmri.r2s': 'dcmri.r2s_lower',
    'dcmri.Kidney': 'dcmri.kidney_upper',
    'dcmri.kidney': 'dcmri.kidney_lower',
    'dcmri.Liver': 'dcmri.liver_upper',
    'dcmri.liver': 'dcmri.liver_lower',
    'dcmri.aif_parker': 'dcmri.aif_parker_lower',
    'dcmri.Parker': 'dcmri.aif_parker_upper',
}

# Settings for plotting in doc strings
plot_include_source = True
plot_html_show_source_link = False
plot_formats = ["png"]

# Settings for sphinx-gallery, see
# https://sphinx-gallery.github.io/stable/getting_started.html#create-simple-gallery
sphinx_gallery_conf = {
    # path to the example scripts relative to conf.py
    'examples_dirs': '../examples',   

    # path to where to save gallery generated output
    'gallery_dirs': 'examples',  
    
    # directory where function/class granular galleries are stored
    'backreferences_dir': 'backreferences',

    # Modules for which function/class level galleries are created. 
    'doc_module': ('dcmri', ),

    # objects to exclude from implicit backreferences. The default option
    # is an empty set, i.e. exclude nothing.
    'exclude_implicit_doc': {},

    # thumbnail for examples that do not generate any plot
    #'default_thumb_file': '_static/tristan-logo.jpg',

    # Disabling download button of all scripts
    'download_all_examples': False,

    # Default setting disables animations. Set to True to enable
    'matplotlib_animations': (True, 'jshtml'),
}

# This way a link to other methods, classes, or modules can be made with back ticks so that you don't have to use qualifiers like :class:, :func:, :meth: and the likes
default_role = 'obj'

# Add any paths that contain templates here, relative to this directory
templates_path = ['_templates']

# List of patterns, relative to source directory, that match files and
# directories to ignore when looking for source files.
# This pattern also affects html_static_path and html_extra_path
exclude_patterns = []

# show syntax color coding for code samples
#pygments_style = 'sphinx'

# -- Extension configuration -------------------------------------------------
# Map intersphinx to pre-existing documentation from other projects used in this project
intersphinx_mapping = {
    'python': ('https://docs.python.org/3/', None),
    'numpy': ('https://numpy.org/doc/stable/', None),
    #'matplotlib': ('https://matplotlib.org/stable/', None),
    #'pydicom': ('https://pydicom.github.io/pydicom/stable/', None),
    #'nibabel': ('https://nipy.org/nibabel/', None),
    #'pandas': ('https://pandas.pydata.org/docs/', None),
    #'skimage': ('https://scikit-image.org/docs/stable/', None),
    "scipy": ('https://docs.scipy.org/doc/scipy/', None),
}

# enable autosummary extension
autosummary_generate = True 

# Do not prepend the class or module name to function/method signatures
add_module_names = False

# Tell sphinx-autodoc-typehints to generate stub parameter annotations 
# including types, even if the parameters aren't explicitly documented.
always_document_param_types = True

# Include type hints in the parameter/return descriptions but not in the 
# signature of the function.
autodoc_typehints = 'description'

# Remove auto-generated API docs from sidebars.
#remove_from_toctrees = ["_autosummary/*"]

# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

# The theme to use for HTML and HTML Help pages. See the documentation for a 
# list of builtin themes
html_theme = 'pydata_sphinx_theme'
html_theme_options = {
    "github_url": "https://github.com/dcmri/dcmri",
    "collapse_navigation": True,
    "analytics": {
        "google_analytics_id": "G-64ZSJ8Z1MX",
    },
    "switcher": {
        "json_url": "https://dcmri.org/switcher.json",
        "version_match": "0.7",
    },
    "navbar_end": ["version-switcher", "theme-switcher", "navbar-icon-links"],
}

# Add any paths that contain custom static files (such as style sheets) here, 
# relative to this directory. They are copied after the builtin static files, 
# so a file named "default.css" will overwrite the builtin "default.css"
html_static_path = ['_static']

# The suffix(es) of source filenames.
source_suffix = ['.rst', '.md']

# The name of an image file (relative to this directory) to place at the top
# of the sidebar.
html_logo = '_static/dcmri-logo.png'

# Title in the browser tab
html_title = 'dcmri documentation'

# The base URL which points to the root of the HTML documentation. 
# It is used to indicate the location of document
# html_baseurl = "https://qib-sheffield.github.io/dcmri/"

# Autodoc configuration
# autoclass_content = 'both'  # Direct autoclass to include both Class and __init__ doc strings 

# Instruction to autoclass: do NOT document __init__
autodoc_default_flags = ['members', 'private-members', 'special-members','show-inheritance']

# Turn on figure numbering
numfig = True
numfig_format = {'figure': 'Figure %s'}   # the default is "Fig. %s"

# Latex engine - this works better with unicode symbols than pdflatex
latex_engine = "xelatex"

latex_table_style = ['booktabs', 'grid']


# Creat sphinx STOP directive for convenience during development
def stop_marker(app, docname, source):
    # Drop everything from a line containing only ".. STOP" to the end of the file
    m = re.search(r'^\.\. STOP[ \t]*$', source[0], flags=re.M)
    if m:
        source[0] = source[0][:m.start()]


def autodoc_skip_member(app, what, name, obj, skip, options):
    # Ref: https://stackoverflow.com/a/21449475/
    # return True if (skip or exclude) else None  # Can interfere with subsequent skip functions.
    exclude = ['__init__']
    return True if name in exclude else None

# Remove emoji's for the pdf build
_emoji = re.compile(
    "["
    "\U0001F000-\U0001FAFF"   # emoji, symbols, pictographs, flags
    "\u2190-\u21FF"           # arrows (↔, ↩, ...)
    "\u2300-\u23FF"           # misc technical (⏳, ⌚, ⏰, ...)
    "\u25A0-\u25FF"           # geometric shapes (▶, ◀, ...)
    "\u2600-\u27BF"           # misc symbols and dingbats (✅, ⚠, ✔, ...)
    "\u2900-\u297F"           # supplemental arrows
    "\u2B00-\u2BFF"           # misc symbols and arrows (⭐, ⬆, ...)
    "\u200D\u20E3\uFE0E\uFE0F"  # joiner, keycap, variation selectors
    "]"
)

def strip_emoji(app, docname, source):
    if app.builder.name == "latex":
        source[0] = _emoji.sub("", source[0])

from docutils import nodes

def strip_emoji_doctree(app, doctree, docname):
    if app.builder.name != "latex":
        return
    for node in list(doctree.findall(nodes.Text)):
        text = node.astext()
        cleaned = _emoji.sub("", text)
        if cleaned != text:
            node.parent.replace(node, nodes.Text(cleaned))



 
def setup(app):
    app.connect('autodoc-skip-member', autodoc_skip_member)
    app.add_css_file("custom.css")
    app.connect("source-read", strip_emoji)
    app.connect("doctree-resolved", strip_emoji_doctree)
    app.connect('source-read', stop_marker)
    return {'parallel_read_safe': True}
