/* ==========================================================================
   JDogo 2.1 — Interactive Compute Mode & Token Savings Calculator UI
   Obsidian Dark Mode Design System • Zero Gradients • Native AST Runner
   ========================================================================== */
(function () {
  'use strict';

  var SAMPLE_LEDGER = [
    { id: 101, account_from: "ACC_3", account_to: "ACC_1", amount: 15420.50, status: "SETTLED", currency: "USD" },
    { id: 102, account_from: "ACC_3", account_to: "ACC_2", amount: 28912.30, status: "SETTLED", currency: "USD" },
    { id: 103, account_from: "ACC_3", account_to: "ACC_5", amount: 26360.00, status: "SETTLED", currency: "USD" },
    { id: 104, account_from: "ACC_3", account_to: "ACC_9", amount: 4500.00, status: "PENDING", currency: "USD" },
    { id: 105, account_from: "ACC_2", account_to: "ACC_1", amount: 12000.00, status: "SETTLED", currency: "USD" },
    { id: 106, account_from: "ACC_4", account_to: "ACC_3", amount: 9800.20, status: "SETTLED", currency: "USD" },
    { id: 107, account_from: "ACC_5", account_to: "ACC_7", amount: 33400.00, status: "SETTLED", currency: "USD" },
    { id: 108, account_from: "ACC_1", account_to: "ACC_3", amount: 18500.00, status: "FAILED", currency: "USD" }
  ];

  var SAMPLE_INVENTORY = [
    { sku: "SKU-9271", warehouse: "WH-NORTH", category: "Audio", quantity: 351, unit_cost: 106.48, reorder: true },
    { sku: "SKU-4661", warehouse: "WH-NORTH", category: "Displays", quantity: 89, unit_cost: 185.36, reorder: true },
    { sku: "SKU-6912", warehouse: "WH-NORTH", category: "Cables", quantity: 132, unit_cost: 82.59, reorder: true },
    { sku: "SKU-6282", warehouse: "WH-SOUTH", category: "Cables", quantity: 40, unit_cost: 134.61, reorder: false },
    { sku: "SKU-5713", warehouse: "WH-EAST", category: "Hardware", quantity: 220, unit_cost: 37.53, reorder: false },
    { sku: "SKU-3791", warehouse: "WH-WEST", category: "Storage", quantity: 264, unit_cost: 186.20, reorder: true }
  ];

  var state = {
    currentData: SAMPLE_LEDGER,
    presetName: "ledger",
    schemaCard: "",
    schemaTokens: 0,
    routingInstruction: "",
    rawTokens: 0,
    running: false
  };

  function $(id) { return document.getElementById(id); }

  function init() {
    loadData(SAMPLE_LEDGER, "ledger");
  }

  function loadData(data, name) {
    state.currentData = data;
    state.presetName = name;
    fetchSchemaCard();
  }

  function fetchSchemaCard() {
    var statusEl = $('computeStatus');
    if (statusEl) statusEl.textContent = 'Generating Schema Card...';

    fetch('/api/compute/schemacard', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ data: state.currentData })
    })
    .then(function (res) { return res.json(); })
    .then(function (data) {
      if (data.ok) {
        state.schemaCard = data.schemaCard;
        state.schemaTokens = data.tokens;
        state.routingInstruction = data.routingInstruction;

        if ($('schemaCardOutput')) $('schemaCardOutput').textContent = data.schemaCard;
        if ($('schemaTokensBadge')) $('schemaTokensBadge').textContent = data.tokens + ' tokens';
        if ($('fullRowsBadge')) $('fullRowsBadge').textContent = state.currentData.length + ' rows';

        updateTokenEconomics();
        if (statusEl) statusEl.textContent = 'Ready.';
      } else {
        if (statusEl) statusEl.textContent = 'Error: ' + data.error;
      }
    })
    .catch(function (err) {
      if (statusEl) statusEl.textContent = 'Network error: ' + err.message;
    });
  }

  function executeQuery(expr) {
    var queryInput = $('computeQueryInput');
    if (expr) {
      queryInput.value = expr;
    } else {
      expr = queryInput.value.trim();
    }

    if (!expr) return;

    var resultBox = $('computeResultBox');
    var resultVal = $('computeResultVal');
    var resultLatency = $('computeResultLatency');
    var statusEl = $('computeStatus');

    var t0 = performance.now();
    if (statusEl) statusEl.textContent = 'Evaluating AST query...';

    fetch('/api/compute/eval', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ expression: expr, data: state.currentData })
    })
    .then(function (res) { return res.json(); })
    .then(function (data) {
      var elapsed = (performance.now() - t0).toFixed(2);
      if (data.ok) {
        resultBox.style.display = 'block';
        resultVal.textContent = JSON.stringify(data.result);
        resultVal.style.color = '#10b981';
        resultLatency.textContent = elapsed + ' ms (Native AST)';
        if (statusEl) statusEl.textContent = 'Evaluation complete in ' + elapsed + ' ms';
      } else {
        resultBox.style.display = 'block';
        resultVal.textContent = 'Parse / Evaluator Error: ' + data.error;
        resultVal.style.color = '#ef4444';
        resultLatency.textContent = 'Fallback triggered';
        if (statusEl) statusEl.textContent = 'Safely rejected: ' + data.error;
      }
    })
    .catch(function (err) {
      if (statusEl) statusEl.textContent = 'Network error: ' + err.message;
    });
  }

  function updateTokenEconomics() {
    var slider = $('rowScaleSlider');
    var rows = slider ? parseInt(slider.value, 10) : 500;
    if ($('rowScaleLabel')) $('rowScaleLabel').textContent = rows.toLocaleString() + ' rows';

    var rawTokens = Math.round(rows * 8.8 + 80);
    var schemaTokens = Math.min(220, Math.round(110 + Math.log10(rows) * 20));
    var reductionPct = ((1.0 - (schemaTokens / rawTokens)) * 100.0).toFixed(1);

    var costRawPer100k = ((rawTokens * 100000) / 1000000) * 0.30;
    var costComputePer100k = ((schemaTokens * 100000) / 1000000) * 0.30;
    var costSaved = (costRawPer100k - costComputePer100k).toFixed(2);

    if ($('calcRawTokens')) $('calcRawTokens').textContent = rawTokens.toLocaleString() + ' tk';
    if ($('calcSchemaTokens')) $('calcSchemaTokens').textContent = schemaTokens.toLocaleString() + ' tk';
    if ($('calcReductionPct')) $('calcReductionPct').textContent = '−' + reductionPct + '%';
    if ($('calcCostSavings')) $('calcCostSavings').textContent = '$' + costSaved;
  }

  function setPreset(name) {
    if (name === 'ledger') loadData(SAMPLE_LEDGER, 'ledger');
    else if (name === 'inventory') loadData(SAMPLE_INVENTORY, 'inventory');
    else if (name === 'custom') {
      try {
        var editorText = window.editor ? window.editor.getValue() : '';
        var parsed = JSON.parse(editorText);
        if (Array.isArray(parsed)) {
          loadData(parsed, 'custom');
        } else {
          alert('Editor content must be a JSON array of objects.');
        }
      } catch (e) {
        alert('Invalid JSON in editor: ' + e.message);
      }
    }
  }

  window.JDogoComputeUI = {
    open: function () {
      init();
    },
    setPreset: setPreset,
    executeQuery: executeQuery,
    updateTokenEconomics: updateTokenEconomics
  };

})();
