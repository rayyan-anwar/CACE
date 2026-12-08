// Copyright (c) 2026 Rayyan Anwar
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";
import vm from "node:vm";

const source = await readFile(new URL("../web/app.js", import.meta.url), "utf8");
const start = source.indexOf("async function gpuBenchmark(");
const end = source.indexOf("\nfunction renderResults(", start);
assert.ok(start >= 0 && end > start, "gpuBenchmark function must remain available for timeout tests");
const functionSource = source.slice(start, end);

function loadBenchmark({ gpu, secure = true }) {
  const context = {
    navigator: { gpu },
    isSecureContext: secure,
    Date,
    Promise,
    Error,
    setTimeout,
    clearTimeout,
    Float32Array,
    performance,
    activeGpuCancel: null,
  };
  const benchmark = vm.runInNewContext(`${functionSource}; const run = gpuBenchmark; run.cancel = () => activeGpuCancel?.(); run;`, context);
  return benchmark;
}

test("WebGPU adapter initialization obeys the hard deadline", async () => {
  const benchmark = loadBenchmark({ gpu: { requestAdapter: () => new Promise(() => {}) } });
  await assert.rejects(benchmark(16, 1, 10), /WebGPU benchmark timed out/);
});

test("late WebGPU device creation is destroyed after initialization timeout", async () => {
  let destroyed = false;
  const device = { destroy() { destroyed = true; } };
  const adapter = {
    limits: { maxBufferSize: 1024 * 1024 },
    requestDevice() {
      return new Promise(resolve => setTimeout(() => resolve(device), 35));
    },
  };
  const benchmark = loadBenchmark({ gpu: { requestAdapter: async () => adapter } });
  await assert.rejects(benchmark(16, 1, 10), /WebGPU benchmark timed out/);
  await new Promise(resolve => setTimeout(resolve, 50));
  assert.equal(destroyed, true, "a device resolving after timeout must be released");
});

test("WebGPU reports unsupported contexts without attempting adapter creation", async () => {
  let requested = false;
  const benchmark = loadBenchmark({
    secure: false,
    gpu: { requestAdapter() { requested = true; } },
  });
  await assert.rejects(benchmark(16, 1, 10), /WebGPU is not available/);
  assert.equal(requested, false);
});


test("WebGPU benchmark can be cancelled while waiting for an adapter", async () => {
  const benchmark = loadBenchmark({ gpu: { requestAdapter: () => new Promise(() => {}) } });
  const pending = benchmark(16, 1, 1000);
  await new Promise(resolve => setTimeout(resolve, 0));
  benchmark.cancel();
  await assert.rejects(pending, /Benchmark cancelled by user/);
});
