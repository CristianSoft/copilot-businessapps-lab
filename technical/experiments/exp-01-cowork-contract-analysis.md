# EXP-01 · Microsoft 365 Copilot Cowork Plugin: Contract Analysis

## Question
Can legal and procurement users analyse, summarise and compare contracts **inside Microsoft 365 Copilot**, using a company-specific skill (clause taxonomy and risk scoring) served by our own MCP server?

## Design

```mermaid
%%{init: {'theme':'base','themeVariables':{'fontFamily':'Segoe UI, Inter, sans-serif','primaryColor':'#ffffff','primaryTextColor':'#1b2240','primaryBorderColor':'#1b2240','lineColor':'#5b5bd6','secondaryColor':'#eef0fb','tertiaryColor':'#f6f7fb'}}}%%
flowchart LR
    classDef accent fill:#eef0fb,stroke:#5b5bd6,stroke-width:1.5px,color:#1b2240
    U(["User in Word / Outlook"]) --> CW["Copilot Cowork"]
    CW --> SK["Skill: contract-analysis<br/>(SKILL.md + clause taxonomy +<br/>risk scoring)"]:::accent
    CW -->|"JSON-RPC 2.0 /api/mcp"| MCP["MCP server (Express, TypeScript)<br/>analyzeContract · summarizeContract ·<br/>compareContracts · searchCaseLaw"]
    MCP --> LLM["Model endpoint"]
```

| Element | Location |
|---|---|
| Plugin manifest (capabilities `cowork`, `skills`; MCP endpoint; document permissions) | `copilot-cowork-plugin/manifest.json` |
| Skill definition (trigger phrases, workflow discovery → analysis → recommendation, output schema) | `copilot-cowork-plugin/skills/contract-analysis/SKILL.md` |
| Domain references (clause taxonomy, risk scoring) | `skills/contract-analysis/references/` |
| MCP server + tools | `copilot-cowork-plugin/apps/mcp-server/` |
| Validation and packaging scripts | `copilot-cowork-plugin/scripts/` |

## Results
- The manifest validates and the plugin packages.
- MCP server tools are unit-tested (`vitest`). During this review I fixed a type-declaration build error (`createServer` now declares its `Express` return type), and CI now runs from the repository root.

## Limitations and next steps
- The model service is a placeholder that calls a public endpoint with an API key. **Next:** switch it to Microsoft Foundry with Entra ID (the same approach as `FoundryLLM` in EXP-02).
- `searchCaseLaw` returns sample data. **Next:** connect a curated legal source.
- Add an evaluation set of real (anonymised) contracts with expected clause classifications.

**Decision:** adapt. Keep the skill + MCP pattern, and replace the model layer.

*Engineer Verduga*
