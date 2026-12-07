# Customer Support Agent

A support agent for Summit Outdoor, a fictional outdoor gear store. Users ask about products, stock and store policies, and the agent answers with live product data through MCP tools. All data is read-only mock data.

Three components run in one project:

```
Customer Support Agent (Agent Management) ──▶ gateway (MCP proxy) ──▶ products-mcp (Integration) ──▶ products-api (Integration)
```

## Deploy on Choreo Cloud

Deploy all three into the project that the user chose, to the Development environment. Repository: `https://github.com/wso2/cloud-samples`, branch `master`. The sample is in the `customer-support-agent` folder, so every path below starts with it. Use these values as they are. Don't ask the user for the repository, the branch or a folder.

### Before you create anything

Check these with reads. If one fails, stop, say why, and create nothing.
- Agent Management and Integration are available to this organization.
- The organization has an LLM provider for Anthropic, OpenAI, Gemini or Mistral: list the organization's LLM providers. If it has several, ask which to use. If it has none, have the user add one now, without the API key passing through you, and continue when it is usable. Azure OpenAI, Azure AI Foundry and AWS Bedrock providers don't work with this sample.
- The names `products-api`, `products-mcp` and `customer-support-agent` are free in the project. If one is taken, ask the user for a different name and create it with that name.

### Then tell the user what you build, and wait

Before you create anything, end your turn with a message that tells the user, in a few lines of your own:

- You deploy the Customer Support Agent to the project they chose. It answers questions about products, stock and store policies with live data.
- Its three parts: the **Customer Support Agent**, the AI agent they chat with; the **Products MCP server**, the tools the agent uses to look up products and stock; and the **Products API**, the store data behind those tools.
- It is ready in about 15 minutes.

Show the architecture diagram in the same message (`docs/architecture-light.svg`, or `docs/architecture-dark.svg` on a dark background, in this folder). Close the message with a check's question when one is left, such as which LLM provider, or else ask whether to start. Start once the user answers. When the project already holds parts of the sample, skip this message and continue from the first step that is not done.

### Steps

Each step ends with a **Done when** line: what the platforms show once that step is complete. When parts of the sample may already exist in the project, check these lines in order, find the parts by their path in the repository, and continue from the first step whose line does not hold.

1. **Customer Support Agent, first.** It takes the longest, and a refusal shows before anything else exists. In Agent Management, create a platform-hosted Python agent named `customer-support-agent`: app path `/customer-support-agent/agent`, Python 3.11, default chat interface. Its first build and deploy start on their own. If the create is refused, stop and tell the user why.

   **Done when:** an agent from `customer-support-agent/agent` exists in the project. Its first build and deploy may still be running, and the deployed agent restarts until step 4 attaches the LLM provider; go on to the next step.
2. **Products API, while the agent builds.** In Integration, create an integration named `products-api`: type REST API, path `customer-support-agent/products-api`, WSO2 Integrator runtime. Build it and deploy it.

   **Done when:** an integration from `customer-support-agent/products-api` is deployed in Development.
3. **Products MCP server.** Create an integration named `products-mcp`: type `mcp-server`, path `customer-support-agent/products-mcp`, WSO2 Integrator runtime, no environment variables. Build it after `products-api` is deployed, then link it to the API before deploying it:
   - Link its configurable `wso2.products_mcp.productsApiUrl` to the endpoint of `products-api`. The platform then fills in the API's address inside the project.
   - Deploy it. Agent Management adds it as an MCP proxy on its own; wait until that proxy is `Deployed` in Development. Don't change the MCP server's endpoint visibility. If the proxy fails, or doesn't appear, tell the user.

   **Done when:** an integration from `customer-support-agent/products-mcp` is deployed in Development, its configurable `wso2.products_mcp.productsApiUrl` is linked to the endpoint of `products-api` with no deploy pending, and its MCP proxy is `Deployed` in Development.
4. **Connect the agent.** When the agent's first deploy is done and the proxy is `Deployed`:
   - Attach the MCP proxy with the configuration name `PRODUCTS_MCP`, so Agent Management injects `PRODUCTS_MCP_URL` and `PRODUCTS_MCP_API_KEY`.
   - Attach the LLM provider with the configuration name `LLM_PROVIDER`. Use exactly this name: Agent Management then injects `LLM_PROVIDER_URL`, `LLM_PROVIDER_API_KEY` and `LLM_PROVIDER_PROVIDER`. `LLM_PROVIDER_PROVIDER` is the provider's type (`anthropic`, `openai`, `gemini` or `mistralai`); the agent reads it to choose its client and that provider's default model.
   - If the provider isn't Anthropic, check that the agent's environment now has `LLM_PROVIDER_PROVIDER`. If it doesn't, this Agent Management version doesn't pass the provider's type yet: tell the user, and attach an Anthropic provider instead.
   - Deploy the agent again so that it gets the provider and the MCP server.

   **Done when:** the agent has an MCP binding `PRODUCTS_MCP` to that proxy and an LLM binding `LLM_PROVIDER`, its Development deployment is running, and no deploy is pending for its bindings.

### When it is done

When the agent is running, tell the user it is ready. Give them the link to the agent's Try It page and, where your tool has one, the command that chats with the agent, with a question to ask it: "Is the Trailblazer jacket in stock in size M?".

Then suggest two next steps: open the trace of that question in Agent Management, and add a guardrail to the LLM provider.

## Code

`products-api` and `products-mcp` are Ballerina 2201.14.1 (`bal build`, `bal run`). `agent` is Python 3.11 (`pip install -r requirements.txt`, `python main.py`). See `README.md` for local runs and every environment variable.
