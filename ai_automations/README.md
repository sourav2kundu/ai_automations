# Splunk Log Onboarding AI Agent

This project is a tool-based AI agent leveraging Gemini Pro 2.5 and Ollama Gemma 4 to automate Splunk log onboarding, parsing rule generation, and Splunk TA creation, following Splunk best practices.

## Features
- Analyze ingested logs
- Generate Splunk parsing rules
- Create Splunk TA with best-practice inputs.conf and configs
- Integrate with Ollama Gemma 4 for LLM capabilities
- Modular, extensible architecture

## Structure
- `agent/` — Agent logic and orchestration
- `splunk_ta/` — Splunk TA and config generation
- `llm_integration/` — LLM (Gemini Pro 2.5, Ollama Gemma 4) integration

## References
- [Splunk Data Onboarding Best Practices](https://lantern.splunk.com/Splunk_Success_Framework/Increase_Efficiencies/Enhancing_data_management_and_governance/Following_data_onboarding_best_practices)
