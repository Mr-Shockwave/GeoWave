const API = "/api";

async function getJson<T>(path: string): Promise<T> {
  const res = await fetch(`${API}${path}`);
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`${res.status} ${path}: ${text}`);
  }
  return res.json() as Promise<T>;
}

async function postJson<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${API}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`${res.status} ${path}: ${text}`);
  }
  return res.json() as Promise<T>;
}

export type RubricScores = {
  target_visibility: number;
  camera_motion: number;
  composition: number;
  cinematic_language: number;
  story_continuity: number;
  technical_quality: number;
};

export type ReviewSummary = {
  overall_score: number;
  gate_label: string;
  scores: RubricScores;
  problems: string[];
  suggestions: string[];
  retry_recommended?: boolean;
  gate_mode?: string;
};

export type ProjectStatus = {
  project_id: string;
  path: string;
  title: string;
  prompt: string;
  scenario_id: string;
  mode: string;
  stage: string;
  artifacts: { key: string; kind: string; name: string; relpath: string }[];
  timeline_review: ReviewSummary | null;
  video_review: ReviewSummary | null;
  review_source: string;
  validation: Record<string, unknown> | null;
  logs: string[];
  settings: { dry_run: boolean; mode: string; nemoclaw_enabled: boolean };
};

export type RunStatus = {
  id: string;
  scenario_id: string;
  actions: string[];
  status: string;
  stage: string;
  message: string;
  project_id: string | null;
  log: string[];
  error: string | null;
  cancel_requested: boolean;
  result: Record<string, unknown>;
};

export type Prospect = {
  id: string;
  title: string;
  status: string;
  blurb: string;
};

export type Bootstrap = {
  health: { status: string; version: string; mode: string; dry_run: boolean };
  project: ProjectStatus | null;
  run: RunStatus | null;
  prospects: Prospect[];
};

export type SettingsSummary = {
  mode: string;
  dry_run: boolean;
  nemoclaw_enabled: boolean;
  nemoclaw_allow_fallback: boolean;
  validation_preferred: string;
  min_clearance_m: number;
  keyframe_density: string;
  llm_live_ready: boolean;
  note: string;
};

export function fetchBootstrap() {
  return getJson<Bootstrap>("/ui/bootstrap");
}

export function fetchSettings() {
  return getJson<SettingsSummary>("/settings/summary");
}

export function fetchArtifact(projectId: string, key: string) {
  return getJson<{ key: string; name: string; content: unknown }>(
    `/projects/${encodeURIComponent(projectId)}/artifacts/${encodeURIComponent(key)}`,
  );
}

export function startRun(body: {
  scenario_id: "cycling_downtown" | "yosemite_backup";
  actions: ("plan" | "execute")[];
  fixture?: boolean;
  execute_mode?: "demo" | "lab";
  live_desktop?: boolean;
  reuse_latest?: boolean;
}) {
  return postJson<RunStatus>("/runs", body);
}

export function cancelRun(runId: string) {
  return postJson<RunStatus>(`/runs/${encodeURIComponent(runId)}/cancel`, {});
}

export function fetchRun(runId: string) {
  return getJson<RunStatus>(`/runs/${encodeURIComponent(runId)}`);
}
