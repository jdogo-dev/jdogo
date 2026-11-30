/**
 * JDogo 2.0 UI/UX Professional Enhancer Plugin
 * Provides:
 *  1. Interactive Command Palette (Cmd+K / Ctrl+K)
 *  2. Dark Obsidian Tippy Tooltips
 *  3. Keyboard Navigation Shortcuts ('?', '1-8', 'D', 'P')
 */
(function () {
  'use strict';

  // 1. Initialize Tippy Tooltips
  function initTooltips() {
    if (typeof tippy === 'undefined') return;

    // Attach custom tooltips to key interactive elements
    var targets = [
      { sel: '.brand-logo', content: 'JDogo 2.0 • Lossless Context Engine for AI' },
      { sel: '.badge-fidelity', content: 'Audited across 200/200 edge cases with 100% lossless fidelity' },
      { sel: '.duel-pill', content: 'Empirical head-to-head showdown against TOON spec v4.4 (JToon 2.0.9)' },
      { sel: '.gh-badge', content: '1.8k GitHub Stars • Apache 2.0 Licensed' },
      { sel: '.btn-copy-install', content: 'Click to copy installation command' },
      { sel: '.sim-preset-btn', content: 'Click to load enterprise payload' },
      { sel: '.duel-scen-btn', content: 'Click to switch benchmark dataset' },
      { sel: '.btn-select-logo', content: 'Click to apply this vector mark to the header' },
      { sel: '.copy-btn', content: 'Copy snippet to clipboard' }
    ];

    targets.forEach(function (t) {
      tippy(t.sel, {
        content: t.content,
        theme: 'jdogo',
        placement: 'bottom',
        arrow: true,
        animation: 'fade',
        duration: [150, 100],
        delay: [200, 0]
      });
    });
  }

  // 2. Command Palette Commands (Adapts to Website or Playground)
  function getCommands() {
    var isPlayground = (typeof window.handlePresetSelect === 'function');
    if (isPlayground) {
      return [
        { group: 'Format Mode', title: 'Switch to COMPACT Mode', icon: 'zap', action: function() { if(window.setFormatMode) window.setFormatMode('COMPACT'); }, hint: 'Default' },
        { group: 'Format Mode', title: 'Switch to TYPED Mode', icon: 'check-circle', action: function() { if(window.setFormatMode) window.setFormatMode('TYPED'); }, hint: 'Typed Columns' },
        { group: 'Actions', title: 'Run Compaction Test', icon: 'play', action: function() { if(window.runCompaction) window.runCompaction(); }, hint: 'Ctrl+Enter' },
        { group: 'Actions', title: 'Export SDK Code Snippets', icon: 'code', action: function() { if(window.openExportModal) window.openExportModal(); }, hint: 'Python / Java / TS' },
        { group: 'Actions', title: 'Copy Wire Output', icon: 'copy', action: function() { if(window.copyWireOutput) window.copyWireOutput(); }, hint: 'Clipboard' },
        { group: 'Actions', title: 'Toggle Theme', icon: 'sun', action: function() { if(window.toggleTheme) window.toggleTheme(); }, hint: 'Light / Dark' },

        { group: 'AI Scenarios', title: 'Portfolio Swarm (20 rows)', icon: 'bot', action: function() { window.handlePresetSelect('portfolio_swarm'); }, hint: 'AI Agents' },
        { group: 'AI Scenarios', title: 'Tool Execution Trace', icon: 'terminal', action: function() { window.handlePresetSelect('agent_tool_pipeline'); }, hint: 'AI Agents' },
        { group: 'AI Scenarios', title: 'Chat + Nested Tool Calls', icon: 'message-square', action: function() { window.handlePresetSelect('chat_tool_calls'); }, hint: 'AI Agents' },
        { group: 'AI Scenarios', title: 'Agent Memory & Tools', icon: 'cpu', action: function() { window.handlePresetSelect('agent_memory'); }, hint: 'AI Agents' },
        { group: 'AI Scenarios', title: 'Guardrail Benchmark Evals', icon: 'shield', action: function() { window.handlePresetSelect('llm_guardrails_eval'); }, hint: 'AI Agents' },

        { group: 'Domain Scenarios', title: 'FHIR Patient Clinical Records', icon: 'activity', action: function() { window.handlePresetSelect('fhir_patients'); }, hint: 'Healthcare' },
        { group: 'Domain Scenarios', title: 'L2 Order Book Depth', icon: 'trending-up', action: function() { window.handlePresetSelect('orderbook_depth_l2'); }, hint: 'FinTech' },
        { group: 'Domain Scenarios', title: 'Trade Blotter with Legs & Fills', icon: 'dollar-sign', action: function() { window.handlePresetSelect('trade_blotter'); }, hint: 'FinTech' },
        { group: 'Domain Scenarios', title: 'OpenTelemetry Spans (Nested)', icon: 'cloud', action: function() { window.handlePresetSelect('otel_spans'); }, hint: 'Cloud' },
        { group: 'Domain Scenarios', title: 'K8s Service-Mesh Spans', icon: 'server', action: function() { window.handlePresetSelect('k8s_telemetry'); }, hint: 'Cloud' },
        { group: 'Domain Scenarios', title: 'E-Commerce Catalog & Stock', icon: 'shopping-cart', action: function() { window.handlePresetSelect('ecommerce_catalog'); }, hint: 'Commerce' },
        { group: 'Domain Scenarios', title: 'IoT Fleet Telemetry', icon: 'radio', action: function() { window.handlePresetSelect('iot_telemetry'); }, hint: 'IoT' },

        { group: 'Context Deltas', title: 'Portfolio Rebalance Delta', icon: 'git-commit', action: function() { window.handlePresetSelect('diff_portfolio'); }, hint: 'Delta v1→v2' },
        { group: 'Context Deltas', title: 'K8s Cluster State Delta', icon: 'git-pull-request', action: function() { window.handlePresetSelect('diff_k8s'); }, hint: 'Delta State' }
      ];
    }

    return [
      { group: 'Quick Actions', title: 'Launch Playground Studio', icon: 'play-circle', action: function() { window.open('http://localhost:8090/', '_blank'); }, hint: 'Port 8090' },
      { group: 'Quick Actions', title: 'Open Documentation Hub', icon: 'book-open', action: function() { window.location.href = 'docs.html'; }, hint: 'docs.html' },
      { group: 'Quick Actions', title: 'View TOON Head-to-Head Duel', icon: 'swords', action: function() { scrollToId('duel'); }, hint: '#duel' },
      { group: 'Quick Actions', title: 'Copy pip install jdogo', icon: 'terminal', action: function() { copyText('pip install jdogo', 'Copied: pip install jdogo'); }, hint: 'Python SDK' },
      { group: 'Quick Actions', title: 'Copy npm install jdogo', icon: 'terminal', action: function() { copyText('npm install jdogo', 'Copied: npm install jdogo'); }, hint: 'Node.js' },

      { group: 'Simulator Presets', title: 'Load E-Commerce Preset', icon: 'shopping-cart', action: function() { if(window.loadPreset) window.loadPreset('ecommerce'); scrollToId('simulator'); }, hint: 'Preset 1' },
      { group: 'Simulator Presets', title: 'Load AI Swarm Preset', icon: 'bot', action: function() { if(window.loadPreset) window.loadPreset('agents'); scrollToId('simulator'); }, hint: 'Preset 2' },
      { group: 'Simulator Presets', title: 'Load Healthcare FHIR Preset', icon: 'activity', action: function() { if(window.loadPreset) window.loadPreset('healthcare'); scrollToId('simulator'); }, hint: 'Preset 3' },
      { group: 'Simulator Presets', title: 'Load FinTech Orderbook Preset', icon: 'trending-up', action: function() { if(window.loadPreset) window.loadPreset('orderbook'); scrollToId('simulator'); }, hint: 'Preset 4' },
      { group: 'Simulator Presets', title: 'Load K8s Tracing Preset', icon: 'cloud', action: function() { if(window.loadPreset) window.loadPreset('tracing'); scrollToId('simulator'); }, hint: 'Preset 5' },
      { group: 'Simulator Presets', title: 'Load Telecom 5G Preset', icon: 'radio', action: function() { if(window.loadPreset) window.loadPreset('telecom'); scrollToId('simulator'); }, hint: 'Preset 6' },
      { group: 'Simulator Presets', title: 'Load Multilingual Preset', icon: 'globe', action: function() { if(window.loadPreset) window.loadPreset('multilingual'); scrollToId('simulator'); }, hint: 'Preset 7' },
      { group: 'Simulator Presets', title: 'Load Context Delta Preset', icon: 'git-commit', action: function() { if(window.loadPreset) window.loadPreset('delta'); scrollToId('simulator'); }, hint: 'Preset 8' },

      { group: 'Brand Candidates', title: 'Select Logo 1: The Precision Cyber Dogo', icon: 'shield', action: function() { if(window.selectLogoCandidate) window.selectLogoCandidate(1); }, hint: 'Option 1' },
      { group: 'Brand Candidates', title: 'Select Logo 2: The Hex-Dogo Crest', icon: 'hexagon', action: function() { if(window.selectLogoCandidate) window.selectLogoCandidate(2); }, hint: 'Option 2' },
      { group: 'Brand Candidates', title: 'Select Logo 3: Columnar Data Brackets', icon: 'code', action: function() { if(window.selectLogoCandidate) window.selectLogoCandidate(3); }, hint: 'Option 3' },
      { group: 'Brand Candidates', title: 'Select Logo 4: The Modern Guardian', icon: 'user-check', action: function() { if(window.selectLogoCandidate) window.selectLogoCandidate(4); }, hint: 'Option 4' }
    ];
  }

  function scrollToId(id) {
    var el = document.getElementById(id);
    if (el) {
      el.scrollIntoView({ behavior: 'smooth' });
    }
  }

  // 3. Render Command Palette Modal
  var paletteBackdrop = null;
  var paletteInput = null;
  var paletteList = null;
  var selectedIndex = 0;
  var filteredCommands = [];

  function createPalette() {
    paletteBackdrop = document.createElement('div');
    paletteBackdrop.className = 'cmd-palette-backdrop';
    paletteBackdrop.id = 'cmdPalette';

    paletteBackdrop.innerHTML = [
      '<div class="cmd-palette" onclick="event.stopPropagation()">',
      '  <div class="cmd-input-wrap">',
      '    <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>',
      '    <input type="text" class="cmd-input" id="cmdInput" placeholder="Search commands, presets, benchmarks, or docs..." autocomplete="off">',
      '    <span class="cmd-esc-badge">ESC</span>',
      '  </div>',
      '  <div class="cmd-list" id="cmdList"></div>',
      '  <div class="cmd-footer">',
      '    <div class="cmd-footer-keys">',
      '      <span><kbd>↑</kbd><kbd>↓</kbd> navigate</span>',
      '      <span><kbd>↵</kbd> select</span>',
      '      <span><kbd>ESC</kbd> close</span>',
      '    </div>',
      '    <span>JDogo Enterprise Command Palette</span>',
      '  </div>',
      '</div>'
    ].join('\n');

    document.body.appendChild(paletteBackdrop);

    paletteInput = document.getElementById('cmdInput');
    paletteList = document.getElementById('cmdList');

    paletteBackdrop.addEventListener('click', closePalette);
    paletteInput.addEventListener('input', function () {
      renderList(paletteInput.value.trim().toLowerCase());
    });

    paletteInput.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown') {
        e.preventDefault();
        selectedIndex = (selectedIndex + 1) % Math.max(1, filteredCommands.length);
        updateSelection();
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        selectedIndex = (selectedIndex - 1 + filteredCommands.length) % Math.max(1, filteredCommands.length);
        updateSelection();
      } else if (e.key === 'Enter') {
        e.preventDefault();
        if (filteredCommands[selectedIndex]) {
          var cmd = filteredCommands[selectedIndex];
          closePalette();
          cmd.action();
        }
      } else if (e.key === 'Escape') {
        closePalette();
      }
    });
  }

  function renderList(query) {
    paletteList.innerHTML = '';
    var commandsList = getCommands();
    filteredCommands = commandsList.filter(function (cmd) {
      if (!query) return true;
      return cmd.title.toLowerCase().indexOf(query) !== -1 ||
             cmd.group.toLowerCase().indexOf(query) !== -1 ||
             (cmd.hint && cmd.hint.toLowerCase().indexOf(query) !== -1);
    });

    if (filteredCommands.length === 0) {
      paletteList.innerHTML = '<div style="padding: 24px; text-align: center; color: #64748b; font-size: 0.85rem;">No matching commands found.</div>';
      return;
    }

    var currentGroup = '';
    var itemIndex = 0;

    filteredCommands.forEach(function (cmd, idx) {
      if (cmd.group !== currentGroup) {
        currentGroup = cmd.group;
        var groupEl = document.createElement('div');
        groupEl.className = 'cmd-group-title';
        groupEl.textContent = currentGroup;
        paletteList.appendChild(groupEl);
      }

      var item = document.createElement('div');
      item.className = 'cmd-item' + (idx === selectedIndex ? ' selected' : '');
      item.setAttribute('data-index', idx);
      item.innerHTML = [
        '<div class="cmd-item-left">',
        '  <i data-lucide="' + cmd.icon + '"></i>',
        '  <span>' + cmd.title + '</span>',
        '</div>',
        '<span class="cmd-item-right">' + (cmd.hint || '') + '</span>'
      ].join('');

      item.addEventListener('click', function () {
        closePalette();
        cmd.action();
      });

      paletteList.appendChild(item);
    });

    if (typeof lucide !== 'undefined') {
      lucide.createIcons();
    }
  }

  function updateSelection() {
    var items = paletteList.querySelectorAll('.cmd-item');
    items.forEach(function (item, idx) {
      if (idx === selectedIndex) {
        item.classList.add('selected');
        item.scrollIntoView({ block: 'nearest' });
      } else {
        item.classList.remove('selected');
      }
    });
  }

  function openPalette() {
    if (!paletteBackdrop) createPalette();
    paletteBackdrop.classList.add('active');
    paletteInput.value = '';
    selectedIndex = 0;
    renderList('');
    setTimeout(function () { paletteInput.focus(); }, 50);
  }

  function closePalette() {
    if (paletteBackdrop) {
      paletteBackdrop.classList.remove('active');
    }
  }

  // 4. Keyboard Shortcuts Modal ('?')
  var shortcutsModal = null;
  function createShortcutsModal() {
    shortcutsModal = document.createElement('div');
    shortcutsModal.className = 'shortcuts-modal';
    shortcutsModal.id = 'shortcutsModal';
    shortcutsModal.innerHTML = [
      '<div class="shortcuts-card" onclick="event.stopPropagation()">',
      '  <div class="shortcuts-title">',
      '    <span>Keyboard Shortcuts</span>',
      '    <span class="cmd-esc-badge" style="cursor:pointer" onclick="closeShortcutsModal()">ESC</span>',
      '  </div>',
      '  <div class="shortcuts-grid">',
      '    <span>Open Command Palette</span><kbd>⌘K / Ctrl+K</kbd>',
      '    <span>Toggle Keyboard Help</span><kbd>?</kbd>',
      '    <span>Switch Simulator Presets</span><kbd>1 - 8</kbd>',
      '    <span>Jump to TOON Duel</span><kbd>D</kbd>',
      '    <span>Launch Playground Studio</span><kbd>P</kbd>',
      '    <span>Close Modals / Palette</span><kbd>ESC</kbd>',
      '  </div>',
      '  <button type="button" class="btn btn-secondary btn-sm" style="width:100%" onclick="closeShortcutsModal()">Close Shortcuts</button>',
      '</div>'
    ].join('\n');
    document.body.appendChild(shortcutsModal);
    shortcutsModal.addEventListener('click', closeShortcutsModal);
  }

  function openShortcutsModal() {
    if (!shortcutsModal) createShortcutsModal();
    shortcutsModal.classList.add('active');
  }

  function closeShortcutsModal() {
    if (shortcutsModal) shortcutsModal.classList.remove('active');
  }

  // 5. Global Keyboard Listener
  window.addEventListener('keydown', function (e) {
    var tag = e.target.tagName.toLowerCase();
    var isInput = (tag === 'input' || tag === 'textarea');

    // Cmd+K or Ctrl+K
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      if (paletteBackdrop && paletteBackdrop.classList.contains('active')) {
        closePalette();
      } else {
        openPalette();
      }
      return;
    }

    if (e.key === 'Escape') {
      closePalette();
      closeShortcutsModal();
      return;
    }

    if (isInput) return;

    if (e.key === '?') {
      e.preventDefault();
      if (shortcutsModal && shortcutsModal.classList.contains('active')) {
        closeShortcutsModal();
      } else {
        openShortcutsModal();
      }
      return;
    }

    if (e.key === 'p' || e.key === 'P') {
      window.open('http://localhost:8090/', '_blank');
      return;
    }

    if (e.key === 'd' || e.key === 'D') {
      scrollToId('duel');
      return;
    }

    var num = parseInt(e.key, 10);
    if (!isNaN(num) && num >= 1 && num <= 8) {
      var presetKeys = ['ecommerce', 'agents', 'healthcare', 'orderbook', 'tracing', 'telecom', 'multilingual', 'delta'];
      var key = presetKeys[num - 1];
      if (key && window.loadPreset) {
        window.loadPreset(key);
        scrollToId('simulator');
      }
    }
  });

  // DOM ready
  document.addEventListener('DOMContentLoaded', function () {
    initTooltips();
    window.openCommandPalette = openPalette;
    window.closeCommandPalette = closePalette;
    window.openShortcutsModal = openShortcutsModal;
    window.closeShortcutsModal = closeShortcutsModal;
  });

})();
