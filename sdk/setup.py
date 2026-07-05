from setuptools import setup, find_packages

setup(
    name="cognitionos",
    version="0.1.0",
    description="CognitionOS SDK - Observability and Intelligence for AI Agents",
    packages=find_packages(),
    install_requires=[
        "httpx>=0.27.0",
        "pydantic>=2.0.0",
        "uuid7>=0.1.0",
    ],
    python_requires=">=3.11",
)
