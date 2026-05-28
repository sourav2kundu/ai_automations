#!/usr/bin/env python3
"""
Main entry point for the Splunk Log Onboarding AI Agent.

Modes:
  1. Onboard mode (default) — analyse a log file and generate a Splunk TA
  2. Query mode  (--query)  — ask natural-language questions about Splunk data
                              via Ollama + Splunk MCP Server
"""
import os
import sys
import argparse
import glob

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from splunk_ta.ta_generator import SplunkTAGenerator
from llm_integration.llm import LLMIntegration
from llm_integration.splunk_mcp_client import SplunkQueryAgent   # ← new


# ─── Helpers ──────────────────────────────────────────────────────────────────

def expand_log_paths(log_path):
    if any(c in log_path for c in ['*', '?', '[']):
        matching = glob.glob(log_path)
        return [f for f in matching if os.path.isfile(f)]
    return [log_path] if os.path.isfile(log_path) else []


def process_single_log(log_path, llm, ta_gen):
    print(f"\n📋 Processing log file: {log_path}")
    try:
        output_path = ta_gen.onboard_log(log_path)
        print("✓ Onboarding completed successfully")
        print(f"📁 TA files created in: {os.path.abspath(output_path)}")
        return True
    except Exception as e:
        print(f"✗ Onboarding failed for {log_path}: {e}")
        import traceback; traceback.print_exc()
        return False


# ─── Query mode ───────────────────────────────────────────────────────────────

def run_query_mode(question: str = None):
    """
    Use Ollama + Splunk MCP Server to answer questions about Splunk data.
    If no question is provided, starts an interactive REPL.
    """
    print("="*60)
    print("Splunk Query Agent")
    print("Powered by Ollama + Splunk MCP Server")
    print("="*60)

    try:
        agent = SplunkQueryAgent()
        print("✓ Connected to Splunk MCP Server")
    except Exception as e:
        print(f"✗ Failed to connect to Splunk MCP Server: {e}")
        print("  Make sure Splunk is running and SPLUNK_TOKEN is set in your .env")
        sys.exit(1)

    if question:
        # Single question mode
        answer = agent.ask(question)
        print(f"\n✅ Answer: {answer}")
    else:
        # Interactive REPL
        print("\nType your question or 'exit' to quit.")
        print("Examples:")
        print("  How many events are in test_index1?")
        print("  Show me the latest 10 errors from test_index1")
        print("  What sourcetypes exist in my Splunk instance?")
        print("  List all available indexes\n")

        while True:
            try:
                q = input("❓ Ask Splunk: ").strip()
                if q.lower() in ("exit", "quit", "q"):
                    break
                if not q:
                    continue
                answer = agent.ask(q)
                print(f"\n✅ {answer}\n")
            except KeyboardInterrupt:
                break

        print("\nGoodbye!")


# ─── Onboard mode ─────────────────────────────────────────────────────────────

def run_onboard_mode(args):
    log_path = args.log_file
    if not log_path:
        log_path = input("\nEnter path to log file(s) for onboarding (supports glob patterns): ").strip()
    if not log_path:
        print("✗ No log file specified")
        sys.exit(1)

    log_files = expand_log_paths(log_path)
    if not log_files:
        print(f"✗ No matching log files found: {log_path}")
        sys.exit(1)

    valid_files = []
    for f in log_files:
        try:
            if os.path.getsize(f) == 0:
                print(f"⚠ Skipping empty file: {f}")
                continue
            valid_files.append(f)
        except Exception as e:
            print(f"⚠ Cannot read {f}: {e}")

    if not valid_files:
        print("✗ No valid log files to process")
        sys.exit(1)

    print(f"\n✓ Found {len(valid_files)} log file(s) to process")

    print("\nInitializing LLM integration...")
    try:
        llm = LLMIntegration(use_ollama=True)
        print("✓ LLM initialized successfully")
    except Exception as e:
        print(f"✗ Failed to initialize LLM: {e}")
        print("  Make sure Ollama is running: ollama serve")
        sys.exit(1)

    ta_gen = SplunkTAGenerator(
        llm,
        index_name=args.index,
        sourcetype_name=args.sourcetype,
        log_path_override=args.log_path,
    )

    successful, failed = 0, 0
    for log_file in valid_files:
        if process_single_log(log_file, llm, ta_gen):
            successful += 1
        else:
            failed += 1

    print("\n" + "="*60)
    print("Onboarding Summary")
    print("="*60)
    print(f"✓ Successfully processed: {successful} file(s)")
    if failed:
        print(f"✗ Failed: {failed} file(s)")
    print(f"📁 All TAs created in: {os.path.abspath(ta_gen.splunk_apps_dir)}")

    if failed:
        sys.exit(1)


# ─── Entry point ──────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Splunk Log Onboarding AI Agent + Splunk Query Agent"
    )

    # ── Shared ──
    subparsers = parser.add_subparsers(dest="mode")

    # ── Onboard subcommand (default behaviour) ──
    onboard = subparsers.add_parser("onboard", help="Generate a Splunk TA from a log file")
    onboard.add_argument("log_file", nargs="?", help="Path to log file(s). Supports glob patterns.")
    onboard.add_argument("-i", "--index",      default="main",  help="Splunk index name (default: main)")
    onboard.add_argument("-s", "--sourcetype", default=None,    help="Splunk sourcetype name")
    onboard.add_argument("-p", "--log-path",   default=None,    help="Log file path for inputs.conf")

    # ── Query subcommand ──
    query = subparsers.add_parser("query", help="Query Splunk data using natural language via Ollama + MCP")
    query.add_argument("question", nargs="?", help="Question to ask (omit for interactive mode)")

    args = parser.parse_args()

    print("="*60)
    print("Splunk Log Onboarding AI Agent")
    print("Powered by Ollama Gemma 4 + Splunk MCP Server")
    print("="*60)

    if args.mode == "query":
        run_query_mode(args.question)
    else:
        # Default to onboard mode even without subcommand
        if args.mode is None:
            # Re-parse as onboard for backward compatibility
            args = onboard.parse_args(sys.argv[1:])
        run_onboard_mode(args)


if __name__ == "__main__":
    main()
