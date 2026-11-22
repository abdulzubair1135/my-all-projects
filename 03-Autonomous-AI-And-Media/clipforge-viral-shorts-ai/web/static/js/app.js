/**
 * ClipForge AI - Main Dashboard Application
 */

const App = {
  currentTab: "overview",
  chartInstance: null,
  refreshInterval: null,

  async init() {
    this.setupNavigation();
    await this.loadTab(this.currentTab);
    this.startAutoRefresh();
  },

  setupNavigation() {
    const navItems = document.querySelectorAll(".nav-item");
    navItems.forEach(item => {
      item.addEventListener("click", (e) => {
        e.preventDefault();
        const tab = item.getAttribute("data-tab");
        if (tab) {
          navItems.forEach(i => i.classList.remove("active"));
          item.classList.add("active");
          this.switchTab(tab);
        }
      });
    });
  },

  switchTab(tabName) {
    this.currentTab = tabName;
    document.querySelectorAll(".tab-panel").forEach(panel => {
      panel.classList.remove("active");
    });
    const target = document.getElementById(`tab-${tabName}`);
    if (target) {
      target.classList.add("active");
    }
    const pageTitle = document.getElementById("page-title");
    if (pageTitle) {
      pageTitle.textContent = this.formatTitle(tabName);
    }
    this.loadTab(tabName);
  },

  formatTitle(tab) {
    const map = {
      overview: "Dashboard Overview",
      campaigns: "Campaign Explorer",
      "ai-selector": "AI Campaign Selector",
      opusclip: "OpusClip Studio",
      clips: "Clip Library",
      stickman: "Stickman Mascot Studio",
      renderer: "Video Rendering Engine",
      publishing: "YouTube Publishing Manager",
      analytics: "YouTube Analytics & Growth",
      earnings: "Campaign Earnings & Payouts",
      tasks: "Autonomous Task Queue",
      logs: "System Logs & Error Inspector",
      integrations: "API Integrations & Connectors",
      settings: "Platform Settings & Governance"
    };
    return map[tab] || "ClipForge AI";
  },

  startAutoRefresh() {
    if (this.refreshInterval) clearInterval(this.refreshInterval);
    // Poll active tasks every 8 seconds
    this.refreshInterval = setInterval(() => {
      if (this.currentTab === "overview" || this.currentTab === "tasks") {
        this.loadTasks();
      }
    }, 8000);
  },

  async loadTab(tab) {
    try {
      switch (tab) {
        case "overview":
          await this.loadOverview();
          break;
        case "campaigns":
          await this.loadCampaigns();
          break;
        case "ai-selector":
          await this.loadAiSelector();
          break;
        case "opusclip":
          await this.loadOpusClipStudio();
          break;
        case "clips":
          await this.loadClipsLibrary();
          break;
        case "stickman":
          await this.loadStickmanStudio();
          break;
        case "renderer":
          await this.loadRendererQueue();
          break;
        case "publishing":
          await this.loadPublishingManager();
          break;
        case "analytics":
          await this.loadAnalyticsPage();
          break;
        case "earnings":
          await this.loadEarningsPage();
          break;
        case "tasks":
          await this.loadTasks();
          break;
        case "logs":
          await this.loadLogsPage();
          break;
        case "integrations":
          await this.loadIntegrationsPage();
          break;
        case "settings":
          await this.loadSettingsPage();
          break;
      }
    } catch (e) {
      console.error(`Error loading tab ${tab}:`, e);
    }
  },

  // 1. Overview
  async loadOverview() {
    const summary = await API.getAnalyticsSummary();
    const campaigns = await API.getCampaigns();
    const clips = await API.getClips();
    const tasks = await API.getTasks();

    const activeCampaigns = campaigns.filter(c => c.status === "active").length;
    const eligibleCampaigns = campaigns.filter(c => c.commercial_rights_granted).length;
    const pendingTasks = tasks.filter(t => t.status === "PENDING" || t.status === "RUNNING").length;
    const failedTasks = tasks.filter(t => t.status === "FAILED").length;

    document.getElementById("metric-active-campaigns").textContent = activeCampaigns;
    document.getElementById("metric-eligible-campaigns").textContent = eligibleCampaigns;
    document.getElementById("metric-clips").textContent = clips.length;
    document.getElementById("metric-published").textContent = summary.total_published_videos || 0;
    document.getElementById("metric-total-views").textContent = (summary.total_views || 0).toLocaleString();
    document.getElementById("metric-campaign-rev").textContent = `$${summary.campaign_revenue?.total_earned?.toFixed(2) || "0.00"}`;
    document.getElementById("metric-youtube-rev").textContent = `$${summary.youtube_ad_revenue?.estimated_partner_earnings?.toFixed(2) || "0.00"}`;
    document.getElementById("metric-pending-tasks").textContent = pendingTasks;
    document.getElementById("metric-failed-tasks").textContent = failedTasks;

    this.renderChart();
    this.renderRecentActivity(tasks.slice(0, 5));
  },

  renderRecentActivity(tasks) {
    const list = document.getElementById("recent-activity-list");
    if (!list) return;
    list.innerHTML = tasks.map(t => `
      <tr>
        <td><strong>#${t.id}</strong></td>
        <td>${t.task_type}</td>
        <td><span class="badge ${t.status === 'COMPLETED' ? 'badge-green' : (t.status === 'FAILED' ? 'badge-red' : 'badge-yellow')}">${t.status}</span></td>
        <td>${t.created_at ? new Date(t.created_at).toLocaleTimeString() : '-'}</td>
      </tr>
    `).join("");
  },

  renderChart() {
    const ctx = document.getElementById("analytics-chart");
    if (!ctx) return;

    API.getChartData().then(data => {
      if (this.chartInstance) this.chartInstance.destroy();
      this.chartInstance = new Chart(ctx, {
        type: "line",
        data: {
          labels: data.labels,
          datasets: [
            {
              label: "Daily Views",
              data: data.views,
              borderColor: "#38BDF8",
              backgroundColor: "rgba(56, 189, 248, 0.1)",
              fill: true,
              tension: 0.35
            },
            {
              label: "Estimated Revenue ($)",
              data: data.revenue,
              borderColor: "#10B981",
              backgroundColor: "rgba(16, 185, 129, 0.1)",
              fill: true,
              tension: 0.35,
              yAxisID: "y1"
            }
          ]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { labels: { color: "#94A3B8" } }
          },
          scales: {
            x: { grid: { color: "rgba(255, 255, 255, 0.05)" }, ticks: { color: "#94A3B8" } },
            y: { grid: { color: "rgba(255, 255, 255, 0.05)" }, ticks: { color: "#94A3B8" } },
            y1: { position: "right", grid: { drawOnChartArea: false }, ticks: { color: "#10B981" } }
          }
        }
      });
    });
  },

  // 2. Campaign Explorer
  async loadCampaigns() {
    const campaigns = await API.getCampaigns();
    const tbody = document.getElementById("campaigns-table-body");
    if (!tbody) return;

    tbody.innerHTML = campaigns.map(c => `
      <tr>
        <td><strong>${c.campaign_name}</strong><br><small style="color:var(--text-dim)">${c.external_campaign_id}</small></td>
        <td>${c.creator_name}<br><small style="color:var(--primary)">${c.creator_handle || ''}</small></td>
        <td>$${c.reward_per_1k_views.toFixed(2)}</td>
        <td>$${c.reward_per_100k_views.toFixed(2)}</td>
        <td><span class="badge ${c.commercial_rights_granted ? 'badge-green' : 'badge-red'}">${c.commercial_rights_granted ? 'VERIFIED' : 'UNAUTHORIZED'}</span></td>
        <td><span class="badge ${c.status === 'active' ? 'badge-green' : 'badge-yellow'}">${c.status}</span></td>
        <td>
          <button class="btn btn-primary" onclick="App.runAutonomousPipeline(${c.id})">Launch Pipeline</button>
          <button class="btn btn-secondary" onclick="App.showAiEvaluation(${c.id})">Evaluate</button>
        </td>
      </tr>
    `).join("");
  },

  async triggerCampaignScan() {
    const btn = document.getElementById("btn-scan-campaigns");
    if (btn) btn.textContent = "Scanning...";
    try {
      const res = await API.scanCampaigns();
      alert(`Scan complete! ${res.stats.created} new campaigns discovered, ${res.stats.updated} updated.`);
      await this.loadCampaigns();
    } catch (e) {
      alert(`Scan error: ${e.message}`);
    } finally {
      if (btn) btn.textContent = "Scan Marketplace";
    }
  },

  async runAutonomousPipeline(campaignId) {
    if (!confirm(`Launch autonomous end-to-end clipping and publishing pipeline for Campaign #${campaignId}?`)) return;
    try {
      const res = await API.runPipeline(campaignId);
      alert(`Pipeline initiated! Status: ${res.status}. Check Task Queue for real-time progress.`);
      this.switchTab("tasks");
    } catch (e) {
      alert(`Pipeline error: ${e.message}`);
    }
  },

  async showAiEvaluation(campaignId) {
    try {
      const result = await API.evaluateCampaign(campaignId);
      alert(`AI Evaluation Result:\n\nRecommendation: ${result.recommendation.toUpperCase()}\nScore: ${result.campaign_score}/100\nReason: ${result.reason}`);
    } catch (e) {
      alert(`Evaluation error: ${e.message}`);
    }
  },

  // 3. AI Campaign Selector
  async loadAiSelector() {
    const campaigns = await API.getCampaigns();
    const container = document.getElementById("ai-selector-list");
    if (!container) return;

    container.innerHTML = campaigns.map(c => `
      <div class="metric-card" style="margin-bottom:16px;">
        <div style="display:flex; justify-content:space-between; align-items:flex-start;">
          <div>
            <h3 style="font-size:16px; font-weight:700;">${c.campaign_name}</h3>
            <p style="color:var(--text-muted); font-size:13px; margin:4px 0;">Creator: ${c.creator_name} | Platform: ${c.source_platform}</p>
          </div>
          <span class="badge ${c.commercial_rights_granted ? 'badge-green' : 'badge-red'}">
            ${c.commercial_rights_granted ? 'COMMERCIAL RIGHTS GRANTED' : 'RIGHTS RESTRICTED'}
          </span>
        </div>
        <div style="margin:14px 0; font-size:13px; color:var(--text-muted);">
          <strong>Reward:</strong> $${c.reward_per_1k_views}/1K views &nbsp;|&nbsp; <strong>Deadline:</strong> ${c.deadline ? new Date(c.deadline).toLocaleDateString() : 'Rolling'}
          <br><strong>Requirements:</strong> ${c.minimum_requirements || 'None specified'}
        </div>
        <button class="btn btn-primary" onclick="App.runAutonomousPipeline(${c.id})">Select & Run Pipeline</button>
      </div>
    `).join("");
  },

  // 4. OpusClip Studio
  async loadOpusClipStudio() {
    const projects = await API.getProjects();
    const tbody = document.getElementById("opusclip-projects-body");
    if (!tbody) return;

    tbody.innerHTML = projects.map(p => `
      <tr>
        <td><strong>#${p.id}</strong></td>
        <td>${p.campaign_name || 'Generic'}</td>
        <td>${p.external_project_id}</td>
        <td><span class="badge ${p.status === 'completed' ? 'badge-green' : 'badge-yellow'}">${p.status}</span></td>
        <td>${p.clips_count}</td>
        <td>${p.created_at ? new Date(p.created_at).toLocaleDateString() : '-'}</td>
      </tr>
    `).join("");
  },

  // 5. Clip Library
  async loadClipsLibrary() {
    const clips = await API.getClips();
    const tbody = document.getElementById("clips-table-body");
    if (!tbody) return;

    tbody.innerHTML = clips.map(c => `
      <tr>
        <td><strong>${c.title || 'Untitled Highlight'}</strong></td>
        <td>${c.duration.toFixed(1)}s</td>
        <td><span style="font-weight:700; color:var(--primary);">${c.virality_score}</span>/100</td>
        <td><span class="badge ${c.status === 'rendered' ? 'badge-green' : 'badge-yellow'}">${c.status}</span></td>
        <td>
          <button class="btn btn-secondary" onclick="App.triggerSingleRender(${c.id})">Render 9:16</button>
        </td>
      </tr>
    `).join("");
  },

  async triggerSingleRender(clipId) {
    if (!confirm(`Render 1080x1920 vertical video with Stickman & Voiceover for Clip #${clipId}?`)) return;
    try {
      const res = await API.triggerRender(clipId);
      if (res.success) {
        alert("Video rendered successfully! Check Video Renderer tab.");
        this.switchTab("renderer");
      } else {
        alert(`Render failed: ${res.error_message}`);
      }
    } catch (e) {
      alert(`Render error: ${e.message}`);
    }
  },

  // 6. Stickman Studio
  async loadStickmanStudio() {
    const statesData = await API.getStickmanStates();
    const grid = document.getElementById("stickman-gallery-grid");
    if (!grid) return;

    grid.innerHTML = statesData.states.map(s => `
      <div class="stickman-card">
        <img src="/api/stickman/asset/${s}?format=png" alt="${s}">
        <h4>${s}</h4>
        <small style="color:var(--text-dim)">Trigger: ${s}</small>
      </div>
    `).join("");
  },

  // 7. Video Renderer
  async loadRendererQueue() {
    const videos = await API.getRenderedVideos();
    const tbody = document.getElementById("rendered-videos-body");
    if (!tbody) return;

    tbody.innerHTML = videos.map(v => `
      <tr>
        <td><strong>#${v.id}</strong></td>
        <td>${v.clip_title}</td>
        <td>${v.aspect_ratio} (${v.resolution})</td>
        <td>${v.duration_seconds.toFixed(1)}s</td>
        <td><span class="badge ${v.monetization_status === 'GREEN' ? 'badge-green' : (v.monetization_status === 'RED' ? 'badge-red' : 'badge-yellow')}">${v.monetization_status}</span></td>
        <td>
          <button class="btn btn-secondary" onclick="App.playVideo(${v.id})">Play Preview</button>
          ${v.monetization_status === 'GREEN' ? `<button class="btn btn-primary" onclick="App.publishVideo(${v.id})">Publish YouTube</button>` : ''}
        </td>
      </tr>
    `).join("");
  },

  playVideo(videoId) {
    const modal = document.getElementById("video-modal");
    const player = document.getElementById("modal-video-player");
    if (modal && player) {
      player.src = `/api/rendering/file/${videoId}`;
      modal.classList.add("active");
    }
  },

  closeVideoModal() {
    const modal = document.getElementById("video-modal");
    const player = document.getElementById("modal-video-player");
    if (modal && player) {
      player.pause();
      player.src = "";
      modal.classList.remove("active");
    }
  },

  async publishVideo(finalVideoId) {
    if (!confirm(`Publish Final Video #${finalVideoId} to YouTube?`)) return;
    try {
      const res = await API.publishVideo(finalVideoId);
      if (res.status === "published" || res.status === "scheduled") {
        alert(`Published successfully! URL: ${res.view_url}`);
        this.switchTab("publishing");
      } else {
        alert(`Publishing notice: ${res.error_message || res.status}`);
      }
    } catch (e) {
      alert(`Publishing error: ${e.message}`);
    }
  },

  // 8. Publishing Manager
  async loadPublishingManager() {
    const status = await API.getPublisherStatus();
    const queue = await API.getPublishingQueue();

    const quotaElem = document.getElementById("publishing-quota-meter");
    if (quotaElem) {
      quotaElem.textContent = `${status.daily_uploads_count} / ${status.daily_limit} uploads today`;
    }

    const tbody = document.getElementById("publishing-queue-body");
    if (!tbody) return;

    tbody.innerHTML = queue.map(q => `
      <tr>
        <td><strong>#${q.id}</strong></td>
        <td>${q.title}</td>
        <td><span class="badge ${q.upload_status === 'published' ? 'badge-green' : 'badge-yellow'}">${q.upload_status}</span></td>
        <td>${q.published_at ? new Date(q.published_at).toLocaleString() : (q.scheduled_at || '-')}</td>
        <td>
          ${q.view_url ? `<a href="${q.view_url}" target="_blank" class="btn btn-secondary" style="padding:4px 8px;">View on YouTube</a>` : (q.error_message || '-')}
        </td>
      </tr>
    `).join("");
  },

  async connectGoogleOAuth() {
    const res = await API.getOAuthUrl();
    if (res.configured && res.auth_url) {
      window.open(res.auth_url, "_blank");
    } else {
      alert(res.message);
    }
  },

  // 9. YouTube Analytics
  async loadAnalyticsPage() {
    const summary = await API.getAnalyticsSummary();
    const totalViews = document.getElementById("analytics-total-views");
    const totalRevenue = document.getElementById("analytics-total-rev");
    if (totalViews) totalViews.textContent = (summary.total_views || 0).toLocaleString();
    if (totalRevenue) totalRevenue.textContent = `$${(summary.total_combined_revenue || 0).toFixed(2)}`;
    this.renderChart();
  },

  // 10. Earnings
  async loadEarningsPage() {
    const earnings = await API.getEarnings();
    const tbody = document.getElementById("earnings-table-body");
    if (!tbody) return;

    tbody.innerHTML = earnings.map(e => `
      <tr>
        <td><strong>${e.campaign_name}</strong></td>
        <td>${e.total_views.toLocaleString()}</td>
        <td>${e.qualified_views.toLocaleString()}</td>
        <td>$${e.reward_rate.toFixed(2)}/1K</td>
        <td>$${e.pending_amount.toFixed(2)}</td>
        <td><strong style="color:var(--success)">$${e.approved_amount.toFixed(2)}</strong></td>
        <td><span class="badge ${e.status === 'paid' ? 'badge-green' : 'badge-yellow'}">${e.status}</span></td>
      </tr>
    `).join("");
  },

  // 11. Task Queue
  async loadTasks() {
    const tasks = await API.getTasks();
    const tbody = document.getElementById("tasks-table-body");
    if (!tbody) return;

    tbody.innerHTML = tasks.map(t => `
      <tr>
        <td><strong>#${t.id}</strong></td>
        <td>${t.task_type}</td>
        <td><span class="badge ${t.status === 'COMPLETED' ? 'badge-green' : (t.status === 'FAILED' ? 'badge-red' : 'badge-yellow')}">${t.status}</span></td>
        <td>${t.retry_count}/${t.max_retries}</td>
        <td>${t.created_at ? new Date(t.created_at).toLocaleTimeString() : '-'}</td>
        <td><button class="btn btn-secondary" onclick="App.showTaskLogs(${t.id})">View Logs</button></td>
      </tr>
    `).join("");
  },

  async showTaskLogs(taskId) {
    const logs = await API.getTaskLogs(taskId);
    const content = logs.map(l => `[${l.timestamp ? new Date(l.timestamp).toLocaleTimeString() : ''}] [${l.log_level}]: ${l.message}`).join("\n");
    alert(`Task #${taskId} Execution Logs:\n\n${content || "No detailed logs recorded."}`);
  },

  // 12. Logs & Errors
  async loadLogsPage() {
    const logData = await API.getLogs();
    const term = document.getElementById("logs-terminal-view");
    if (!term) return;

    term.innerHTML = logData.logs.map(line => {
      let cls = "log-entry";
      if (line.includes("[ERROR]")) cls += " error";
      else if (line.includes("[WARNING]")) cls += " warning";
      return `<div class="${cls}">${line}</div>`;
    }).join("");
    term.scrollTop = term.scrollHeight;
  },

  // 13. Integrations
  async loadIntegrationsPage() {
    const settingsData = await API.getSettings();
    const grid = document.getElementById("integrations-cards-grid");
    if (!grid) return;

    grid.innerHTML = settingsData.integrations.map(i => `
      <div class="metric-card">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
          <h3 style="font-size:16px; font-weight:700; text-transform:capitalize;">${i.provider}</h3>
          <span class="badge ${i.is_configured ? 'badge-green' : 'badge-yellow'}">${i.auth_status}</span>
        </div>
        <p style="font-size:13px; color:var(--text-muted); margin-bottom:14px;">Key: ${i.masked_key}</p>
        <button class="btn btn-secondary" onclick="App.testIntegration('${i.provider}')">Test Connection</button>
      </div>
    `).join("");
  },

  async testIntegration(provider) {
    try {
      const res = await API.testConnection(provider);
      alert(`Integration: ${provider}\nStatus: ${res.status.toUpperCase()}\nDetails: ${res.error_message || "Connection operational."}`);
      this.loadIntegrationsPage();
    } catch (e) {
      alert(`Test error: ${e.message}`);
    }
  },

  // 14. Settings
  async loadSettingsPage() {
    const data = await API.getSettings();
    const s = data.settings;
    if (s.daily_publish_limit) document.getElementById("setting-daily-limit").value = s.daily_publish_limit.value;
    if (s.default_voice) document.getElementById("setting-default-voice").value = s.default_voice.value;
    if (s.video_aspect_ratio) document.getElementById("setting-aspect-ratio").value = s.video_aspect_ratio.value;
  },

  async saveGeneralSettings() {
    const limit = document.getElementById("setting-daily-limit").value;
    const voice = document.getElementById("setting-default-voice").value;
    const aspect = document.getElementById("setting-aspect-ratio").value;

    await API.updateSetting("daily_publish_limit", limit);
    await API.updateSetting("default_voice", voice);
    await API.updateSetting("video_aspect_ratio", aspect);
    alert("Settings saved successfully.");
  },

  async saveApiCredentials() {
    const geminiKey = document.getElementById("input-gemini-key").value;
    const opusKey = document.getElementById("input-opusclip-key").value;

    if (geminiKey) await API.updateCredential("gemini", geminiKey);
    if (opusKey) await API.updateCredential("opusclip", opusKey);
    alert("API credentials updated.");
    this.loadIntegrationsPage();
  }
};

window.addEventListener("DOMContentLoaded", () => {
  App.init();
});
