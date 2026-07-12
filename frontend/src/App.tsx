import { useEffect, useState } from "react";
import {
  Bootstrap,
  ReviewSummary,
  SettingsSummary,
  cancelRun,
  fetchArtifact,
  fetchBootstrap,
  fetchSettings,
  startRun,
} from "./api";

type Tab = "project" | "review" | "settings";

const RUBRIC_LABELS: { key: keyof ReviewSummary["scores"]; label: string }[] = [
  { key: "target_visibility", label: "Target visibility" },
  { key: "camera_motion", label: "Camera motion" },
  { key: "composition", label: "Composition" },
  { key: "cinematic_language", label: "Cinematic language" },
  { key: "story_continuity", label: "Story continuity" },
  { key: "technical_quality", label: "Technical quality" },
];

function ScoreBar({ label, value }: { label: string; value: number }) {
  return (
    <div className="score-row">
      <div className="score-meta">
        <span>{label}</span>
        <strong>{value.toFixed(0)}</strong>
      </div>
      <div className="score-track" aria-hidden>
        <div className="score-fill" style={{ width: `${Math.max(0, Math.min(100, value))}%` }} />
      </div>
    </div>
  );
}

function GateChip({ label, score }: { label: string; score: number }) {
  const tone =
    label === "DEMO_PRESENT" || label === "AUTONOMY_READY"
      ? "ok"
      : label === "LAB_RETRY"
        ? "warn"
        : "bad";
  return (
    <span className={`chip chip-${tone}`}>
      {score.toFixed(1)} · {label}
    </span>
  );
}

function validationTone(decision: unknown): string {
  const d = String(decision ?? "").toLowerCase();
  if (d === "approve") return "ok";
  if (d === "escalate") return "warn";
  if (d === "reject") return "bad";
  return "idle";
}

