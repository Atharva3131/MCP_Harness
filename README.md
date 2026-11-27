# Mamenta Sarvam MCP Harness

This local test harness checks Mamenta MCP tools through a Sarvam chat model.

```text
Streamlit → FastAPI → Sarvam Chat Completions
                         ↓
                  MCP Streamable HTTP
                         ↓
                    Mamenta MCP
                         ↓
                       BFF
```

These read and controlled write tools are exposed:

- `get_prices`
- `evaluate_price_change`
- `search_products`
- `get_product_details`
- `get_catalog_errors`
- `get_marketplace_requirements`
- `validate_product`
- `sync_prices`
- `update_price`
- `propose_catalog_correction`
- `publish_product`

Write tools are enabled for controlled testing. Confirm all arguments carefully
before allowing the assistant to call a write operation.

## Setup (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set:

- `SARVAM_API_KEY`: your Sarvam subscription key.
- `MCP_AUTHORIZATION`: the complete `Authorization` value from your working `mcp.json`.
  This is preferred when you do not know the separate Basic Auth password.
- Alternatively, set `MCP_USERNAME` and `MCP_PASSWORD`; the complete authorization
  header takes precedence when both forms are present.
- `MCP_SERVER_URL`: leave as `http://localhost:8080/mcp` for local testing.

`SARVAM_MODEL` defaults to `glm5.3-flash`, which supports tool calling. You can
change it to another Sarvam-supported tool-calling model if needed.

## Run

Start the BFF first, then the MCP server. The BFF must be able to reach its
Elasticsearch dependency before it can start.

Start FastAPI in one terminal:

```powershell
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
```

Start Streamlit in another:

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run streamlit_app.py
```

Open `http://localhost:8501`.

## Verify connectivity

```powershell
Invoke-RestMethod http://localhost:8000/health
Invoke-RestMethod http://localhost:8000/tools
```

## Suggested prompts

```text
What is the current price of SKU 98765437 for seller 5?
```

```text
Would changing SKU 98765437 to USD 450 be a large price change?
```

```text
Show me the details for SKU 98765437 on marketplace 36 for seller 5.
```

```text
Validate SKU 98765437 for marketplace 36 without publishing it.
```

The Streamlit UI displays each selected tool, its arguments, and the raw MCP
result, so LLM tool selection can be checked separately from backend behavior.

## Tool-call log

Every MCP tool attempt is appended to:

```text
logs/tool_calls.jsonl
```

Each line contains JSON with the UTC timestamp, tool name, arguments, success/error
status, duration, and result. The log is local and is ignored by Git.
