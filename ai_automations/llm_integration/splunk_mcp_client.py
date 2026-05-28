"""
Splunk MCP Client - Connects your Ollama agent to Splunk MCP Server
to fetch data, run SPL queries, and get search results.
"""
import asyncio
import json
import ssl
import os
import requests
from typing import Any

# ─── Configuration ────────────────────────────────────────────────────────────

SPLUNK_MCP_URL  = os.getenv("SPLUNK_MCP_URL",   "https://127.0.0.1:8089/services/mcp/v1")
SPLUNK_TOKEN    = os.getenv("SPLUNK_TOKEN",      "IT/Gy62PVjSCPPFYvdae0qgdeV9xKDA7QBw/5ozFwbID5mf3LCkyDRATXdXEozsmCobU3cbSBmLv0kZ3EQaP7H34GKCn+xkooF94rC8it5TpsqsvoGLS+9BYDR2Vi9GnmQtr5thWUM7OV8fFkpNFA44HH0pAtCW44t6t1TPhXDtL5M/pHy3Dt5OSf44dXtAD1Y/vO6jez9C+1LZZOyOOfg+HoLbpykQ9rsng/lauS4ulapqpk7LYQ39EuOHzF+kV8ityZhJTU4LIza+itRbT9Kl/J4vqiGDNkgFhIbJNNpVojuUPgTmOtzowonp/Q6i2ydvXVNk54SpsTOqFNQ6ZMw==.6+e7qRrSgWoUwaaH3kCXUhP4CSCQ87RxlI+UZwpvlhq7troaI4I5QU1lcyqzEsGEjb5QJyLigjr8qOaarwcFs1w8VtlWW7A6e+xNIrpnh9nGrp+V9n+dalXU1eQONVj9qrlSzXEZ8yLzstd+FH+3I3NGHH3tYgtZtis21vGgDI4UMgzuNPW/tQcCB25bwKW9D6j8wX9RNAepGxs92rOuMcv+2s+u+i2O178aMercO6b1xfybafXQrlrbVtQ1QAF3R7ge9ie5Kn5jyRKHyH4BnOVyDoisTpJP8/YjgQBo1HnuE/wG/aTghbncmBgWz9asirlQgJX1OgXfzNRwdz+JRQ==")
OLLAMA_HOST     = os.getenv("OLLAMA_HOST",       "http://localhost:11434")
OLLAMA_MODEL    = os.getenv("OLLAMA_MODEL",      "llama3.2")

# ─── Splunk MCP Client ────────────────────────────────────────────────────────

class SplunkMCPClient:
    """
    Talks directly to the Splunk MCP Server REST API.
    No external MCP library needed — uses plain HTTP/SSE calls.
    """

    def __init__(self):
        self.base_url = SPLUNK_MCP_URL.rstrip("/")
        self.headers  = {
            "Authorization": f"Bearer {SPLUNK_TOKEN}",
            "Content-Type":  "application/json",
            "Accept":        "application/json",
        }
        # Allow self-signed Splunk certificates
        self.verify_ssl = False
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

    # ── Low-level MCP JSON-RPC helpers ────────────────────────────────────────

    def _rpc(self, method: str, params: dict = None) -> Any:
        """Send a JSON-RPC 2.0 request to the Splunk MCP endpoint."""
        payload = {
            "jsonrpc": "2.0",
            "id":      1,
            "method":  method,
            "params":  params or {},
        }
        resp = requests.post(
            self.base_url,
            headers=self.headers,
            json=payload,
            verify=self.verify_ssl,
            timeout=60,
        )
        resp.raise_for_status()
        data = resp.json()
        if "error" in data:
            raise RuntimeError(f"MCP error: {data['error']}")
        return data.get("result", {})

    # ── Public API ─────────────────────────────────────────────────────────────

    def list_tools(self) -> list[dict]:
        """Return all tools exposed by the Splunk MCP Server."""
        result = self._rpc("tools/list")
        return result.get("tools", [])

    def call_tool(self, tool_name: str, arguments: dict) -> str:
        """Call a specific Splunk MCP tool and return the text result."""
        result = self._rpc("tools/call", {"name": tool_name, "arguments": arguments})
        content = result.get("content", [])
        # MCP returns a list of content blocks; join all text blocks
        return "\n".join(
            block.get("text", "") for block in content if block.get("type") == "text"
        )

    # ── Convenience wrappers ──────────────────────────────────────────────────

    def search(self, spl_query: str, earliest: str = "-24h", latest: str = "now") -> str:
        """Run a raw SPL search and return results as a string."""
        return self.call_tool("search", {
            "query":    spl_query,
            "earliest": earliest,
            "latest":   latest,
        })

    def get_index_info(self, index_name: str) -> str:
        """Get metadata about a Splunk index."""
        return self.call_tool("get_index_info", {"index": index_name})

    def list_indexes(self) -> str:
        """List all available Splunk indexes."""
        return self.call_tool("list_indexes", {})

    def get_fields(self, index_name: str, sourcetype: str = None) -> str:
        """Get fields for an index/sourcetype."""
        args = {"index": index_name}
        if sourcetype:
            args["sourcetype"] = sourcetype
        return self.call_tool("get_fields", args)

    # def get_user_info(self, username: str) -> str:
    #     """Get specific user info directly via Splunk REST API."""
    #     import requests
    #     url = f"https://127.0.0.1:8089/services/authentication/users/{username}"
    #     resp = requests.get(
    #         url,
    #         headers={"Authorization": f"Bearer {SPLUNK_TOKEN}"},
    #         verify=False,
    #         params={"output_mode": "json"}
    #     )
    #     if resp.status_code == 404:
    #         return f"User '{username}' not found in Splunk"
    #     resp.raise_for_status()
    #     data = resp.json()
    #     entry = data.get("entry", [{}])[0]
    #     content = entry.get("content", {})
    #     return (
    #         f"User: {entry.get('name')}\n"
    #         f"Roles: {content.get('roles', [])}\n"
    #         f"Real name: {content.get('realname', '')}\n"
    #         f"Email: {content.get('email', '')}\n"
    #         f"Default app: {content.get('defaultApp', '')}"
    #     )


