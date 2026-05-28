"""
LLM integration module for Ollama.
"""
import requests
import json
import re
from .config import OLLAMA_HOST, OLLAMA_MODEL, LOG_ANALYSIS_PROMPT

class LLMIntegration:
    def __init__(self, use_ollama=True):
        self.use_ollama = use_ollama
        self.ollama_host = OLLAMA_HOST
        self.ollama_model = OLLAMA_MODEL
        self.session = requests.Session()

    def generate_parsing_rules(self, log_sample, index_name="main", sourcetype_name=None, log_file_path=None):
        """
        Generate Splunk parsing rules using Ollama.
        """
        try:
            prompt = LOG_ANALYSIS_PROMPT.format(log_sample=log_sample)
            response = self._call_ollama(prompt)
            rules = self._parse_ollama_response(response, log_sample, index_name, sourcetype_name, log_file_path)
            return rules
        except Exception as e:
            print(f"Error generating parsing rules: {e}")
            return self._get_default_rules(log_sample, index_name, sourcetype_name, log_file_path)

    def _call_ollama(self, prompt):
        """Make HTTP request to Ollama API."""
        url = f"{self.ollama_host}/api/generate"
        payload = {
            "model": self.ollama_model,
            "prompt": prompt,
            "stream": False,
        }
        response = self.session.post(url, json=payload, timeout=60)
        response.raise_for_status()
        return response.json()["response"]

    def _parse_ollama_response(self, response, log_sample, index_name="main", sourcetype_name=None, log_file_path=None):
        """
        Parse Ollama response and extract configurations. Always enforce custom index, sourcetype, and monitor path.
        """
        inputs_match = re.search(r'INPUTS_CONF:\s*(.*?)(?=PROPS_CONF:|$)', response, re.DOTALL)
        props_match = re.search(r'PROPS_CONF:\s*(.*?)$', response, re.DOTALL)

        inputs_part = inputs_match.group(1).strip() if inputs_match else ""
        props_part = props_match.group(1).strip() if props_match else ""

        if not inputs_part or not props_part:
            return self._get_default_rules(log_sample, index_name, sourcetype_name, log_file_path)

        # Clean up the configs
        inputs_lines = [l for l in self._clean_config_section(inputs_part).split('\n') if l]
        props_lines = [l for l in self._clean_config_section(props_part).split('\n') if l]

        # Enforce monitor path
        if log_file_path:
            log_path_clean = log_file_path.lstrip('/')
            monitor_line = f'[monitor:///{log_path_clean}]'
        else:
            # Try to find the monitor line from LLM output
            monitor_line = next((l for l in inputs_lines if l.startswith('[monitor:///')), '[monitor:///var/log/syslog]')
        # Remove any existing monitor line
        inputs_lines = [l for l in inputs_lines if not l.startswith('[monitor:///')]
        inputs_lines.insert(0, monitor_line)

        # Enforce index
        index_line = f'index = {index_name}'
        inputs_lines = [l for l in inputs_lines if not l.startswith('index =')]
        inputs_lines.insert(1, index_line)

        # Enforce sourcetype
        st_name = sourcetype_name or None
        if st_name:
            # Remove any existing sourcetype line
            inputs_lines = [l for l in inputs_lines if not l.startswith('sourcetype =')]
            # Insert after index
            inputs_lines.insert(2, f'sourcetype = {st_name}')
            # Remove any existing stanza header in props.conf and enforce
            if props_lines and props_lines[0].startswith('['):
                props_lines[0] = f'[{st_name}]'
            else:
                props_lines.insert(0, f'[{st_name}]')
        # else: keep LLM's detected sourcetype

        # Always enforce disabled = 0 (if not present)
        if not any(l.startswith('disabled =') for l in inputs_lines):
            inputs_lines.append('disabled = 0')

        return {
            'inputs.conf': '\n'.join(inputs_lines) + '\n',
            'props.conf': '\n'.join(props_lines) + '\n',
        }

    def _clean_config_section(self, section):
        """Clean configuration section by removing comments."""
        lines = []
        for line in section.split('\n'):
            line = line.strip()
            if line and not line.startswith('#'):
                lines.append(line)
        return '\n'.join(lines)

    def _detect_timestamp_format(self, log_sample):
        """Try to detect timestamp format from log sample."""
        # Common timestamp patterns
        patterns = {
            '%Y-%m-%d %H:%M:%S': r'\d{4}-\d{2}-\d{2}\s\d{2}:\d{2}:\d{2}',
            '%b %d %H:%M:%S': r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{1,2}\s+\d{2}:\d{2}:\d{2}',
            '%Y-%m-%dT%H:%M:%S': r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}',
        }
        
        for fmt, pattern in patterns.items():
            if re.search(pattern, log_sample):
                return fmt
        
        return '%Y-%m-%d %H:%M:%S'  # Default

    def _get_default_rules(self, log_sample="", index_name="main", sourcetype_name=None, log_file_path=None):
        """Generate intelligent default Splunk parsing rules."""
        timestamp_format = self._detect_timestamp_format(log_sample)
        
        # Use provided sourcetype or generate from log file path
        st_name = sourcetype_name or "syslog_default"
        
        # Use provided log path or generic path (clean up leading slashes)
        monitor_path = log_file_path or "/var/log/syslog"
        monitor_path = monitor_path.lstrip('/')
        
        inputs_conf = f"""[monitor:///{monitor_path}]
index = {index_name}
sourcetype = {st_name}
disabled = 0
"""
        
        props_conf = f"""[{st_name}]
SHOULD_LINEMERGE = false
LINE_BREAKER = ([\\r\\n]+)
TIME_FORMAT = {timestamp_format}
MAX_TIMESTAMP_LOOKAHEAD = 30
"""
        
        return {
            'inputs.conf': inputs_conf,
            'props.conf': props_conf,
        }
