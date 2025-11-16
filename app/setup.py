from setuptools import find_packages, setup

setup(
    name="app",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "fastapi[standard]==0.121.2",
        "alembic==1.17.2",
        "sqlmodel==0.0.27",
        "psycopg2-binary==2.9.11",
    ],
    extras_require={
        "test": [
            "pytest==8.3.3",
            "pytest-asyncio==0.24.0",
            "httpx==0.28.1",
        ],
    },
)
