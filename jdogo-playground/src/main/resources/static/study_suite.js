/**
 * JDogo Enterprise Study Dashboard Controller
 * Manages Full Solution Test Suite, AI Ask Simulator, and Scale Stress Lab.
 * Strict Obsidian Dark Mode, Zero-Gradient architecture.
 */
(function(window) {
  'use strict';

  let currentSuiteReport = null;

  const SAMPLE_ENTERPRISE_DATA = [
    { id: 101, name: "Alice Zhang", dept: "Engineering", salary: 165000, active: true, country: "US" },
    { id: 102, name: "Bob Martin", dept: "Engineering", salary: 142000, active: true, country: "DE" },
    { id: 103, name: "Charlie Roy", dept: "Product", salary: 135000, active: true, country: "FR" },
    { id: 104, name: "Dana White", dept: "Legal", salary: 185000, active: false, country: "US" },
    { id: 105, name: "Elena Rostova", dept: "Engineering", salary: 155000, active: true, country: "EE" },
    { id: 106, name: "Fariha Khan", dept: "Sales", salary: 120000, active: true, country: "AE" },
    { id: 107, name: "George Vance", dept: "Finance", salary: 148000, active: false, country: "UK" },
    { id: 108, name: "Hassan Ali", dept: "Engineering", salary: 172000, active: true, country: "EG" }
  ];

  /* --------------------------------------------------------------------------
     FULL SOLUTION TEST RUNNER
     -------------------------------------------------------------------------- */
  const JDogoStudySuite = {
    async runSuite(full) {
      const btn = document.getElementById('btnRunSuite');
      const progressWrap = document.getElementById('suiteProgressWrap');
      const progressBar = document.getElementById('suiteProgressBar');
      const statusBadge = document.getElementById('suiteGlobalStatus');
      const terminalEl = document.getElementById('suiteTerminalLogs');

      if (btn) btn.disabled = true;
      if (progressWrap) progressWrap.style.display = 'block';
      if (progressBar) progressBar.style.width = '20%';
      if (statusBadge) {
        statusBadge.textContent = 'RUNNING DIAGNOSTICS...';
        statusBadge.className = 'suite-badge running';
      }
      if (terminalEl) {
        terminalEl.textContent = '=== INITIALIZING JDOGO ENTERPRISE SOLUTION AUDIT ===\nTarget: Reactor All-Subsystems In-Memory Engine\n';
      }

      try {
        if (progressBar) progressBar.style.width = '60%';
        const resp = await fetch('/api/test/suite?full=' + (full ? 'true' : 'false'));
        if (!resp.ok) throw new Error('HTTP ' + resp.status + ': ' + resp.statusText);
        const report = await resp.json();
        currentSuiteReport = report;

        if (progressBar) progressBar.style.width = '100%';
        setTimeout(() => {
          if (progressWrap) progressWrap.style.display = 'none';
        }, 400);

        this.renderReport(report);
      } catch (err) {
        if (statusBadge) {
          statusBadge.textContent = 'ERROR';
          statusBadge.className = 'suite-badge bad';
        }
        if (terminalEl) {
          terminalEl.textContent += '\n[FATAL ERROR] ' + err.message;
        }
      } finally {
        if (btn) btn.disabled = false;
      }
    },

    renderReport(r) {
      const statusBadge = document.getElementById('suiteGlobalStatus');
      const summaryText = document.getElementById('suiteGlobalSummary');
      const terminalEl = document.getElementById('suiteTerminalLogs');

      if (statusBadge) {
        if (r.allPassed) {
          statusBadge.textContent = 'VERIFIED 100% PASS';
          statusBadge.className = 'suite-badge ok';
        } else {
          statusBadge.textContent = 'FAILURES DETECTED (' + r.totalFailed + ')';
          statusBadge.className = 'suite-badge bad';
        }
      }

      if (summaryText) {
        summaryText.innerHTML = `Executed <b>${r.totalTests}</b> tests across <b>${r.totalSuites}</b> subsystems in <b>${r.durationMs}ms</b>. Total Passed: <b style="color:var(--success);">${r.totalPassed}</b>, Failed: <b style="color:${r.totalFailed > 0 ? 'var(--danger)' : 'var(--text-muted)'};">${r.totalFailed}</b>.`;
      }

      // Render Subsystem Cards
      const container = document.getElementById('subsystemsGrid');
      if (container && r.suites) {
        container.innerHTML = r.suites.map(s => {
          const isOk = s.status === 'PASSED';
          const badgeClass = isOk ? 'ok' : 'bad';
          const metricsHtml = Object.entries(s.metrics || {})
            .map(([k, v]) => {
              if (typeof v === 'object' && v !== null) {
                return `<span>${k}: <b>${Object.keys(v).length} categories</b></span>`;
              }
              const displayVal = typeof v === 'number' && v > 1000 ? v.toLocaleString() : v;
              return `<span>${k}: <b>${displayVal}</b></span>`;
            }).join(' &nbsp;•&nbsp; ');

          return `
            <div class="subsystem-card ${badgeClass}">
              <div class="subsystem-head">
                <div class="subsystem-title">${this.escapeHtml(s.name)}</div>
                <span class="suite-badge ${badgeClass}">${s.status}</span>
              </div>
              <div class="subsystem-stats">
                <span>Passed: <b style="color:var(--success);">${s.passed}</b> / ${s.total}</span>
                <span>Duration: <b>${s.durationMs} ms</b></span>
              </div>
              <div class="subsystem-metrics">${metricsHtml}</div>
            </div>
          `;
        }).join('');
      }

      // Render Terminal Logs
      if (terminalEl && r.suites) {
        let logs = `=== JDOGO AUDIT CERTIFICATE [${r.timestamp}] ===\n`;
        logs += `OVERALL INTEGRITY: ${r.allPassed ? 'LOSSLESS & CONFORMANT (ALL PASSED)' : 'FAILURE'}\n\n`;

        for (const s of r.suites) {
          logs += `[${s.status}] ${s.name} (${s.passed}/${s.total} in ${s.durationMs}ms)\n`;
          if (s.logs && s.logs.length) {
            for (const line of s.logs) {
              logs += `   ${line}\n`;
            }
          }
          logs += '\n';
        }
        terminalEl.textContent = logs;
      }
    },

    copyCertificate() {
      if (!currentSuiteReport) {
        if (window.showToast) window.showToast('Run diagnostic suite first.');
        return;
      }
      const json = JSON.stringify(currentSuiteReport, null, 2);
      navigator.clipboard.writeText(json).then(() => {
        if (window.showToast) window.showToast('Audit Certificate copied to clipboard!');
      });
    },

    escapeHtml(str) {
      if (!str) return '';
      return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    }
  };

  /* --------------------------------------------------------------------------
     AI ASK SIMULATOR
     -------------------------------------------------------------------------- */
  const JDogoAskSimulator = {
    activeData: SAMPLE_ENTERPRISE_DATA,

    init() {
      const dataInput = document.getElementById('askDataInput');
      if (dataInput && !dataInput.value.trim()) {
        dataInput.value = JSON.stringify(this.activeData, null, 2);
      }
    },

    setPreset(type) {
      const qInput = document.getElementById('askQuestionInput');
      const mockInput = document.getElementById('askMockInput');
      const groupByCheck = document.getElementById('askAllowGroupBy');

      if (!qInput) return;

      switch(type) {
        case 'count_eng':
          qInput.value = 'How many engineers are in the dataset?';
          if (mockInput) mockInput.value = 'count where dept = "Engineering"';
          if (groupByCheck) groupByCheck.checked = false;
          break;
        case 'avg_salary':
          qInput.value = 'What is the average salary across all employees?';
          if (mockInput) mockInput.value = 'avg(salary)';
          if (groupByCheck) groupByCheck.checked = false;
          break;
        case 'filter_sum':
          qInput.value = 'What is the total salary of all active employees?';
          if (mockInput) mockInput.value = 'sum(salary) where active = true';
          if (groupByCheck) groupByCheck.checked = false;
          break;
        case 'top_earner':
          qInput.value = 'Who is the highest earner in the company?';
          if (mockInput) mockInput.value = 'NEED_ROWS';
          if (groupByCheck) groupByCheck.checked = false;
          break;
        case 'group_by_reject':
          qInput.value = 'Which department has the most users?';
          if (mockInput) mockInput.value = 'count group by dept';
          if (groupByCheck) groupByCheck.checked = false;
          break;
      }

      this.runSimulation();
    },

    async runSimulation() {
      const qInput = document.getElementById('askQuestionInput');
      const dataInput = document.getElementById('askDataInput');
      const mockInput = document.getElementById('askMockInput');
      const groupByCheck = document.getElementById('askAllowGroupBy');
      const statusEl = document.getElementById('askStatusIndicator');

      const question = qInput ? qInput.value.trim() : 'How many engineers?';
      let data = this.activeData;

      if (dataInput && dataInput.value.trim()) {
        try {
          data = JSON.parse(dataInput.value.trim());
        } catch (e) {
          if (statusEl) statusEl.textContent = 'JSON Parse Error: ' + e.message;
          return;
        }
      }

      const mockResponse = mockInput ? mockInput.value.trim() : '';
      const allowGroupBy = groupByCheck ? groupByCheck.checked : false;

      if (statusEl) statusEl.textContent = 'Simulating query routing...';

      try {
        const resp = await fetch('/api/compute/ask', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ question, data, mockResponse, allowGroupBy })
        });
        const res = await resp.json();

        if (!res.ok) {
          if (statusEl) statusEl.textContent = 'Error: ' + res.error;
          return;
        }

        if (statusEl) statusEl.textContent = 'Simulated successfully in ' + res.executionMicroseconds + 'µs';
        this.renderSimulationResult(res);
      } catch (err) {
        if (statusEl) statusEl.textContent = 'Network Error: ' + err.message;
      }
    },

    renderSimulationResult(res) {
      // 1. Schema Card & Tokens
      const cardEl = document.getElementById('askSchemaCardDisplay');
      const schemaTokensEl = document.getElementById('askSchemaTokensBadge');
      if (cardEl) cardEl.textContent = res.schemaCard || '';
      if (schemaTokensEl) schemaTokensEl.textContent = res.routingPromptTokens + ' tokens';

      // 2. Full Data Tokens
      const fullTokensEl = document.getElementById('askFullTokensBadge');
      if (fullTokensEl) fullTokensEl.textContent = res.fullDataTokens + ' tokens';

      // 3. Routing Decision Card
      const routeBadge = document.getElementById('askRouteBadge');
      const tokenSavingsEl = document.getElementById('askTokenSavingsVal');
      const latencyEl = document.getElementById('askLatencyVal');
      const expressionEl = document.getElementById('askExpressionDisplay');
      const resultEl = document.getElementById('askResultDisplay');
      const explanationEl = document.getElementById('askExplanationDisplay');

      const isCompute = res.routeChosen === 'compute';
      if (routeBadge) {
        routeBadge.textContent = isCompute ? 'TRACK A: COMPUTE AST ROUTE' : 'TRACK B: SAFE ROWS FALLBACK';
        routeBadge.className = 'suite-badge ' + (isCompute ? 'azure' : 'amber');
      }

      if (tokenSavingsEl) {
        tokenSavingsEl.textContent = (res.tokenReductionPct >= 0 ? '-' : '+') + Math.abs(res.tokenReductionPct).toFixed(1) + '%';
        tokenSavingsEl.style.color = res.tokenReductionPct > 0 ? 'var(--success)' : 'var(--danger)';
      }

      if (latencyEl) {
        latencyEl.textContent = res.executionMicroseconds + ' µs';
      }

      if (expressionEl) {
        expressionEl.textContent = res.expression || (res.fallbackReason ? 'Fallback triggered: ' + res.fallbackReason : 'NEED_ROWS');
      }

      if (resultEl) {
        if (isCompute) {
          resultEl.textContent = JSON.stringify(res.result);
          resultEl.style.color = 'var(--text-primary)';
        } else {
          resultEl.textContent = '[Full dataset passed to LLM context]';
          resultEl.style.color = 'var(--text-muted)';
        }
      }

      if (explanationEl) {
        explanationEl.textContent = res.explanation;
      }
    }
  };

  /* --------------------------------------------------------------------------
     SCALE STRESS LAB RUNNER
     -------------------------------------------------------------------------- */
  const JDogoStressLab = {
    async runStress(count) {
      const btn = document.getElementById('btnRunStress');
      const statusEl = document.getElementById('stressStatus');
      const resultsEl = document.getElementById('stressResults');

      if (btn) btn.disabled = true;
      if (statusEl) statusEl.textContent = 'Generating & streaming ' + count.toLocaleString() + ' records...';

      try {
        const resp = await fetch('/api/stress/million?count=' + count);
        if (!resp.ok) throw new Error('HTTP ' + resp.status);
        const data = await resp.json();

        if (statusEl) statusEl.textContent = 'Completed ' + count.toLocaleString() + ' records benchmark.';
        this.renderStressResults(data);
      } catch (e) {
        if (statusEl) statusEl.textContent = 'Error: ' + e.message;
      } finally {
        if (btn) btn.disabled = false;
      }
    },

    renderStressResults(data) {
      const container = document.getElementById('stressResults');
      if (!container || !data.streaming || !data.streaming.formats) return;

      const formats = data.streaming.formats;
      container.innerHTML = `
        <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap:16px;">
          ${formats.map(f => `
            <div class="subsystem-card ok">
              <div class="subsystem-head">
                <span class="subsystem-title">${f.name}</span>
                <span class="suite-badge ok">${Math.round(f.throughputMbSec)} MB/s</span>
              </div>
              <div class="subsystem-stats">
                <span>Throughput: <b>${Math.round(f.recordsPerSec).toLocaleString()} rec/s</b></span>
                <span>Elapsed: <b>${f.elapsedMs} ms</b></span>
              </div>
              <div class="subsystem-metrics">
                <span>Bytes: <b>${f.bytesWritten.toLocaleString()}</b></span>
                <span>Savings vs JSON: <b>${f.savingsVsJsonBytesPct.toFixed(1)}%</b></span>
              </div>
            </div>
          `).join('')}
        </div>
      `;
    }
  };

  window.JDogoStudySuite = JDogoStudySuite;
  window.JDogoAskSimulator = JDogoAskSimulator;
  window.JDogoStressLab = JDogoStressLab;

})(window);
