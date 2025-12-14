# ESG-LD Topics v1.0

Topics are stable strings that label what a Claim is about. ESG-LD does not mandate a full ontology.
Topics should be:
- concise
- stable
- human-readable
- predictable

## Recommended namespace structure

- `E` Environmental
- `S` Social
- `G` Governance

Examples (starter set):
- `E.S1.GHG.Scope1`
- `E.S1.GHG.Scope2.Location`
- `E.S1.GHG.Scope2.Market`
- `E.S1.GHG.Scope3.Total`
- `E.Energy.Electricity.kWh`
- `E.Energy.Fuel.Diesel.Liters`
- `E.Offset.Credits.Retired.tCO2e`
- `G.Policy.DataRetention.Days`
- `G.Security.Incidents.Count`
- `S.Workforce.Headcount`
- `S.Workforce.Turnover.Rate`

## Rules
- Topics MUST NOT change meaning once published
- Additive expansion is allowed
- Framework mappings (GRI/ISSB/CSRD) are out of scope for v1.0
