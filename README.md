# RG1 COGS Lab

Local Streamlit dashboard, preloaded with the supplied July 2025 indented BOM. No network services are needed after installing dependencies. Keep this folder private if the BOM is confidential.

## Run (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

On macOS/Linux use `python3 -m venv .venv`, `.venv/bin/python -m pip install -r requirements.txt`, and `.venv/bin/python -m streamlit run app.py`.

## Workflow

1. Select left leg (default), right leg, both legs, or full clinical kit.
2. Review inferred manufacturing categories and fill missing cost lines in the editor. Edits are session-local and scope-specific. Export the classified BOM to retain a record; replacement uploads expect the original indented CSV schema and item paths.
3. Inspect process, part Pareto, assembly and supplier tabs.
4. In Scale simulator, enter percent reductions per category or per part, volume, tooling/NRE, assembly hours, loaded labor rate, material scrap and overhead. A part-specific override replaces the category discount. No automatic volume discounts are assumed.
5. Export the scenario line items or inspect the source audit.

## Calculation assumptions

Leaf-level extended costs are preferred over rounded unit costs; quantities of all ancestors are multiplied. Nonzero parent costs are flagged and excluded to avoid double counting ($0.13 waistpack harness row). Missing or zero prices are flagged and contribute zero until corrected. Categories are heuristic assignments from descriptions and suppliers, not confirmed process specifications. Instrumentation includes the entire instrumented gear price. Scope quantities are not interchangeable (one scope may be a leg, two legs, or a kit).

Recurring modeled COGS = (future material BOM / (1 - scrap fraction) + hours × rate) × (1 + overhead fraction). Effective COGS adds tooling / production quantity. Material-only tooling break-even = tooling / material savings, independent of labor/scrap/overhead. The volume curve holds all input discounts constant and varies tooling amortization only. It is not a supplier quotation or a validated accounting model.

Baseline checked: left $2,628.69; right $2,627.71; both $5,256.40; kit $9,907.52.