export function App() {
  const [tab, setTab] = useState<Tab>("project");
  const [boot, setBoot] = useState<Bootstrap | null>(null);
  const [settings, setSettings] = useState<SettingsSummary | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [viewer, setViewer] = useState<{ key: string; name: string; text: string } | null>(
    null,
  );
  const [fixture, setFixture] = useState(true);

  useEffect(() => {
    let alive = true;
    const tick = async () => {
      try {
        const data = await fetchBootstrap();
        if (alive) {
          setBoot(data);
          setError(null);
        }
      } catch (err) {
        if (alive) setError(err instanceof Error ? err.message : String(err));
      }
    };
    tick();
    const id = window.setInterval(tick, 1500);
    return () => {
      alive = false;
      window.clearInterval(id);
    };
  }, []);

  useEffect(() => {
    if (tab !== "settings") return;
    fetchSettings()
      .then(setSettings)
      .catch((err) => setError(err instanceof Error ? err.message : String(err)));
  }, [tab]);

  const project = boot?.project ?? null;
  const run = boot?.run ?? null;
  const running = run?.status === "running" || run?.status === "queued";

  async function onRun(
    scenario: "cycling_downtown" | "yosemite_backup",
    actions: ("plan" | "execute")[],
  ) {
    setBusy(true);
    setError(null);
    try {
      await startRun({
        scenario_id: scenario,
        actions,
        fixture,
        execute_mode: "demo",
        live_desktop: false,
        reuse_latest: true,
      });
      setTab("project");
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setBusy(false);
    }
  }

  async function onCancel() {
    if (!run?.id) return;
    setBusy(true);
    try {
      await cancelRun(run.id);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setBusy(false);
    }
  }

  async function openArtifact(key: string) {
    if (!project) return;
    try {
      const data = await fetchArtifact(project.project_id, key);
      const text =
        typeof data.content === "string"
          ? data.content
          : JSON.stringify(data.content, null, 2);
      setViewer({ key: data.key, name: data.name, text });
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  }

  const timeline = project?.timeline_review;
  const video = project?.video_review;
  const valDecision =
    project?.validation && typeof project.validation === "object"
      ? (project.validation as { decision?: string }).decision
      : undefined;

  return (
    <div className="frame">
      <header className="hero">
        <p className="brand">GeoWave</p>
        <h1>{project?.title ?? "Geographic cinematographer"}</h1>
        <p className="lede">
          {project?.prompt ??
            "Plan a camera path, clear terrain, drive Earth Studio — judges follow the spine here."}
        </p>
        <div className="hero-meta">
          <span className="badge">{(project?.mode ?? boot?.health.mode ?? "demo").toUpperCase()}</span>
          <span className="badge badge-soft">stage · {project?.stage ?? "idle"}</span>
          {boot && (
            <span className="badge badge-soft">
              API {boot.health.dry_run ? "dry-run" : "live"} · v{boot.health.version}
            </span>
          )}
        </div>
      </header>

      <nav className="tabs" aria-label="Primary">
        {(["project", "review", "settings"] as Tab[]).map((id) => (
          <button
            key={id}
            type="button"
            className={tab === id ? "tab active" : "tab"}
            onClick={() => setTab(id)}
          >
            {id}
          </button>
        ))}
      </nav>

      {error && <p className="banner error">{error}</p>}

      {tab === "project" && (
        <section className="panel project-panel">
          <div className="live-strip">
            <div>
              <p className="eyebrow">Live status</p>
              <p className="live-main">
                {run ? (
                  <>
                    <strong>{run.status}</strong> · {run.stage}
                    {run.message ? ` — ${run.message}` : ""}
                  </>
                ) : (
                  "No active run — start primary or backup below"
                )}
              </p>
            </div>
            <div className={`approval approval-${validationTone(valDecision)}`}>
              <span className="eyebrow">NemoClaw</span>
              <strong>{valDecision ? String(valDecision).toUpperCase() : "IDLE"}</strong>
            </div>
            <div className="approval approval-idle">
              <span className="eyebrow">H Company</span>
              <strong>
                {project?.settings.dry_run ?? boot?.health.dry_run ? "DRY / MOCK" : "DESKTOP"}
              </strong>
            </div>
          </div>

          <div className="actions">
            <button
              type="button"
              className="btn primary"
              disabled={busy || running}
              onClick={() => onRun("cycling_downtown", ["plan", "execute"])}
            >
              Run golden primary
            </button>
            <button
              type="button"
              className="btn"
              disabled={busy || running}
              onClick={() => onRun("yosemite_backup", ["plan", "execute"])}
            >
              Run Yosemite backup
            </button>
            <button
              type="button"
              className="btn"
              disabled={busy || running}
              onClick={() => onRun("cycling_downtown", ["plan"])}
            >
              Plan only
            </button>
            <button type="button" className="btn ghost" disabled={!running || busy} onClick={onCancel}>
              Cancel
            </button>
            <button type="button" className="btn ghost" disabled title="Stub — Lab pause not wired">
              Pause
            </button>
            <label className="check">
              <input
                type="checkbox"
                checked={fixture}
                onChange={(e) => setFixture(e.target.checked)}
                disabled={running}
              />
              Fixture plan
            </label>
          </div>

          <div className="split">
            <div>
              <p className="eyebrow">Artifacts</p>
              <ul className="artifact-list">
                {(project?.artifacts ?? []).length === 0 && (
                  <li className="muted">No project yet — run a scenario</li>
                )}
                {(project?.artifacts ?? []).map((a) => (
                  <li key={a.key}>
                    <button type="button" className="linkish" onClick={() => openArtifact(a.key)}>
                      {a.key}
                    </button>
                    <span className="muted">{a.name}</span>
                  </li>
                ))}
              </ul>
            </div>
            <div>
              <p className="eyebrow">Scores</p>
              {timeline ? (
                <p>
                  Timeline <GateChip label={timeline.gate_label} score={timeline.overall_score} />
                </p>
              ) : (
                <p className="muted">No timeline review yet</p>
              )}
              {video ? (
                <p>
                  Video <GateChip label={video.gate_label} score={video.overall_score} />
                </p>
              ) : (
                <p className="muted">No video review yet</p>
              )}
              {project && (
                <p className="muted tiny">review source · {project.review_source}</p>
              )}
            </div>
          </div>

          <div>
            <p className="eyebrow">Execution log</p>
            <pre className="log">
              {(run?.log?.length ? run.log : project?.logs ?? []).join("\n") || "—"}
            </pre>
          </div>

          <div>
            <p className="eyebrow">Prospective (not Demo-critical)</p>
            <ul className="prospects">
              {(boot?.prospects ?? []).map((p) => (
                <li key={p.id} className="prospect">
                  <div>
                    <strong>{p.title}</strong>
                    <span className="chip chip-idle">{p.status}</span>
                  </div>
                  <p>{p.blurb}</p>
                  <button type="button" className="btn ghost" disabled>
                    Coming later
                  </button>
                </li>
              ))}
            </ul>
          </div>
        </section>
      )}

      {tab === "review" && (
        <section className="panel">
          {!timeline && !video && (
            <p className="muted">No reviews yet — run plan, or golden fallback loads after a project exists.</p>
          )}
          {timeline && (
            <div className="review-block">
              <div className="review-head">
                <h2>Timeline review</h2>
                <GateChip label={timeline.gate_label} score={timeline.overall_score} />
              </div>
              {RUBRIC_LABELS.map(({ key, label }) => (
                <ScoreBar key={key} label={label} value={timeline.scores[key]} />
              ))}
              {timeline.problems.length > 0 && (
                <>
                  <p className="eyebrow">Problems</p>
                  <ul>
                    {timeline.problems.map((p) => (
                      <li key={p}>{p}</li>
                    ))}
                  </ul>
                </>
              )}
              {timeline.suggestions.length > 0 && (
                <>
                  <p className="eyebrow">Suggestions</p>
                  <ul>
                    {timeline.suggestions.map((s) => (
                      <li key={s}>{s}</li>
                    ))}
                  </ul>
                </>
              )}
            </div>
          )}
          {video && (
            <div className="review-block">
              <div className="review-head">
                <h2>Video review</h2>
                <GateChip label={video.gate_label} score={video.overall_score} />
              </div>
              {RUBRIC_LABELS.map(({ key, label }) => (
                <ScoreBar key={key} label={label} value={video.scores[key]} />
              ))}
            </div>
          )}
          <div className={`approval approval-${validationTone(valDecision)} wide`}>
            <span className="eyebrow">Approval state</span>
            <strong>{valDecision ? String(valDecision).toUpperCase() : "IDLE"}</strong>
            <p className="muted">Soft Demo gate · ≥80 DEMO_PRESENT (does not hard-block)</p>
          </div>
        </section>
      )}

      {tab === "settings" && (
        <section className="panel">
          <p className="lede">Read-mostly Demo controls. Durable edits live in <code>.env</code>.</p>
          {settings ? (
            <dl className="settings-grid">
              <div>
                <dt>Mode</dt>
                <dd>{settings.mode}</dd>
              </div>
              <div>
                <dt>Dry run</dt>
                <dd>{settings.dry_run ? "on" : "off"}</dd>
              </div>
              <div>
                <dt>NemoClaw</dt>
                <dd>{settings.nemoclaw_enabled ? "enabled" : "off"}</dd>
              </div>
              <div>
                <dt>Validation preferred</dt>
                <dd>{settings.validation_preferred}</dd>
              </div>
              <div>
                <dt>Allow fallback</dt>
                <dd>{settings.nemoclaw_allow_fallback ? "yes" : "no"}</dd>
              </div>
              <div>
                <dt>LLM live ready</dt>
                <dd>{settings.llm_live_ready ? "yes" : "no"}</dd>
              </div>
              <div>
                <dt>Min clearance</dt>
                <dd>{settings.min_clearance_m} m</dd>
              </div>
              <div>
                <dt>Keyframe density</dt>
                <dd>{settings.keyframe_density}</dd>
              </div>
            </dl>
          ) : (
            <p className="muted">Loading…</p>
          )}
          <p className="muted tiny">{settings?.note}</p>
        </section>
      )}

      {viewer && (
        <div className="modal" role="dialog" aria-modal="true">
          <div className="modal-card">
            <div className="review-head">
              <h2>{viewer.key}</h2>
              <button type="button" className="btn ghost" onClick={() => setViewer(null)}>
                Close
              </button>
            </div>
            <p className="muted tiny">{viewer.name}</p>
            <pre className="log tall">{viewer.text}</pre>
          </div>
        </div>
      )}
    </div>
  );
}
