# 01 · Lab Method

> Every experiment answers one business question with working code, and ends with a decision: adopt, adapt or drop.

## The experiment cycle

```mermaid
%%{init: {'theme':'base','themeVariables':{'fontFamily':'Segoe UI, Inter, sans-serif','primaryColor':'#ffffff','primaryTextColor':'#1b2240','primaryBorderColor':'#1b2240','lineColor':'#5b5bd6','secondaryColor':'#eef0fb','tertiaryColor':'#f6f7fb'}}}%%
flowchart LR
    classDef accent fill:#eef0fb,stroke:#5b5bd6,stroke-width:1.5px,color:#1b2240
    Q["1 · QUESTION<br/>business problem +<br/>hypothesis"] --> D["2 · DESIGN<br/>smallest thing that<br/>can answer it"]
    D --> B["3 · BUILD<br/>working code,<br/>offline-first"]:::accent
    B --> T["4 · TEST<br/>automated tests +<br/>evaluation set"]
    T --> L["5 · LEARN<br/>adopt · adapt · drop"]
    L -.-> Q
```

## Rules I follow

1. **Offline-first.** Every experiment runs without credentials (mock providers), so it can be tested in CI and demonstrated anywhere. Real models plug in through configuration.
2. **Controls before features.** Identity, isolation, audit and human approval are built in the first version, not added later.
3. **Measure.** Each experiment records cost (tokens/credits), latency and quality.
4. **Write it down.** Each experiment has a write-up with the hypothesis, design, results, limitations and next steps.

## Write-up template

| Section | Content |
|---|---|
| Question | The business problem and the hypothesis |
| Design | Architecture diagram and key decisions |
| Build | What was built, where the code is |
| Results | Tests, evaluation, cost and latency observations |
| Limitations | What the experiment does not prove |
| Decision | Adopt / adapt / drop, and the next experiment |

*Engineer Verduga*
