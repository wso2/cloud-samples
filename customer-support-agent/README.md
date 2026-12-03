# Customer Support Agent

A support agent for a demo outdoor gear store. Users ask about products, stock and store policies, and the agent
answers with live product data. It shows an AI agent, an MCP server and an API working together across Choreo Cloud.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/architecture-dark.svg">
  <img alt="Customer Support Agent architecture" src="docs/architecture-light.svg">
</picture>

**What gets deployed**

- **Agent Management:** the Customer Support Agent
- **Integration:** the Products MCP server and the Products API

**How it fits together:** the agent finds answers through the Products MCP server, which reads the Products API.
Agent Management makes the MCP server and the LLM available to the agent through its gateway.

**Needs:** an LLM provider in Agent Management for Anthropic, OpenAI, Gemini or Mistral.

| Component | Runs on | Path | Language |
|---|---|---|---|
| Products API | Integration, REST API | `products-api/` | Ballerina 2201.14.1 |
| Products MCP server | Integration, `mcp-server` | `products-mcp/` | Ballerina 2201.14.1 |
| Customer Support Agent | Agent Management, platform-hosted chat agent | `agent/` | Python 3.11 |

The store is Summit Outdoor, a fictional store. The catalog, stock and policies are mock data, and everything is
read-only.

## Deploy on Choreo Cloud

Deploy all three into the same project, to Development, in this order. The agent comes first: its first build takes
the longest, and runs while you deploy the integrations.

### 1. Create the agent

In Agent Management, create a platform-hosted Python agent from this repository: app path `/customer-support-agent/agent`, Python 3.11,
default chat interface. Its first build and deploy start on their own. It starts without the MCP server and an LLM
provider, and answers that they aren't connected yet; you connect them in step 4.

### 2. Deploy the Products API

In Integration, create an integration from this repository: REST API, path `customer-support-agent/products-api`, WSO2 Integrator
runtime. Deploy it.

### 3. Deploy the MCP server

Create another integration from this repository: type `mcp-server`, path `customer-support-agent/products-mcp`, WSO2 Integrator runtime.
It needs no environment variables. Build it, then link it to the API before you deploy it:

1. In its **Configure** form, link the `productsApiUrl` configurable to the Products API's endpoint. The MCP server
   then calls the API inside the project, with no gateway and no API key, and the platform keeps the address up
   to date.
2. Deploy it. Agent Management adds it as an MCP proxy on its gateway. Wait until the proxy is `Deployed` in
   Development.

### 4. Connect the agent

When the agent's first deploy is done and the MCP proxy is `Deployed`:

1. Attach the MCP proxy from step 3 with the configuration name `PRODUCTS_MCP`, so the env vars are
   `PRODUCTS_MCP_URL` and `PRODUCTS_MCP_API_KEY`.
2. Attach an Anthropic, OpenAI, Gemini or Mistral LLM provider with the configuration name `LLM_PROVIDER`, so the env
   vars are `LLM_PROVIDER_URL`, `LLM_PROVIDER_API_KEY` and `LLM_PROVIDER_PROVIDER`. If the provider isn't Anthropic,
   check that the agent's environment now has `LLM_PROVIDER_PROVIDER`. If it doesn't, this Agent Management version
   doesn't pass the provider's type yet: attach an Anthropic provider instead.
3. Deploy the agent again, then open **Try It** and ask, for example, "Is the Trailblazer jacket in stock in size M?".

## Products API

A read-only REST API over mock data, with no auth code. The MCP server calls it inside the project. Base path
`/api/v1`, port `8080`.

| Method and path | Returns |
|---|---|
| `GET /products?query=&category=` | Matching products, best rated first |
| `GET /products/{sku}` | One product |
| `GET /products/{sku}/stock` | Units per size |
| `GET /policies`, `GET /policies/{topic}` | Store policies: returns, shipping, warranty, price-match |
| `GET /health` | `{"status":"ok"}` |

