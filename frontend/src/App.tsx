import { ScenarioIdSchema } from "./schemas/scenario";

export function App() {
  const primary = ScenarioIdSchema.parse("cycling_downtown");

  return (
    <main className="shell">
      <p className="brand">GeoWave</p>
      <h1>Cycling downtown</h1>
      <p className="lede">
        Thin status shell for Phase 1a. Primary scenario id: <code>{primary}</code>
      </p>
      <p className="hint">Backend health: <code>GET /health</code> via Vite proxy <code>/api/health</code></p>
    </main>
  );
}