# ─── Ollama + Splunk MCP Agent ────────────────────────────────────────────────

class SplunkQueryAgent:
    """
    Uses Ollama (tool-calling) to answer natural language questions
    about Splunk data by calling the Splunk MCP Server tools.
    """

    def __init__(self):
        self.mcp    = SplunkMCPClient()
        self.ollama = OllamaToolCaller(OLLAMA_HOST, OLLAMA_MODEL)

    def _get_ollama_tools(self) -> list[dict]:
        """Fetch MCP tools and convert to Ollama tool format."""
        tools = self.mcp.list_tools()
        return [
            {
                "type": "function",
                "function": {
                    "name":        t["name"],
                    "description": t.get("description", ""),
                    "parameters":  t.get("inputSchema", {"type": "object", "properties": {}}),
                },
            }
            for t in tools
        ]

    def ask(self, question: str) -> str:
        """
        Answer a natural language question about Splunk data.

        Example:
            agent.ask("How many events are in test_index1 today?")
            agent.ask("Show me the latest 5 errors from test_index1")
            agent.ask("What sourcetypes exist in my Splunk instance?")
        """
        print(f"\n🤔 Question: {question}")

        tools = self._get_ollama_tools()
        print(f"📦 Loaded {len(tools)} Splunk MCP tools")

        messages = [
            {
                "role":    "system",
                "content": (
                    "You are a Splunk analyst. Use the available tools to query "
                    "Splunk and answer questions accurately. "
                    "IMPORTANT RULES:\n"
                    "1. When asked about a specific user, ALWAYS pass the exact "
                    "username as an argument to the tool.\n"
                    "2. Never return results about other users when a specific "
                    "username is asked.\n"
                    "3. If a user is not found in results, say clearly "
                    "'User not found in Splunk'.\n"
                    "4. Always filter results to match exactly what was asked."
                ),
            },
            {"role": "user", "content": question},
        ]

        # First Ollama call — may return tool_calls
        response = self.ollama.chat(messages, tools)

        # Execute any tool calls and feed results back
        if response.get("tool_calls"):
            for tc in response["tool_calls"]:
                tool_name = tc["function"]["name"]
                tool_args = tc["function"]["arguments"]
                if isinstance(tool_args, str):
                    tool_args = json.loads(tool_args)

                print(f"🔧 Calling Splunk tool: {tool_name}({tool_args})")
                tool_result = self.mcp.call_tool(tool_name, tool_args)
                print(f"📊 Splunk returned: {tool_result[:200]}{'...' if len(tool_result) > 200 else ''}")

                # Append assistant + tool result to conversation
                messages.append({"role": "assistant",  "content": response.get("content", ""), "tool_calls": response["tool_calls"]})
                messages.append({"role": "tool",       "content": tool_result, "name": tool_name})

            # Second Ollama call — synthesise final answer
            final = self.ollama.chat(messages, tools=[])
            return final.get("content", "No response")

        return response.get("content", "No response")


# ─── Minimal Ollama HTTP Wrapper ──────────────────────────────────────────────

class OllamaToolCaller:
    """Thin wrapper around Ollama /api/chat for tool-calling."""

    def __init__(self, host: str, model: str):
        self.url   = f"{host}/api/chat"
        self.model = model

    def chat(self, messages: list[dict], tools: list[dict]) -> dict:
        payload = {
            "model":    self.model,
            "messages": messages,
            "stream":   False,
        }
        if tools:
            payload["tools"] = tools

        resp = requests.post(self.url, json=payload, timeout=120)
        resp.raise_for_status()
        return resp.json().get("message", {})


# ─── CLI entrypoint ───────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys

    agent = SplunkQueryAgent()

    # If a question is passed as a CLI argument
    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:])
        answer = agent.ask(question)
        print(f"\n✅ Answer: {answer}")
    else:
        # Interactive mode
        print("="*60)
        print("Splunk Query Agent — powered by Ollama + Splunk MCP")
        print("Type 'exit' to quit")
        print("="*60)

        while True:
            try:
                question = input("\n❓ Ask about your Splunk data: ").strip()
                if question.lower() in ("exit", "quit", "q"):
                    break
                if not question:
                    continue
                answer = agent.ask(question)
                print(f"\n✅ {answer}")
            except KeyboardInterrupt:
                break

        print("\nGoodbye!")
