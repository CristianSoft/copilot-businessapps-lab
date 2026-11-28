# Runbook · Mini Agent Factory on Azure

**Goal:** run the factory's MCP server on Azure with Microsoft Foundry models and no secrets.

```mermaid
%%{init: {'theme':'base','themeVariables':{'fontFamily':'Segoe UI, Inter, sans-serif','primaryColor':'#ffffff','primaryTextColor':'#1b2240','primaryBorderColor':'#1b2240','lineColor':'#5b5bd6','secondaryColor':'#eef0fb','tertiaryColor':'#f6f7fb'}}}%%
flowchart LR
    classDef accent fill:#eef0fb,stroke:#5b5bd6,stroke-width:1.5px,color:#1b2240
    CS["Copilot Studio"] -->|"MCP (OAuth)"| APIM["API Management"]
    APIM --> ACA["Container Apps<br/>factory MCP server<br/>managed identity"]:::accent
    ACA -->|"Entra ID token"| FDY["Microsoft Foundry<br/>model deployment"]
    ACA --> ST[("Azure Files / Blob<br/>one container per client")]
    ACA --> LAW["Log Analytics"]
```

## Steps

1. **Foundry**: create a Foundry resource and deploy a model (e.g. `gpt-4.1-mini`). Note the endpoint.
2. **Identity**: create a user-assigned managed identity and grant it **Cognitive Services OpenAI User** on the Foundry resource.
3. **Storage**: a storage account with one container/share per client. Mount it at `/data` and set `FACTORY_ROOT=/data`. Copy `clients/` there.
4. **Container image**:
   ```dockerfile
   FROM python:3.12-slim
   WORKDIR /app
   COPY . .
   RUN pip install --no-cache-dir ".[foundry,mcp]"
   ENV FACTORY_PROVIDER=foundry PORT=8765
   CMD ["python", "-m", "factory.mcp_server"]
   ```
5. **Container Apps**: deploy with the managed identity; set `FOUNDRY_ENDPOINT`, `FOUNDRY_DEPLOYMENT`, and `AZURE_CLIENT_ID` (the managed identity's client ID) so `DefaultAzureCredential` picks it up. Use internal ingress.
6. **API Management** in front: validate the JWT from Copilot Studio, apply rate limits, and log calls.
7. **Copilot Studio**: add the MCP tool with OAuth 2.0 (Entra ID) to APIM.

## Production hardening checklist
- [ ] Separate storage account (or at least a container with its own RBAC) per client.
- [ ] `approve_run` restricted to an Entra group of engineers (claim check in APIM or in the server).
- [ ] Azure AI Content Safety / Prompt Shields on inputs from tickets.
- [ ] Audit trail exported to Log Analytics with an immutable storage policy.
- [ ] Budget alerts in Azure Cost Management for the Foundry resource.

*Engineer Verduga*
