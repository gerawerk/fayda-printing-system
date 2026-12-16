export interface HealthResponse {
  status: "ok";
  service: string;
  version: string;
  environment: string;
  print_mode: "SAMPLE" | "OFFICIAL";
  timestamp: string;
}

export interface ReadinessResponse {
  status: "ready" | "degraded";
  database: "connected" | "unavailable";
  timestamp: string;
}
