import { z } from "zod";

export const ScenarioIdSchema = z.enum([
  "cycling_downtown",
  "yosemite_backup",
  "lab",
]);

export type ScenarioId = z.infer<typeof ScenarioIdSchema>;
