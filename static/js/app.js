/* SmartTemp dashboard controller.
 * Vanilla JS: SSE first, polling fallback, canvas chart, no build step.
 */
(() => {
  "use strict";

  const TARGET_MIN = 5;
  const TARGET_MAX = 40;
  const COLORS = {
    mint: "#4de2c5",
    blue: "#5ba8ff",
    amber: "#ffc46b",
    grid: "rgba(148, 178, 214, 0.10)",
    label: "#5d748f",
    text: "#c6d6e8",
  };

  const state = {
    snapshot: null,
    hours: 1,
    metric: "temperature",
    draft: 24,
    dirty: false,
    applying: false,
    stream: null,
    failures: 0,
    pollTimer: null,
    reconnectTimer: null,
    hoverIndex: null,
    chartGeom: null,
    toastTimer: null,
  };

  const $ = (id) => document.getElementById(id);

  document.addEventListener("DOMContentLoaded", init);

  function init() {
    bindEvents();
    renderDraft();
    updateClock();
    window.setInterval(updateClock, 1000);
    drawChart();
    loadSnapshot()
      .then(connectStream)
      .catch((error) => {
        setLive(false, "连接失败");
        toast(`无法连接服务：${error.message}`, true);
        startPolling();
      });
  }

  // ------------------------------------------------------------- data layer
  async function api(url, options = {}) {
    const response = await fetch(url, {
      headers: { Accept: "application/json", ...(options.headers || {}) },
      ...options,
    });
    let payload = null;
    try {
      payload = await response.json();
    } catch (_) {
      payload = null;
    }
    if (!response.ok) {
      const message = payload && payload.error ? payload.error.message : `请求失败（HTTP ${response.status}）`;
      throw new Error(message);
    }
    return payload;
  }

  async function loadSnapshot() {
    const snapshot = await api(`/api/snapshot?hours=${state.hours}`);
    applySnapshot(snapshot);
    return snapshot;
  }

  function connectStream() {
    if (!("EventSource" in window)) {
      startPolling();
      return;
    }
    closeStream();
    const stream = new EventSource(`/api/stream?hours=${state.hours}`);
    state.stream = stream;

    stream.onopen = () => {
      state.failures = 0;
      stopPolling();
      setLive(true);
    };

    stream.onmessage = (event) => {
      if (!event.data) return;
      try {
        const payload = JSON.parse(event.data);
        if (payload && payload.message && payload.error) {
          throw new Error(payload.message);
        }
        applySnapshot(payload);
        state.failures = 0;
        setLive(true);
        stopPolling();
      } catch (error) {
        console.warn("SSE payload ignored:", error);
      }
    };

    stream.onerror = () => {
      setLive(false, "重连中");
      state.failures += 1;
      if (state.failures >= 3) {
        closeStream();
        startPolling();
        scheduleReconnect();
      }
    };
  }

  function closeStream() {
    if (state.stream) {
      state.stream.close();
      state.stream = null;
    }
  }

  function scheduleReconnect() {
    if (state.reconnectTimer) return;
    state.reconnectTimer = window.setTimeout(() => {
      state.reconnectTimer = null;
      if (!state.stream) connectStream();
    }, 30000);
  }

  function startPolling() {
    if (state.pollTimer) return;
    setLive(false, "轮询");
    state.pollTimer = window.setInterval(async () => {
      try {
        await loadSnapshot();
        setLive(false, "轮询");
      } catch (_) {
        setLive(false, "离线");
      }
    }, 5000);
  }

  function stopPolling() {
    if (state.pollTimer) {
      window.clearInterval(state.pollTimer);
      state.pollTimer = null;
    }
  }

  function setLive(online, label) {
    const flag = $("live-flag");
    const text = $("live-text");
    flag.classList.toggle("is-offline", !online);
    if (online) {
      text.textContent = "实时";
    } else {
      text.textContent = label || "重连中";
    }
  }

  // --------------------------------------------------------------- rendering
  function applySnapshot(snapshot) {
    if (!snapshot || !snapshot.target || !snapshot.system) return;
    state.snapshot = snapshot;

    if (!state.dirty) {
      state.draft = clampTarget(Number(snapshot.target.value));
      renderDraft();
    }

    renderCurrent(snapshot);
    renderControl(snapshot);
    renderStats(snapshot);
    renderChart(snapshot);
    renderEvents(snapshot);
    renderSystem(snapshot);
  }

  function renderCurrent(snapshot) {
    const current = snapshot.current;
    const target = Number(snapshot.target.value);
    if (!current) {
      $("current-temp").textContent = "--";
      $("current-humidity").textContent = "--";
      $("temp-caption").textContent = "等待传感器数据";
      $("updated").textContent = "暂无数据";
      $("source").textContent = "--";
      $("comfort").textContent = "--";
      $("humidity-fill").style.width = "0%";
      $("gauge-progress").setAttribute("stroke-dasharray", "0.1 100");
      $("gauge-target").setAttribute("transform", `rotate(${gaugeAngle(target)})`);
      return;
    }

    const temperature = Number(current.temperature);
    const humidity = Number(current.humidity);
    const percent = clamp((temperature / 40) * 100, 0, 100);
    const delta = temperature - target;

    $("current-temp").textContent = temperature.toFixed(1);
    $("current-humidity").textContent = Math.round(humidity);
    $("comfort").textContent = comfortLabel(temperature, humidity);
    $("temp-caption").textContent = `目标 ${target.toFixed(1)}°C · 偏差 ${delta >= 0 ? "+" : ""}${delta.toFixed(1)}°C`;
    $("updated").textContent = timeAgo(Number(current.ts));
    $("source").textContent = sourceLabel(current.source);
    $("humidity-fill").style.width = `${clamp(humidity, 0, 100)}%`;
    $("gauge-progress").setAttribute(
      "stroke-dasharray",
      `${Math.max(0.4, percent * 0.75)} 100`
    );
    $("gauge-target").setAttribute("transform", `rotate(${gaugeAngle(target)})`);
  }

  function renderControl(snapshot) {
    const control = snapshot.control || {};
    const trend = snapshot.trend || {};
    const action = control.action || "unknown";
    const badge = $("hvac-badge");

    badge.className = `hvac-badge is-${action}`;
    $("hvac-label").textContent = control.label || "未知";
    $("control-note").textContent = control.reason || "正在读取温控状态…";

    $("trend-label").textContent = trend.label || "--";
    $("trend-eta").textContent = trend.eta_text || "正在积累数据";

    drawSparkline(snapshot.history ? snapshot.history.points : []);
  }

  function renderStats(snapshot) {
    const stats = snapshot.stats || {};
    $("avg-temp").textContent = formatTemp(stats.avg_temperature);
    $("min-temp").textContent = formatTemp(stats.min_temperature);
    $("max-temp").textContent = formatTemp(stats.max_temperature);
    $("sample-count").textContent = Number(stats.samples || 0).toLocaleString("zh-CN");
  }

  function renderSystem(snapshot) {
    const system = snapshot.system || {};
    const device = snapshot.device || {};
    const demo = Boolean(system.demo);

    const modeBadge = $("mode-badge");
    modeBadge.textContent = demo ? "演示模式" : "实时运行";
    modeBadge.classList.toggle("is-live", !demo);

    const devicePill = $("device-pill");
    devicePill.classList.toggle("is-online", Boolean(device.online));
    devicePill.classList.toggle("is-offline", !device.online && Boolean(snapshot.current));
    $("device-text").textContent = device.online
      ? "设备在线"
      : snapshot.current
        ? "设备离线"
        : "等待数据";

    setNode("node-device", device.online ? "online" : snapshot.current ? "offline" : "idle",
      device.online ? "在线" : snapshot.current ? "离线" : "等待");
    if (demo) {
      setNode("node-broker", "demo", "SIM");
    } else if (system.mqtt_connected) {
      setNode("node-broker", "online", "已连接");
    } else if (system.mqtt_enabled) {
      setNode("node-broker", "offline", "未连接");
    } else {
      setNode("node-broker", "demo", "HTTP");
    }
    setNode("node-server", "online", "运行中");
    setNode("node-db", system.db_ok ? "online" : "offline", system.db_ok ? "正常" : "异常");

    $("health-mode").textContent = demo
      ? "DEMO · 模拟设备"
      : system.mqtt_enabled
        ? system.mqtt_connected
          ? "LIVE · MQTT"
          : "LIVE · MQTT 重连中"
        : "LIVE · HTTP";
    if (!system.mqtt_enabled) {
      $("health-mqtt").textContent = "未启用";
    } else {
      $("health-mqtt").textContent = system.mqtt_connected
        ? system.mqtt_broker || "已连接"
        : "连接中 / 已断开";
    }
    $("health-uptime").textContent = formatDuration(system.uptime_seconds);
    $("health-version").textContent = `v${system.version || "--"}`;
    $("topic-prefix").textContent = system.topic_prefix || "sc104/0000";
    $("foot-mode").textContent = demo ? "DEMO 演示数据" : "LIVE 实时数据";
  }

  function setNode(id, status, text) {
    const node = $(id);
    if (!node) return;
    node.classList.remove("is-online", "is-offline", "is-demo", "is-idle");
    node.classList.add(`is-${status}`);
    const statusEl = node.querySelector(".node-status");
    if (statusEl) {
      const dot = document.createElement("i");
      statusEl.replaceChildren(dot, document.createTextNode(text));
    }
  }

  function renderEvents(snapshot) {
    const list = $("event-list");
    const events = Array.isArray(snapshot.events) ? snapshot.events : [];
    $("event-count").textContent = `${events.length} 条`;
    list.replaceChildren();

    if (!events.length) {
      const empty = document.createElement("p");
      empty.className = "empty-state";
      empty.textContent = "暂无事件";
      list.appendChild(empty);
      return;
    }

    events.forEach((event) => {
      const item = document.createElement("div");
      item.className = "event-item";

      const dot = document.createElement("span");
      dot.className = `event-dot ${event.level || "info"}`;

      const copy = document.createElement("div");
      const message = document.createElement("p");
      message.className = "event-message";
      message.textContent = event.message || "未命名事件";
      const code = document.createElement("span");
      code.className = "event-code";
      code.textContent = event.code || "";
      copy.append(message, code);

      const time = document.createElement("time");
      time.className = "event-time";
      time.textContent = timeAgo(Number(event.ts));
      time.title = formatDateTime(Number(event.ts));

      item.append(dot, copy, time);
      list.appendChild(item);
    });
  }

  function renderDraft() {
    const value = clampTarget(state.draft);
    state.draft = value;
    $("target-value").textContent = value.toFixed(1);
    $("target-range").value = String(value);
    $("target-range").style.setProperty("--fill", `${((value - TARGET_MIN) / (TARGET_MAX - TARGET_MIN)) * 100}%`);

    document.querySelectorAll("[data-target]").forEach((button) => {
      button.classList.toggle("is-active", Number(button.dataset.target) === value);
    });
    $("apply-target").classList.toggle("is-dirty", state.dirty);
    $("apply-label").textContent = state.dirty ? "应用更改" : "应用设定";
  }

  function drawSparkline(points) {
    const line = $("trend-line");
    if (!Array.isArray(points) || points.length < 2) {
      line.setAttribute("points", "");
      return;
    }
    const values = points.slice(-40).map((point) => Number(point.temperature));
    const min = Math.min(...values);
    const max = Math.max(...values);
    const span = Math.max(0.8, max - min);
    const coords = values.map((value, index) => {
      const x = 4 + (index / (values.length - 1)) * 112;
      const y = 42 - ((value - min) / span) * 36;
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    });
    line.setAttribute("points", coords.join(" "));
  }

  // ------------------------------------------------------------------- chart
  function renderChart(snapshot) {
    const history = snapshot.history || {};
    const points = Array.isArray(history.points) ? history.points : [];
    const metricLabel = state.metric === "temperature" ? "温度" : "湿度";
    $("chart-caption").textContent = `过去 ${history.hours || state.hours} 小时${metricLabel}变化 · ${points.length} 个采样点`;

    const latest = points.length ? points[points.length - 1] : null;
    $("chart-latest").textContent = latest
      ? state.metric === "temperature"
        ? `最新 ${Number(latest.temperature).toFixed(1)} °C`
        : `最新 ${Number(latest.humidity).toFixed(0)} %`
      : "暂无数据";

    $("csv-link").href = `/api/readings.csv?hours=${state.hours}`;
    drawChart();
  }

  function drawChart() {
    const canvas = $("chart");
    const wrap = $("chart-wrap");
    if (!canvas || !wrap) return;

    const width = Math.floor(wrap.clientWidth);
    const height = Math.floor(wrap.clientHeight);
    if (width <= 0 || height <= 0) return;

    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.floor(width * dpr);
    canvas.height = Math.floor(height * dpr);
    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, width, height);

    const snapshot = state.snapshot;
    const points = snapshot && snapshot.history ? snapshot.history.points || [] : [];
    const target = snapshot ? Number(snapshot.target.value) : 24;
    const now = snapshot ? Number(snapshot.now) : Date.now() / 1000;
    const hours = state.hours;

    const pad = { left: 42, right: 14, top: 14, bottom: 26 };
    const plotW = width - pad.left - pad.right;
    const plotH = height - pad.top - pad.bottom;

    ctx.font = '10px "Cascadia Code", Consolas, monospace';
    ctx.textBaseline = "middle";

    if (!points.length) {
      ctx.fillStyle = COLORS.label;
      ctx.textAlign = "center";
      ctx.font = '12px "Segoe UI", "Microsoft YaHei", sans-serif';
      ctx.fillText("正在等待第一批数据…", width / 2, height / 2);
      state.chartGeom = null;
      return;
    }

    const metric = state.metric;
    const values = points
      .map((point) => Number(metric === "temperature" ? point.temperature : point.humidity))
      .filter((value) => Number.isFinite(value));
    if (!values.length) return;

    let yMin;
    let yMax;
    if (metric === "temperature") {
      yMin = Math.min(...values, target);
      yMax = Math.max(...values, target);
      const padding = Math.max(0.8, (yMax - yMin) * 0.24);
      yMin -= padding;
      yMax += padding;
      if (yMax - yMin < 4) {
        const middle = (yMax + yMin) / 2;
        yMin = middle - 2;
        yMax = middle + 2;
      }
    } else {
      yMin = Math.max(0, Math.min(...values) - 6);
      yMax = Math.min(100, Math.max(...values) + 6);
      if (yMax - yMin < 15) {
        const middle = (yMax + yMin) / 2;
        yMin = Math.max(0, middle - 7.5);
        yMax = Math.min(100, middle + 7.5);
      }
    }

    const xMin = now - hours * 3600;
    const xMax = now;
    const xScale = (ts) => pad.left + ((Number(ts) - xMin) / Math.max(1, xMax - xMin)) * plotW;
    const yScale = (value) => pad.top + (1 - (Number(value) - yMin) / Math.max(0.01, yMax - yMin)) * plotH;

    // Horizontal grid + y labels.
    ctx.textAlign = "right";
    for (let i = 0; i <= 4; i += 1) {
      const value = yMin + ((yMax - yMin) * i) / 4;
      const y = yScale(value);
      ctx.beginPath();
      ctx.strokeStyle = COLORS.grid;
      ctx.lineWidth = 1;
      ctx.moveTo(pad.left, y + 0.5);
      ctx.lineTo(width - pad.right, y + 0.5);
      ctx.stroke();
      ctx.fillStyle = COLORS.label;
      const label = metric === "temperature" ? `${value.toFixed(0)}°` : `${value.toFixed(0)}%`;
      ctx.fillText(label, pad.left - 9, y);
    }

    // Vertical grid + time labels.
    ctx.textAlign = "center";
    const tickCount = width < 640 ? 4 : 6;
    for (let i = 0; i <= tickCount; i += 1) {
      const ratio = i / tickCount;
      const x = pad.left + ratio * plotW;
      const ts = xMin + ratio * (xMax - xMin);
      ctx.beginPath();
      ctx.strokeStyle = "rgba(148, 178, 214, 0.055)";
      ctx.moveTo(x + 0.5, pad.top);
      ctx.lineTo(x + 0.5, pad.top + plotH);
      ctx.stroke();
      ctx.fillStyle = COLORS.label;
      const date = new Date(ts * 1000);
      const hh = String(date.getHours()).padStart(2, "0");
      const mm = String(date.getMinutes()).padStart(2, "0");
      const label = hours >= 6 && i === 0 ? `${date.getMonth() + 1}/${date.getDate()} ${hh}:${mm}` : `${hh}:${mm}`;
      ctx.fillText(label, x, height - 12);
    }

    // Target line (temperature only).
    if (metric === "temperature") {
      const targetY = yScale(target);
      ctx.save();
      ctx.setLineDash([5, 5]);
      ctx.strokeStyle = "rgba(255, 196, 107, 0.58)";
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(pad.left, targetY);
      ctx.lineTo(width - pad.right, targetY);
      ctx.stroke();
      ctx.restore();
      ctx.textAlign = "right";
      ctx.fillStyle = COLORS.amber;
      ctx.font = '9px "Cascadia Code", Consolas, monospace';
      ctx.fillText(`目标 ${target.toFixed(1)}°`, width - pad.right, targetY - 8);
    }

    const positions = [];
    points.forEach((point) => {
      const value = Number(metric === "temperature" ? point.temperature : point.humidity);
      if (!Number.isFinite(value)) return;
      positions.push({ x: xScale(point.ts), y: yScale(value), point, value });
    });

    if (!positions.length) return;

    const color = metric === "temperature" ? COLORS.mint : COLORS.blue;

    // Area fill.
    const gradient = ctx.createLinearGradient(0, pad.top, 0, pad.top + plotH);
    gradient.addColorStop(0, metric === "temperature" ? "rgba(77, 226, 197, 0.22)" : "rgba(91, 168, 255, 0.22)");
    gradient.addColorStop(1, "rgba(77, 226, 197, 0)");
    ctx.beginPath();
    ctx.moveTo(positions[0].x, pad.top + plotH);
    positions.forEach((position) => ctx.lineTo(position.x, position.y));
    ctx.lineTo(positions[positions.length - 1].x, pad.top + plotH);
    ctx.closePath();
    ctx.fillStyle = gradient;
    ctx.fill();

    // Line glow + stroke.
    ctx.save();
    ctx.beginPath();
    positions.forEach((position, index) => {
      if (index === 0) ctx.moveTo(position.x, position.y);
      else ctx.lineTo(position.x, position.y);
    });
    ctx.strokeStyle = color;
    ctx.lineWidth = 2.2;
    ctx.lineJoin = "round";
    ctx.lineCap = "round";
    ctx.shadowColor = color;
    ctx.shadowBlur = 10;
    ctx.stroke();
    ctx.restore();

    // Last point marker.
    const last = positions[positions.length - 1];
    ctx.beginPath();
    ctx.fillStyle = "rgba(77, 226, 197, 0.14)";
    ctx.arc(last.x, last.y, 7, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.fillStyle = color;
    ctx.arc(last.x, last.y, 3, 0, Math.PI * 2);
    ctx.fill();

    state.chartGeom = {
      positions,
      width,
      height,
      target,
      metric,
    };

    if (state.hoverIndex !== null && positions[state.hoverIndex]) {
      drawHover(ctx, positions[state.hoverIndex]);
    }
  }

  function drawHover(ctx, position) {
    ctx.save();
    ctx.setLineDash([2, 3]);
    ctx.strokeStyle = "rgba(198, 214, 232, 0.35)";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(position.x, 14);
    ctx.lineTo(position.x, state.chartGeom ? state.chartGeom.height - 26 : 0);
    ctx.stroke();
    ctx.restore();

    ctx.beginPath();
    ctx.fillStyle = "#08101c";
    ctx.strokeStyle = state.metric === "temperature" ? COLORS.mint : COLORS.blue;
    ctx.lineWidth = 2;
    ctx.arc(position.x, position.y, 4.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
  }

  function updateTooltip(mouseX) {
    const geom = state.chartGeom;
    const tooltip = $("chart-tooltip");
    if (!geom || !geom.positions.length) {
      tooltip.hidden = true;
      return;
    }

    let nearest = -1;
    let distance = Infinity;
    geom.positions.forEach((position, index) => {
      const delta = Math.abs(position.x - mouseX);
      if (delta < distance) {
        distance = delta;
        nearest = index;
      }
    });

    if (nearest < 0 || distance > 26) {
      state.hoverIndex = null;
      tooltip.hidden = true;
      drawChart();
      return;
    }

    state.hoverIndex = nearest;
    const position = geom.positions[nearest];
    const point = position.point;
    const date = new Date(Number(point.ts) * 1000);
    const time = date.toLocaleTimeString("zh-CN", { hour: "2-digit", minute: "2-digit", hour12: false });
    tooltip.innerHTML =
      `<strong>${time}</strong>` +
      `<div class="tt-row"><span>温度</span><span class="tt-temp">${Number(point.temperature).toFixed(1)} °C</span></div>` +
      `<div class="tt-row"><span>湿度</span><span class="tt-hum">${Number(point.humidity).toFixed(0)} %</span></div>`;
    tooltip.hidden = false;

    const tooltipWidth = tooltip.offsetWidth || 132;
    const left = clamp(position.x + 13, 8, geom.width - tooltipWidth - 8);
    const top = clamp(position.y - 18, 6, geom.height - 78);
    tooltip.style.left = `${left}px`;
    tooltip.style.top = `${top}px`;

    drawChart();
  }

  // ---------------------------------------------------------------- controls
  function bindEvents() {
    $("temp-down").addEventListener("click", () => setDraft(state.draft - 0.5));
    $("temp-up").addEventListener("click", () => setDraft(state.draft + 0.5));

    $("target-range").addEventListener("input", (event) => {
      setDraft(Number(event.target.value));
    });

    document.querySelectorAll("[data-target]").forEach((button) => {
      button.addEventListener("click", () => setDraft(Number(button.dataset.target)));
    });

    $("apply-target").addEventListener("click", applyTarget);

    document.querySelectorAll("#range-tabs button").forEach((button) => {
      button.addEventListener("click", async () => {
        const hours = Number(button.dataset.hours);
        if (hours === state.hours) return;
        state.hours = hours;
        setActive("#range-tabs", button);
        state.hoverIndex = null;
        $("chart-tooltip").hidden = true;
        try {
          await loadSnapshot();
          connectStream();
        } catch (error) {
          toast(`切换范围失败：${error.message}`, true);
        }
      });
    });

    document.querySelectorAll("#metric-tabs button").forEach((button) => {
      button.addEventListener("click", () => {
        if (button.dataset.metric === state.metric) return;
        state.metric = button.dataset.metric;
        setActive("#metric-tabs", button);
        state.hoverIndex = null;
        $("chart-tooltip").hidden = true;
        renderChart(state.snapshot || { history: { points: [] } });
      });
    });

    const canvas = $("chart");
    canvas.addEventListener("mousemove", (event) => {
      const rect = canvas.getBoundingClientRect();
      updateTooltip(event.clientX - rect.left);
    });
    canvas.addEventListener("mouseleave", () => {
      state.hoverIndex = null;
      $("chart-tooltip").hidden = true;
      drawChart();
    });

    if ("ResizeObserver" in window) {
      new ResizeObserver(() => drawChart()).observe($("chart-wrap"));
    } else {
      window.addEventListener("resize", drawChart);
    }
  }

  async function applyTarget() {
    if (state.applying) return;
    state.applying = true;
    const button = $("apply-target");
    const label = $("apply-label");
    button.disabled = true;
    label.textContent = "正在下发…";

    try {
      const result = await api("/api/target", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ target_temperature: state.draft }),
      });
      state.dirty = false;
      if (result.snapshot) applySnapshot(result.snapshot);
      renderDraft();
      const suffix = result.published ? "命令已下发至设备" : "目标已保存，设备将在下一周期同步";
      toast(`目标温度 ${Number(result.target).toFixed(1)}°C 已生效 · ${suffix}`);
    } catch (error) {
      toast(`设置失败：${error.message}`, true);
    } finally {
      state.applying = false;
      button.disabled = false;
      label.textContent = state.dirty ? "应用更改" : "应用设定";
    }
  }

  function setDraft(value) {
    state.draft = clampTarget(value);
    state.dirty = true;
    renderDraft();
  }

  function setActive(selector, activeButton) {
    document.querySelectorAll(`${selector} button`).forEach((button) => {
      button.classList.toggle("is-active", button === activeButton);
    });
  }

  // ------------------------------------------------------------------ helpers
  function clamp(value, min, max) {
    return Math.min(max, Math.max(min, value));
  }

  function clampTarget(value) {
    if (!Number.isFinite(value)) return 24;
    return clamp(Math.round(value * 2) / 2, TARGET_MIN, TARGET_MAX);
  }

  function gaugeAngle(target) {
    const percent = clamp((Number(target) / 40) * 100, 0, 100);
    return 225 + percent * 2.7;
  }

  function formatTemp(value) {
    return value === null || value === undefined ? "--" : `${Number(value).toFixed(1)}°`;
  }

  function comfortLabel(temperature, humidity) {
    if (temperature < 18) return "偏冷";
    if (temperature > 28) return "偏热";
    if (humidity < 35) return "偏干";
    if (humidity > 76) return "偏潮";
    if (temperature >= 20 && temperature <= 26 && humidity >= 40 && humidity <= 70) return "舒适";
    return "一般";
  }

  function sourceLabel(source) {
    return {
      mqtt: "MQTT 设备",
      http: "HTTP 上报",
      demo: "演示模拟",
    }[source] || source || "--";
  }

  function timeAgo(ts) {
    if (!Number.isFinite(ts)) return "--";
    const seconds = Math.max(0, Math.floor(Date.now() / 1000 - ts));
    if (seconds < 5) return "刚刚";
    if (seconds < 60) return `${seconds} 秒前`;
    if (seconds < 3600) return `${Math.floor(seconds / 60)} 分钟前`;
    if (seconds < 86400) return `${Math.floor(seconds / 3600)} 小时前`;
    return `${Math.floor(seconds / 86400)} 天前`;
  }

  function formatDateTime(ts) {
    if (!Number.isFinite(ts)) return "";
    return new Date(ts * 1000).toLocaleString("zh-CN", {
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
      hour12: false,
    });
  }

  function formatDuration(seconds) {
    const total = Math.max(0, Math.floor(Number(seconds) || 0));
    const days = Math.floor(total / 86400);
    const hours = Math.floor((total % 86400) / 3600);
    const minutes = Math.floor((total % 3600) / 60);
    if (days > 0) return `${days} 天 ${hours} 小时`;
    if (hours > 0) return `${hours} 小时 ${minutes} 分`;
    return `${minutes} 分 ${total % 60} 秒`;
  }

  function updateClock() {
    const now = new Date();
    $("clock").textContent = now.toLocaleTimeString("zh-CN", {
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
      hour12: false,
    });
    if (state.snapshot && state.snapshot.current) {
      $("updated").textContent = timeAgo(Number(state.snapshot.current.ts));
    }
  }

  function toast(message, isError = false) {
    const element = $("toast");
    element.textContent = message;
    element.classList.toggle("is-error", isError);
    element.classList.add("is-visible");
    if (state.toastTimer) window.clearTimeout(state.toastTimer);
    state.toastTimer = window.setTimeout(() => {
      element.classList.remove("is-visible");
    }, 4200);
  }
})();
