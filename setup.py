from setuptools import setup

setup(
    name="LinkedInBot",
    version="1.0",
    description="LinkedIn Job Application Bot",
    options={
        'build_exe': {
            'packages': ['tkinter'],
        },
    },
)