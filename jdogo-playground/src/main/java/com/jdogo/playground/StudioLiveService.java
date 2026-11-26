package com.jdogo.playground;

import java.time.Instant;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.atomic.AtomicBoolean;

/**
 * Re-measures every built-in case with the encoders in this build, so the studio never shows
 * numbers from an older build. Runs in the background; the page polls {@link #snapshot()}.
 *
 * <p>Model accuracy is not measured here: that needs paid model calls and comes from the recorded runs.
 */
final class StudioLiveService {

    /** The large table used for the speed comparison. */
    static final String SPEED_CASE = "t_flat_2000";
    static final int SPEED_REPEATS = 3;

    record FormatLive(String label, boolean ok, boolean roundTrip, int bytes, int gzip, int cl100k, int o200k) {}

    record CaseLive(String id, String group, String title, String set, Map<String, FormatLive> formats) {}

    record SpeedLive(String label, int bytes, Double encodeUs, Double decodeUs) {}

    record Snapshot(String state, int done, int total, String startedAt, String finishedAt, long durationMs,
                    String error, List<CaseLive> transfer, Map<String, Object> speed) {}

    private final ComparisonService comparison;
    private final Object lock;
    private final AtomicBoolean running = new AtomicBoolean(false);
    private volatile Snapshot snapshot = new Snapshot("idle", 0, ComparisonCases.all().size(), null, null, 0, null, null, null);
    /** The last complete measurement, kept while a new one runs. */
    private volatile Snapshot lastComplete;

    StudioLiveService(ComparisonService comparison, Object comparisonLock) {
        this.comparison = comparison;
        this.lock = comparisonLock;
    }

    /** Current progress, plus the last complete measurement once there is one. */
    Snapshot snapshot() {
        Snapshot s = snapshot;
        Snapshot c = lastComplete;
        if (c != null && !"ready".equals(s.state())) {
            return new Snapshot(s.state(), s.done(), s.total(), c.startedAt(), c.finishedAt(), c.durationMs(), s.error(), c.transfer(), c.speed());
        }
        return s;
    }

    /** Start a measurement in the background unless one is already running. Returns false if one was. */
    boolean refreshAsync() {
        if (!running.compareAndSet(false, true)) {
            return false;
        }
        Thread t = new Thread(this::measure, "studio-live-measure");
        t.setDaemon(true);
        t.start();
        return true;
    }

    private void measure() {
        List<ComparisonCases.Case> cases = ComparisonCases.all();
        Instant start = Instant.now();
        List<CaseLive> out = new ArrayList<>(cases.size());
        try {
            for (int i = 0; i < cases.size(); i++) {
                snapshot = new Snapshot("running", i, cases.size(), start.toString(), null, 0, null, null, null);
                ComparisonCases.Case c = cases.get(i);
                ComparisonService.CaseResult r;
                synchronized (lock) {
                    r = comparison.run(c.id(), c.group(), c.title(), c.description(), ComparisonCases.toJson(c.data().get()), false);
                }
                Map<String, FormatLive> formats = new LinkedHashMap<>();
                for (ComparisonService.FormatResult f : r.formats) {
                    formats.put(f.id, new FormatLive(f.label, f.encodeOk,
                            f.encodeOk && f.decodeOk && f.lossless && f.orderKept, f.bytes, f.gzipBytes, f.tokensCl100k, f.tokensO200k));
                }
                out.add(new CaseLive(c.id(), c.group(), c.title(), c.set(), formats));
            }
            snapshot = new Snapshot("running", cases.size(), cases.size(), start.toString(), null, 0, null, null, null);
            Map<String, Object> speed = measureSpeed();
            Instant end = Instant.now();
            Snapshot done = new Snapshot("ready", cases.size(), cases.size(), start.toString(), end.toString(),
                    end.toEpochMilli() - start.toEpochMilli(), null, out, speed);
            lastComplete = done;
            snapshot = done;
        } catch (Exception e) {
            snapshot = new Snapshot("failed", out.size(), cases.size(), start.toString(), null, 0,
                    e.getClass().getSimpleName() + ": " + e.getMessage(), null, null);
        } finally {
            running.set(false);
        }
    }

    /** Full-mode timings on one large table, median of a few runs. Under 1 µs means the harness didn't time it. */
    private Map<String, Object> measureSpeed() throws Exception {
        ComparisonCases.Case c = ComparisonCases.find(SPEED_CASE).orElseThrow();
        String json = ComparisonCases.toJson(c.data().get());
        Map<String, List<double[]>> samples = new LinkedHashMap<>();
        Map<String, ComparisonService.FormatResult> last = new LinkedHashMap<>();
        for (int i = 0; i < SPEED_REPEATS; i++) {
            ComparisonService.CaseResult r;
            synchronized (lock) {
                r = comparison.run(c.id(), c.group(), c.title(), c.description(), json, true);
            }
            for (ComparisonService.FormatResult f : r.formats) {
                samples.computeIfAbsent(f.id, k -> new ArrayList<>()).add(new double[] {f.encodeUs, f.decodeUs});
                last.put(f.id, f);
            }
        }
        Map<String, SpeedLive> formats = new LinkedHashMap<>();
        for (Map.Entry<String, List<double[]>> e : samples.entrySet()) {
            double enc = median(e.getValue(), 0);
            double dec = median(e.getValue(), 1);
            ComparisonService.FormatResult f = last.get(e.getKey());
            formats.put(e.getKey(), new SpeedLive(f.label, f.bytes, enc >= 1 ? enc : null, dec >= 1 ? dec : null));
        }
        Map<String, Object> speed = new LinkedHashMap<>();
        speed.put("caseId", SPEED_CASE);
        speed.put("repeats", SPEED_REPEATS);
        speed.put("formats", formats);
        return speed;
    }

    private static double median(List<double[]> rows, int col) {
        double[] v = rows.stream().mapToDouble(r -> r[col]).sorted().toArray();
        return v.length == 0 ? 0 : v[v.length / 2];
    }
}
