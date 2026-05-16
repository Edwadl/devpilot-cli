"""
DevPilot CLI - AI 驱动的研发效能命令行工具
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

with open("requirements.txt", "r", encoding="utf-8") as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith("#")]

setup(
    name="devpilot-cli",
    version="0.1.0",
    author="Edward",
    author_email="edward@example.com",
    description="AI 驱动的研发效能命令行工具 - 面向开发团队的轻量级 CLI",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/edward/devpilot-cli",
    license="MIT",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "devpilot=devpilot.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Quality Assurance",
        "Topic :: Software Development :: DevOps",
        "Topic :: Utilities",
    ],
    keywords="ai,cli,code-review,devops,platform-engineering,developer-tools",
)