## Products MCP server

Port `9090`, path `/mcp`, stateless. Four read-only tools:

| Tool | What it does |
|---|---|
| `searchProducts` | Search by words and optional category |
| `getProduct` | Full product details |
| `checkStock` | Units per size |
| `getPolicy` | One store policy |

A `404` from the API is reported as "not found"; any other failure as the catalog being unavailable, and logged.

| Env var | Default | Purpose |
|---|---|---|
| `PRODUCTS_API_URL` | `http://localhost:8080` | The Products API's address, with or without `/api/v1`, for local runs |

| Configurable | Default | Purpose |
|---|---|---|
| `productsApiUrl` | empty, which falls back to `PRODUCTS_API_URL` | The Products API's address. On Choreo Cloud, link it to the API's endpoint |

## Customer Support Agent

Serves `POST /chat` on port `8000` (`{"message", "session_id"}` in, `{"response", "session_id"}` out) and
`GET /health`. Agent Management starts it with `python main.py`.

| Env var | Required | Purpose |
|---|---|---|
| `PRODUCTS_MCP_URL` | Yes, to answer product questions | The MCP gateway URL plus `/mcp`. Without it the agent still starts, and answers that the product catalog isn't connected yet. |
| `MCP_API_KEY` or `PRODUCTS_MCP_API_KEY` | When the MCP gateway checks keys | Sent as `X-API-Key`. Store it as a secret |
| `LLM_PROVIDER_URL`, and `LLM_PROVIDER_KEY` or `LLM_PROVIDER_API_KEY` | When `USE_LLM_PROVIDER=true`, to answer | Injected by Agent Management from the bound LLM provider. Without them the agent still starts, and answers that the LLM provider isn't connected yet. |
| `LLM_PROVIDER_PROVIDER` or `LLM_PROVIDER` | No, default `anthropic` | The provider's template: `anthropic`, `openai`, `gemini` or `mistralai`. Injected by Agent Management |
| `USE_LLM_PROVIDER` | No, default `true` | `false` for a local run straight against Anthropic |
| `ANTHROPIC_API_KEY` | When `USE_LLM_PROVIDER=false` | Local runs only |
| `MODEL` | No, default per provider | `claude-sonnet-5-5`, `gpt-4o-mini`, `gemini-3.5-flash-lite` or `mistral-small-2603` |
| `MAX_TOKENS` | No, default `16000` | Cap on each reply |
| `STORE_NAME` | No, default `Summit Outdoor` | Name used in the instructions |

The agent sends the provider key in `API-Key`, which the Agent Management gateway reads, and calls the provider's own API
through it: Anthropic at `<LLM_PROVIDER_URL>/v1/messages` (a trailing `/v1` on the URL is dropped first), OpenAI at
`<LLM_PROVIDER_URL>/chat/completions`, Mistral at `<LLM_PROVIDER_URL>/v1/chat/completions`, and Gemini at
`<LLM_PROVIDER_URL>/v1beta/models/<model>:streamGenerateContent`. Azure OpenAI, Azure AI Foundry and AWS Bedrock aren't
supported: their model is the user's own deployment or account-enabled model, so the sample has no default to use.

Each default model is one a provider's basic account can use. On Gemini's and Mistral's free tiers, the provider may use
your requests to improve its models, so don't send real customer data through a free-tier key.

To check the provider wiring without keys, run `python -m pytest tests` in `agent` (with `pytest` installed).

## Run locally

From this folder:

```bash
cd products-api && bal run
```

```bash
cd products-mcp && bal run
```

```bash
cd agent
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export PRODUCTS_MCP_URL=http://localhost:9090/mcp USE_LLM_PROVIDER=false ANTHROPIC_API_KEY=<your-key>
python main.py
```

```bash
curl -X POST http://localhost:8000/chat -H "Content-Type: application/json" \
  -d '{"message": "Is the Trailblazer jacket in stock in size M?", "session_id": "demo"}'
```
