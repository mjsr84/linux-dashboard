import json
import time
import psutil
from flask import Flask, Response, render_template_string

app = Flask(__name__)

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Linux Machine 1</title>
<style>
  :root {
    --pink: #f906d6;
    --dkpink: #ae0495;
    --green: #00f92a;
    --dkgreen: #00c721;
    --ltblue: #04caf4;
    --mdltblue: #03b5db;
    --dkltblue: #028daa;
    --blue: #3b00fd;
    --yellow: #d1f60a;
    --dkyellow: #a7c408;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: #0f1117;
    color: #e2e8f0;
    font-family: 'Segoe UI', system-ui, sans-serif;
    padding: 24px;
    min-height: 100vh;
  }
  h1 {
    font-size: 1.4rem;
    font-weight: 600;
    color: #94a3b8;
    margin-bottom: 24px;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    animation: pulse 10s infinite;
  }
  .grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
    gap: 20px;
  }
  .card {
    background: #878787;
    border: 1px solid #2d3348;
    border-radius: 12px;
    padding: 20px;
  }
  .card-title {
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: black;
    margin-bottom: 16px;
  }
  .card-subtitle {
    font-size: 1.2rem;
    text-align: center;
    font-weight: bold;
    color: black;

  }
  .stat-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 10px;
  }
  .stat-label { font-size: 0.8rem; font-weight: bold; color: white; }
  .stat-value { font-size: 0.85rem; font-weight: bold; color: white; }
  .bar-wrap {
    background: #000000;
    border: 3px solid transparent;
    border-radius: 4px;
    height: 20px;
    margin-top: 4px;
    overflow: hidden;
  }
  .bar {
    height: 100%;
    border-radius: 4px;
    transition: width 0.6s ease;
  }
  .bar-cpu    { background: linear-gradient(90deg, var(--pink), var(--dkpink)); }
  .bar-ram    { background: linear-gradient(90deg, var(--green), var(--dkgreen)); }
  .bar-disk   { background: linear-gradient(90deg, var(--yellow), var(--dkyellow)); }
  .bar-net    { background: linear-gradient(90deg, #10b981, #34d399); }

  /* CPU threads grid */
  .thread-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
  }
  .thread-cell {
    display: flex;
  }
  .thread-bar-wrap {
    width: 100%;
    background: #000000;
    border: 3px solid transparent;
    border-radius: 4px;
    height: 56px;
    position: relative;
    overflow: hidden;
  }
  .thread-bar {
    position: absolute;
    bottom: 0;
    width: 100%;
    background: var(--ltblue);
    transition: height 0.6s ease;
  }
  .thread-label {
    position: absolute;
    top: 3px;
    left: 0; right: 0;
    text-align: center;
    font-size: 0.8rem;
    font-weight: bold;
    color: #ffffff;
    z-index: 1;
  }
  .thread-pct {
    position: absolute;
    bottom: 3px;
    left: 0; right: 0;
    text-align: center;
    font-size: 0.7rem;
    font-weight: bold;
    color: #ffffff;
    z-index: 1;
  }

  /* Network */
  .net-stat { display: flex; justify-content: space-between; margin-bottom: 8px; }
  .net-label-down { font-size: 0.8rem; font-weight: bold; color: var(--dkpink); }
  .net-label-up { font-size: 0.8rem; font-weight: bold; color: var(--mdltblue); }
  .net-total { font-size: 1rem; font-weight: bold; color: black; }
  .net-value { font-size: 0.8rem; font-weight: 600; }
  .net-up   { color: var(--mdltblue); }
  .net-down { color: var(--dkpink); }

  .dot {
    display: inline-block;
    width: 7px; height: 7px;
    border-radius: 25%;
    background: var(--green);
    margin-right: 8px;
    margin-bottom: 4px;
    animation: pulse 2s infinite;
  }
  @keyframes pulse {
    0%, 100% { opacity: 1; }
    50%       { opacity: 0.4; }
  }
  .uptime { font-size: 0.75rem; color: #64748b; margin-top: 4px; }
</style>
</head>
<body>
<h1><span class="dot"></span>Linux Machine 1</h1>
<div class="grid">

  <!-- CPU per-thread -->
  <div class="card" id="cpu-card">
    <div class="card-title">CPU &mdash; <span id="cpu-model">...</span></div>
      <div class="card-subtitle">Thread Performance</div>
    <div class="thread-grid" id="cpu-threads"></div>
    <div class="stat-row" style="margin-top:14px">
      <span class="stat-label">Overall</span>
      <span class="stat-value" id="cpu-overall">--%</span>
    </div>
    <div class="bar-wrap"><div class="bar bar-cpu" id="cpu-bar" style="width:0%"></div></div>
    <div class="uptime" id="uptime"></div>
  </div>

  <!-- RAM -->
  <div class="card">
    <div class="card-title">Memory</div>
    <div class="stat-row">
      <span class="stat-label">Used</span>
      <span class="stat-value" id="ram-used">--</span>
    </div>
    <div class="bar-wrap"><div class="bar bar-ram" id="ram-bar" style="width:0%"></div></div>
    <div class="stat-row" style="margin-top:10px">
      <span class="stat-label">Total</span>
      <span class="stat-value" id="ram-total">--</span>
    </div>
    <div class="stat-row">
      <span class="stat-label">Available</span>
      <span class="stat-value" id="ram-avail">--</span>
    </div>
    <div class="stat-row">
      <span class="stat-label">Swap used</span>
      <span class="stat-value" id="swap-used">--</span>
    </div>
  </div>

  <!-- Disk -->
  <div class="card">
    <div class="card-title">Storage</div>
    <div id="disk-list"></div>
  </div>

  <!-- Network -->
  <div class="card">
    <div class="card-title">Network</div>
    <div id="net-list"></div>
  </div>

</div>
<script>
function fmt(bytes) {
  if (bytes === null || bytes === undefined) return '--';
  const units = ['B','KB','MB','GB','TB'];
  let i = 0;
  while (bytes >= 1024 && i < units.length - 1) { bytes /= 1024; i++; }
  return bytes.toFixed(i === 0 ? 0 : 1) + ' ' + units[i];
}
function fmtRate(bps) {
  return fmt(bps) + '/s';
}
function fmtUptime(seconds) {
  const d = Math.floor(seconds / 86400);
  const h = Math.floor((seconds % 86400) / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  let s = '';
  if (d) s += d + 'd ';
  if (h || d) s += h + 'h ';
  s += m + 'm';
  return 'Uptime: ' + s;
}

const es = new EventSource('/stream');
es.onmessage = function(e) {
  const d = JSON.parse(e.data);

  // CPU threads
  const threadDiv = document.getElementById('cpu-threads');
  if (d.cpu_per) {
    if (threadDiv.children.length !== d.cpu_per.length) {
      threadDiv.innerHTML = '';
      d.cpu_per.forEach((_, i) => {
        threadDiv.innerHTML += `
          <div class="thread-cell">
            <div class="thread-bar-wrap">
              <div class="thread-label">${i+1}</div>
              <div class="thread-bar" id="t${i}" style="height:0%"></div>
              <div class="thread-pct" id="tp${i}">0%</div>
            </div>
          </div>`;
      });
    }
    d.cpu_per.forEach((pct, i) => {
      const bar = document.getElementById('t' + i);
      const lbl = document.getElementById('tp' + i);
      if (bar) bar.style.height = pct + '%';
      if (lbl) lbl.textContent = Math.round(pct) + '%';
    });
  }
  const overall = d.cpu_overall ?? 0;
  document.getElementById('cpu-overall').textContent = overall.toFixed(1) + '%';
  document.getElementById('cpu-bar').style.width = overall + '%';
  document.getElementById('cpu-model').textContent = d.cpu_model || '';
  document.getElementById('uptime').textContent = fmtUptime(d.uptime || 0);

  // RAM
  if (d.ram) {
    document.getElementById('ram-used').textContent  = fmt(d.ram.used)  + ' (' + d.ram.percent.toFixed(1) + '%)';
    document.getElementById('ram-total').textContent = fmt(d.ram.total);
    document.getElementById('ram-avail').textContent = fmt(d.ram.available);
    document.getElementById('ram-bar').style.width   = d.ram.percent + '%';
  }
  if (d.swap) {
    document.getElementById('swap-used').textContent = fmt(d.swap.used) + ' / ' + fmt(d.swap.total);
  }

  // Disks
  if (d.disks) {
    const dl = document.getElementById('disk-list');
    dl.innerHTML = '';
    d.disks.forEach(disk => {
      dl.innerHTML += `
        <div style="margin-bottom:14px">
          <div class="stat-row">
            <span class="stat-label">${disk.mountpoint}</span>
            <span class="stat-value">${fmt(disk.used)} / ${fmt(disk.total)} (${disk.percent.toFixed(1)}%)</span>
          </div>
          <div class="bar-wrap"><div class="bar bar-disk" style="width:${disk.percent}%"></div></div>
          <div style="font-size:0.7rem;color:white;margin-top:3px">${disk.device} &mdash; ${disk.fstype}</div>
        </div>`;
    });
  }

  // Network
  if (d.net) {
    const nl = document.getElementById('net-list');
    nl.innerHTML = '';
    d.net.forEach(iface => {
      nl.innerHTML += `
        <div style="margin-bottom:14px">
          <div style="font-size:1rem;font-weight:bold;color:var(--dkgreen);margin-bottom:6px">${iface.name}</div>
          <div class="net-stat">
            <span class="net-label-down">&#8595; Down</span>
            <span class="net-value net-down">${fmtRate(iface.bytes_recv_rate)}</span>
          </div>
          <div class="net-stat">
            <span class="net-label-up">&#8593; Up</span>
            <span class="net-value net-up">${fmtRate(iface.bytes_sent_rate)}</span>
          </div>
          <div class="net-stat">
            <span class="net-total">Total recv / sent</span>
            <span class="net-value" style="color:black">${fmt(iface.bytes_recv)} / ${fmt(iface.bytes_sent)}</span>
          </div>
        </div>`;
    });
  }
};
</script>
</body>
</html>
"""

def get_cpu_model():
    try:
        with open('/proc/cpuinfo') as f:
            for line in f:
                if 'model name' in line:
                    return line.split(':')[1].strip()
    except Exception:
        pass
    return ''

_prev_net = {}
_prev_net_time = 0

def get_metrics():
    global _prev_net, _prev_net_time

    cpu_per     = psutil.cpu_percent(percpu=True, interval=None)
    cpu_overall = psutil.cpu_percent(interval=None)
    mem         = psutil.virtual_memory()
    swap        = psutil.swap_memory()
    uptime      = time.time() - psutil.boot_time()

    # Disks — physical partitions only, deduplicated by device
    disks = []
    seen_devices = set()
    skip_fstypes = {'tmpfs', 'squashfs', 'devtmpfs', 'devpts', 'sysfs', 'proc',
                    'cgroup', 'cgroup2', 'overlay', 'nsfs', 'fuse.snapfuse'}
    for part in psutil.disk_partitions(all=False):
        if part.fstype in skip_fstypes:
            continue
        if part.device in seen_devices:
            continue
        seen_devices.add(part.device)
        try:
            usage = psutil.disk_usage(part.mountpoint)
            disks.append({
                'device':     part.device,
                'mountpoint': part.mountpoint,
                'fstype':     part.fstype,
                'total':      usage.total,
                'used':       usage.used,
                'free':       usage.free,
                'percent':    usage.percent,
            })
        except PermissionError:
            pass

    # Network rates
    now      = time.time()
    net_io   = psutil.net_io_counters(pernic=True)
    dt       = now - _prev_net_time if _prev_net_time else 1
    net_data = []
    for name, stats in net_io.items():
        if name == 'lo':
            continue
        prev = _prev_net.get(name)
        if prev:
            sent_rate = max(0, (stats.bytes_sent - prev.bytes_sent) / dt)
            recv_rate = max(0, (stats.bytes_recv - prev.bytes_recv) / dt)
        else:
            sent_rate = recv_rate = 0
        net_data.append({
            'name':            name,
            'bytes_sent':      stats.bytes_sent,
            'bytes_recv':      stats.bytes_recv,
            'bytes_sent_rate': sent_rate,
            'bytes_recv_rate': recv_rate,
        })
    _prev_net      = net_io
    _prev_net_time = now

    return {
        'cpu_per':     cpu_per,
        'cpu_overall': cpu_overall,
        'cpu_model':   get_cpu_model(),
        'uptime':      uptime,
        'ram': {
            'total':     mem.total,
            'used':      mem.used,
            'available': mem.available,
            'percent':   mem.percent,
        },
        'swap': {
            'total': swap.total,
            'used':  swap.used,
        },
        'disks': disks,
        'net':   net_data,
    }

# Prime the CPU percent baseline
psutil.cpu_percent(percpu=True, interval=None)
psutil.cpu_percent(interval=None)

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/stream')
def stream():
    def generate():
        while True:
            data = get_metrics()
            yield f"data: {json.dumps(data)}\n\n"
            time.sleep(1)
    return Response(generate(), mimetype='text/event-stream',
                    headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'})

if __name__ == '__main__':
    print("Dashboard running at http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, threaded=True, debug=True)
