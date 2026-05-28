"""
Configuration module for Ollama, LLM settings, and Splunk MCP.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ─── Ollama configuration ──────────────────────────────────────────────────────
OLLAMA_HOST  = os.getenv("OLLAMA_HOST",  "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gemma4")          # used by TA generator
QUERY_MODEL  = os.getenv("QUERY_MODEL",  "llama3.2")        # used by SplunkQueryAgent (needs tool-calling support)

# ─── Splunk MCP Server configuration ──────────────────────────────────────────
SPLUNK_MCP_URL = os.getenv("SPLUNK_MCP_URL", "https://127.0.0.1:8089/services/mcp/v1")
SPLUNK_TOKEN   = os.getenv("SPLUNK_TOKEN",   "YOUR_SPLUNK_TOKEN_HERE")

# ─── Gemini configuration (optional) ──────────────────────────────────────────
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL   = "gemini-pro"

# ─── Splunk paths ──────────────────────────────────────────────────────────────
SPLUNK_HOME     = os.getenv("SPLUNK_HOME", "/Applications/splunk")
SPLUNK_APPS_DIR = os.path.join(SPLUNK_HOME, "etc", "apps")

# ─── TA Generator prompt ───────────────────────────────────────────────────────
LOG_ANALYSIS_PROMPT = """You are a Splunk configuration expert. Analyze this log and return ONLY valid Splunk configuration.

INSTRUCTIONS:
- Return ONLY two sections: INPUTS_CONF and PROPS_CONF
- Do NOT add explanations, descriptions, or comments
- Do NOT add # comments in the output
- Use valid Splunk sourcetype names (alphanumeric + underscore only)
- Return valid KEY = VALUE pairs only

Log sample:
{log_sample}

Return exactly this format:

INPUTS_CONF:
[monitor:///var/log/YOUR_LOGFILE]
index = main
sourcetype = your_sourcetype_name
disabled = 0

PROPS_CONF:
[your_sourcetype_name]
SHOULD_LINEMERGE = false
LINE_BREAKER = ([\\r\\n]+)
TIME_FORMAT = %Y-%m-%d %H:%M:%S
MAX_TIMESTAMP_LOOKAHEAD = 30"""
