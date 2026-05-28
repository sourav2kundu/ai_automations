"""
Splunk Technology Add-on (TA) generator module.
"""
import os
from pathlib import Path
from llm_integration.config import SPLUNK_APPS_DIR


class SplunkTAGenerator:
    def __init__(self, llm, index_name="main", sourcetype_name=None, log_path_override=None):
        self.llm = llm
        self.splunk_apps_dir = SPLUNK_APPS_DIR
        self.index_name = index_name
        self.sourcetype_name = sourcetype_name
        self.log_path_override = log_path_override
        
        if not os.path.exists(self.splunk_apps_dir):
            print(f"⚠ Splunk apps directory not found at {self.splunk_apps_dir}")
            print(f"  Creating local ta_output directory instead")
            self.splunk_apps_dir = "ta_output"
        os.makedirs(self.splunk_apps_dir, exist_ok=True)

    def _create_ta_folder_name(self, log_path):
        """Generate folder name for this TA: TA_<logfilename_without_extension>"""
        log_filename = Path(log_path).stem
        sanitized_name = "".join(c if c.isalnum() or c in "_" else "_" for c in log_filename)
        folder_name = f"TA_{sanitized_name}"
        full_path = os.path.join(self.splunk_apps_dir, folder_name)
        
        if os.path.exists(full_path):
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            folder_name = f"TA_{sanitized_name}_{timestamp}"
            full_path = os.path.join(self.splunk_apps_dir, folder_name)
        
        return full_path

    def onboard_log(self, log_path):
        """Orchestrate the onboarding process and return the TA folder path."""
        self.output_dir = self._create_ta_folder_name(log_path)
        os.makedirs(self.output_dir, exist_ok=True)
        
        print(f"\n📋 Analyzing log file: {log_path}")
        
        try:
            with open(log_path, 'r', encoding='utf-8', errors='ignore') as f:
                log_sample = f.read(10000)
        except Exception as e:
            print(f"✗ Error reading log file: {e}")
            raise
        
        if not log_sample.strip():
            print("✗ Log file appears to be empty or unreadable")
            raise ValueError("Cannot read log file content")
        
        print("🤖 Generating parsing rules with LLM...")
        # Pass custom parameters to LLM
        parsing_rules = self.llm.generate_parsing_rules(
            log_sample,
            index_name=self.index_name,
            sourcetype_name=self.sourcetype_name,
            log_file_path=self.log_path_override or log_path
        )
        
        print("✓ Parsing rules generated")
        print("📝 Creating Splunk TA files...")
        
        self.create_ta_files(parsing_rules)
        
        print(f"\n✅ Onboarding completed successfully!")
        print(f"📁 Generated TA in: {os.path.abspath(self.output_dir)}")
        print(f"✓ Restart Splunk to activate: splunk restart")
        
        return self.output_dir

    def create_ta_files(self, parsing_rules):
        """Create Splunk TA configuration files without comments."""
        inputs_content = self._clean_config(parsing_rules['inputs.conf'])
        with open(os.path.join(self.output_dir, 'inputs.conf'), 'w') as f:
            f.write(inputs_content)
        print("  ✓ inputs.conf created")
        
        props_content = self._clean_config(parsing_rules['props.conf'])
        with open(os.path.join(self.output_dir, 'props.conf'), 'w') as f:
            f.write(props_content)
        print("  ✓ props.conf created")
        
        app_conf = self._create_app_conf()
        with open(os.path.join(self.output_dir, 'app.conf'), 'w') as f:
            f.write(app_conf)
        print("  ✓ app.conf created")

    def _clean_config(self, config_text):
        """Remove comments and clean up configuration."""
        lines = []
        for line in config_text.split('\n'):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            lines.append(line)
        
        cleaned = '\n'.join([line for line in lines if line.strip()])
        return cleaned + '\n'

    def _create_app_conf(self):
        """Create minimal app.conf for TA metadata."""
        return """[install]
is_configured = 1
state = enabled
build = 1

[launcher]
author = AI Log Onboarding Agent
version = 0.1.0
"""
