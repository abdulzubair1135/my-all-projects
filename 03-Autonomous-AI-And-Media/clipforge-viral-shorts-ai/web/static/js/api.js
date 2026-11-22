/**
 * ClipForge AI - Unified API Client
 */
const API = {
  async get(url) {
    try {
      const res = await fetch(url);
      if (!res.ok) throw new Error(`HTTP ${res.status}: ${res.statusText}`);
      return await res.json();
    } catch (err) {
      console.error(`GET ${url} failed:`, err);
      throw err;
    }
  },

  async post(url, data = {}) {
    try {
      const res = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data)
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}: ${res.statusText}`);
      return await res.json();
    } catch (err) {
      console.error(`POST ${url} failed:`, err);
      throw err;
    }
  },

  // Campaigns
  getCampaigns(status = null, rightsOnly = false) {
    let url = `/api/campaigns?rights_only=${rightsOnly}`;
    if (status) url += `&status=${status}`;
    return this.get(url);
  },
  scanCampaigns() {
    return this.post("/api/campaigns/scan");
  },
  evaluateCampaign(id) {
    return this.post(`/api/campaigns/${id}/evaluate`);
  },

  // Clips
  getClips() {
    return this.get("/api/clips");
  },
  getProjects() {
    return this.get("/api/clips/projects");
  },
  createProject(campaignId, videoUrl) {
    return this.post("/api/clips/projects", { campaign_id: campaignId, source_video_url: videoUrl });
  },
  evaluateClip(clipId) {
    return this.post(`/api/clips/${clipId}/evaluate`);
  },

  // Video Rendering
  getRenderedVideos() {
    return this.get("/api/rendering");
  },
  triggerRender(clipId, options = {}) {
    return this.post("/api/rendering/trigger", { clip_id: clipId, ...options });
  },

  // Stickman
  getStickmanStates() {
    return this.get("/api/stickman/states");
  },

  // Publishing
  getPublishingQueue() {
    return this.get("/api/publishing/queue");
  },
  getPublisherStatus() {
    return this.get("/api/publishing/status");
  },
  getOAuthUrl() {
    return this.get("/api/publishing/oauth/url");
  },
  publishVideo(finalVideoId) {
    return this.post("/api/publishing/publish", { final_video_id: finalVideoId });
  },

  // Analytics & Earnings
  getAnalyticsSummary() {
    return this.get("/api/analytics/summary");
  },
  getEarnings() {
    return this.get("/api/analytics/earnings");
  },
  getChartData() {
    return this.get("/api/analytics/chart-data");
  },

  // Task Queue
  getTasks() {
    return this.get("/api/tasks");
  },
  getTaskLogs(taskId) {
    return this.get(`/api/tasks/${taskId}/logs`);
  },
  runPipeline(campaignId) {
    return this.post("/api/tasks/run-pipeline", { campaign_id: campaignId });
  },
  recoverTasks() {
    return this.post("/api/tasks/recover");
  },

  // Settings & Integrations
  getSettings() {
    return this.get("/api/settings");
  },
  updateSetting(key, value) {
    return this.post("/api/settings/update", { key, value });
  },
  updateCredential(provider, apiKey) {
    return this.post("/api/settings/credentials", { provider, api_key: apiKey });
  },
  testConnection(provider) {
    return this.post(`/api/settings/test-connection/${provider}`);
  },

  // Logs
  getLogs() {
    return this.get("/api/logs");
  },
  getErrorLogs() {
    return this.get("/api/logs/errors");
  }
};
