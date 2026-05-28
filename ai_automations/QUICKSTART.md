# Quick Start Guide - Splunk Log Onboarding AI Agent

## Prerequisites
- Python 3.8+
- Ollama installed and running locally
- macOS (or Linux with similar setup)

## Step 1: Activate Virtual Environment
```bash
cd /Users/souravkundu/Git/ai_automations
source venv/bin/activate
```

## Step 2: Start Ollama (if not already running)
Open a new terminal and run:
```bash
ollama serve
```

## Step 3: Pull Gemma 4 Model
In another terminal:
```bash
ollama pull gemma4
```

## Step 4: Verify Ollama is accessible
```bash
curl http://localhost:11434/api/tags
```

You should see a JSON response with available models.

## Step 5: Run the Agent
```bash
# From the project directory with venv activated
python3 agent/main.py
```

## Step 6: Provide Log File Path
When prompted, enter the path to your log file:
```
Enter path to log file for onboarding: sample.log
```

Or use an absolute path:
```
Enter path to log file for onboarding: /Users/souravkundu/Git/ai_automations/sample.log
```

## Step 7: Review Generated Files
The agent will create:
- `splunk_ta/inputs.conf` - Data input configuration
- `splunk_ta/props.conf` - Event parsing configuration
- `splunk_ta/transforms.conf` - Advanced transformations
- `splunk_ta/app.conf` - Add-on metadata
- `splunk_ta/README_best_practices.txt` - Documentation

## Example: Using sample.log
```bash
(venv) $ python3 agent/main.py
============================================================
Splunk Log Onboarding AI Agent
Powered by Ollama Gemma 4
============================================================

Initializing LLM integration...
✓ LLM initialized successfully

Enter path to log file for onboarding: sample.log

📋 Analyzing log file: sample.log
🤖 Generating parsing rules with LLM...
✓ Parsing rules generated
📝 Creating Splunk TA files...
  ✓ inputs.conf created
  ✓ props.conf created
  ✓ transforms.conf created
  ✓ README_best_practices.txt created
  ✓ app.conf created

✅ Onboarding completed successfully!
📁 Generated files in: /Users/souravkundu/Git/ai_automations/splunk_ta
```

## Troubleshooting

### Ollama Connection Error
- Ensure Ollama is running: `ollama serve` in a separate terminal
- Check connectivity: `curl http://localhost:11434/api/tags`
- Verify model is downloaded: `ollama list`

### Permission Error with pip
- Use virtual environment: `source venv/bin/activate`
- Run: `pip install -r requirements.txt`

### Log File Not Found
- Use absolute path to log file
- Verify file exists: `ls -la /path/to/log`

## Integration with Splunk
Once you've generated the TA:
1. Copy the `splunk_ta` directory to: `$SPLUNK_HOME/etc/apps/splunk_onboarding_ta/`
2. Restart Splunk: `splunk restart`
3. Configure data input through Splunk UI
4. Verify logs are being indexed

## Next Steps
- Customize `inputs.conf` for your data sources
- Add field extractions in `transforms.conf`
- Test with sample data
- Deploy to Splunk environment
