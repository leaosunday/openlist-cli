"""Setup script for cli-anything-openlist.

Install with: pip install -e .
"""

from setuptools import setup, find_namespace_packages

setup(
    name="cli-anything-openlist",
    version="1.0.0",
    description="CLI for managing OpenList file management platform via REST API",
    long_description=open("cli_anything/openlist/README.md").read(),
    long_description_content_type="text/markdown",
    author="CLI-Anything",
    author_email="",
    url="https://github.com/OpenListTeam/OpenList",
    packages=find_namespace_packages(include=["cli_anything.*"]),
    package_data={
        "cli_anything.openlist": ["skills/*.md", "README.md"],
    },
    install_requires=[
        "click>=8.0.0",
        "prompt-toolkit>=3.0.0",
    ],
    entry_points={
        "console_scripts": [
            "cli-anything-openlist=cli_anything.openlist.openlist_cli:main",
        ],
    },
    python_requires=">=3.10",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: System Administrators",
        "License :: OSI Approved :: GNU Affero General Public License v3",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: System :: Systems Administration",
        "Topic :: Utilities",
    ],
    keywords="openlist file-management cli api rest",
)
