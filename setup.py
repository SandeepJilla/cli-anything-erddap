"""Setup configuration for cli-anything-erddap."""
from setuptools import setup, find_namespace_packages

setup(
    name="cli-anything-erddap",
    version="0.1.0",
    description="CLI harness for ERDDAP scientific data server",
    author="ERDDAP CLI Team",
    author_email="support@erddap.github.io",
    url="https://github.com/erddap/cli-harness",
    license="Apache 2.0",
    packages=find_namespace_packages(include=["cli_anything.*"]),
    install_requires=[
        "click>=8.0",
        "requests>=2.28",
        "pyyaml>=6.0",
        "tabulate>=0.9",
        "colorama>=0.4.6",
    ],
    entry_points={
        "console_scripts": [
            "cli-anything-erddap=cli_anything.erddap.erddap_cli:cli",
        ],
    },
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: Apache Software License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering",
    ],
)
