from setuptools import setup, Extension
import os
import glob
import sys

# Define source files directory
minimap2_dir = 'minimap2'

# Collect all .c files in minimap2/
sources = glob.glob(os.path.join(minimap2_dir, '*.c'))

# Filter sources:
# Exclude example.c as it contains its own main()
sources = [s for s in sources if 'example.c' not in s]

# Collect all .h headers in minimap2/. These are #included by the sources and
# must ship in the source distribution. Listing them in the Extension's
# "depends" makes setuptools include them in the sdist (and is also used for
# rebuild detection when a header changes).
headers = glob.glob(os.path.join(minimap2_dir, '*.h'))

# Add our custom wrapper
# The new wrapper is at src/pyminimap2/_pyminimap2.c
wrapper_source = os.path.join('src', 'pyminimap2', '_pyminimap2.c')
sources.append(wrapper_source)

# Define compiler flags and macros
# We remap main to mm2_main and exit to mm2_exit
define_macros = [
    ('main', 'mm2_main'),
    ('exit', 'mm2_exit'),
    ('HAVE_KALLOC', None),
    ('_FILE_OFFSET_BITS', '64'),
    ('_LARGEFILE64_SOURCE', None)
]

extra_compile_args = ['-g', '-Wall', '-O2']
libraries = ['m', 'z']

if sys.platform.startswith('linux'):
    extra_compile_args.extend(['-pthread', '-msse4.1'])
    libraries.append('pthread')

setup(
    # name / version / description / packages / package_dir are declared in
    # pyproject.toml ([project] and [tool.setuptools]) and are the single
    # source of truth. This file only handles building the C extension.
    ext_modules=[
        Extension(
            name='pyminimap2._core',
            sources=sources,
            include_dirs=[minimap2_dir],
            depends=headers,
            define_macros=define_macros,
            extra_compile_args=extra_compile_args,
            libraries=libraries
        )
    ]
)