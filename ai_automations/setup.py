#!/usr/bin/env python3
"""
Setup script for Splunk Log Onboarding AI Agent
"""
from setuptools import setup, find_packages

setup(
    name="splunk-log-onboarding-agent",
    version="0.1.0",
    description="AI agent for automating Splunk log onboarding using Ollama Gemma 4",
    author="Your Name",
    author_email="your.email@example.com",
    packages=find_packages(),
    install_requires=[
        "openai>=1.0.0",
        "requests>=2.31.0",
        "python-dotenv>=1.0.0",
        "ollama>=0.1.0",
        "pydantic>=2.0.0",
        "pyyaml>=6.0",
    ],
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "splunk-onboard=agent.main:main",
        ],
    },
)
