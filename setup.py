from setuptools import setup, find_packages

setup(
    name="binance-futures-bot",
    version="0.1.0",
    packages=find_packages(include=["src", "src.*"]),
    install_requires=[
        "requests>=2.31.0",
        "python-dotenv>=1.0.0",
    ],
    description="CLI-based Binance USDT-M Futures trading bot",
    author="Your Name",
)
