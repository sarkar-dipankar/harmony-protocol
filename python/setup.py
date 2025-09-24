from setuptools import setup, find_packages
from pyo3_setuptools_rust import Binding, RustExtension

setup(
    name="harmony-protocol",
    version="0.1.0",
    description="Python bindings for the Harmony Protocol library",
    long_description=open("../README.md").read(),
    long_description_content_type="text/markdown",
    author="Reverse Engineer",
    author_email="reverse@engineer.dev",
    url="https://github.com/yourusername/harmony-protocol",
    packages=find_packages(),
    rust_extensions=[
        RustExtension(
            "harmony_protocol._harmony_protocol",
            path="../Cargo.toml",
            binding=Binding.PyO3,
            features=["python-binding"],
            debug=False,
        )
    ],
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: Apache Software License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Rust",
    ],
    python_requires=">=3.8",
    install_requires=[
        "pyo3-setuptools-rust",
    ],
    zip_safe=False,
)