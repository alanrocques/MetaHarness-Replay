"use client";

import { useEffect, useMemo, useRef } from "react";
import * as d3 from "d3";
import type { IterationDetail } from "@/lib/types";

type MatrixRow = Record<string, number>;
type Matrix = Record<string, MatrixRow>;

function matrixValue(matrix: Matrix | undefined, row: string, col: string) {
  return matrix?.[row]?.[col] ?? 0;
}

function buildDisplayLabels(labels: string[]) {
  return labels.length <= 10 ? labels : [...labels.slice(0, 10), "other"];
}

function compressMatrix(matrix: Matrix | undefined, labels: string[]) {
  const displayLabels = buildDisplayLabels(labels);
  const topLabels = new Set(displayLabels.filter((label) => label !== "other"));
  const compressed: Matrix = {};

  displayLabels.forEach((row) => {
    compressed[row] = {};
    displayLabels.forEach((col) => {
      compressed[row][col] = 0;
    });
  });

  labels.forEach((row) => {
    labels.forEach((col) => {
      const nextRow = topLabels.has(row) ? row : "other";
      const nextCol = topLabels.has(col) ? col : "other";
      compressed[nextRow][nextCol] += matrixValue(matrix, row, col);
    });
  });

  return { displayLabels, matrix: compressed };
}

function renderMatrix({
  element,
  labels,
  baseline,
  current,
}: {
  element: SVGSVGElement;
  labels: string[];
  baseline: Matrix;
  current: Matrix;
}) {
  const width = 460;
  const height = 460;
  const margin = { top: 90, right: 10, bottom: 10, left: 90 };
  const innerWidth = width - margin.left - margin.right;
  const innerHeight = height - margin.top - margin.bottom;
  const cellSize = Math.min(innerWidth / labels.length, innerHeight / labels.length);

  const svg = d3.select(element);
  svg.selectAll("*").remove();
  svg.attr("viewBox", `0 0 ${width} ${height}`);

  const group = svg.append("g").attr("transform", `translate(${margin.left},${margin.top})`);
  const opacity = d3.scaleSequential(d3.interpolateRgb("#131315", "#22d3ee")).domain([0, 8]);

  labels.forEach((row, rowIndex) => {
    labels.forEach((col, colIndex) => {
      const value = matrixValue(current, row, col);
      const base = matrixValue(baseline, row, col);
      const delta = value - base;

      group
        .append("rect")
        .attr("x", colIndex * cellSize)
        .attr("y", rowIndex * cellSize)
        .attr("width", cellSize - 2)
        .attr("height", cellSize - 2)
        .attr("rx", 2)
        .attr("fill", opacity(Math.log1p(value)))
        .attr("stroke", delta > 0 && row === col ? "var(--success)" : delta < 0 ? "var(--error)" : "none")
        .attr("stroke-width", delta === 0 ? 0 : 1.5)
        .append("title")
        .text(`${row} → ${col}: ${value}`);
    });
  });

  svg
    .append("g")
    .attr("transform", `translate(${margin.left},${margin.top - 8})`)
    .selectAll("text")
    .data(labels)
    .join("text")
    .attr("x", (_, index) => index * cellSize + cellSize / 2)
    .attr("y", 0)
    .attr("fill", "var(--text-secondary)")
    .attr("font-size", 10)
    .attr("text-anchor", "start")
    .attr("transform", (_, index) => `translate(${index * cellSize + cellSize / 2},0) rotate(-40)`)
    .text((label) => label);

  svg
    .append("g")
    .attr("transform", `translate(${margin.left - 8},${margin.top})`)
    .selectAll("text")
    .data(labels)
    .join("text")
    .attr("x", 0)
    .attr("y", (_, index) => index * cellSize + cellSize / 2)
    .attr("fill", "var(--text-secondary)")
    .attr("font-size", 10)
    .attr("text-anchor", "end")
    .attr("alignment-baseline", "middle")
    .text((label) => label);
}

function MatrixFigure({
  title,
  baselineMatrix,
  currentMatrix,
  labels,
}: {
  title: string;
  baselineMatrix: Matrix;
  currentMatrix: Matrix;
  labels: string[];
}) {
  const ref = useRef<SVGSVGElement>(null);

  useEffect(() => {
    if (!ref.current) return;
    renderMatrix({
      element: ref.current,
      labels,
      baseline: baselineMatrix,
      current: currentMatrix,
    });
  }, [baselineMatrix, currentMatrix, labels]);

  return (
    <div className="panel">
      <p className="text-xs uppercase tracking-[0.16em] text-[var(--text-secondary)]">{title}</p>
      <svg ref={ref} className="mt-4 w-full" role="img" aria-label={`${title} confusion matrix`} />
    </div>
  );
}

export function ConfusionMatrixPair({
  baseline,
  current,
  classLabels,
}: {
  baseline: IterationDetail;
  current: IterationDetail;
  classLabels: string[];
}) {
  const compressed = useMemo(() => {
    const baselineCompressed = compressMatrix(baseline.score.confusion_matrix, classLabels);
    const currentCompressed = compressMatrix(current.score.confusion_matrix, classLabels);
    return {
      labels: baselineCompressed.displayLabels,
      baselineMatrix: baselineCompressed.matrix,
      currentMatrix: currentCompressed.matrix,
    };
  }, [baseline, classLabels, current]);

  return (
    <section className="space-y-4">
      <div className="flex flex-col gap-2">
        <p className="text-xs uppercase tracking-[0.16em] text-[var(--text-secondary)]">Confusion Matrices</p>
        <h2 className="text-2xl font-semibold text-[var(--text-primary)]">
          Baseline confusion versus the current rewrite
        </h2>
        <p className="max-w-3xl text-sm leading-6 text-[var(--text-secondary)]">
          Green outlines show cells that improved from baseline. Red outlines mark regressions. By
          convergence, the right-hand matrix collapses toward the diagonal.
        </p>
      </div>
      <div className="grid gap-6 xl:grid-cols-2">
        <MatrixFigure
          title="Baseline"
          baselineMatrix={compressed.baselineMatrix}
          currentMatrix={compressed.baselineMatrix}
          labels={compressed.labels}
        />
        <MatrixFigure
          title={`Iteration ${current.index}`}
          baselineMatrix={compressed.baselineMatrix}
          currentMatrix={compressed.currentMatrix}
          labels={compressed.labels}
        />
      </div>
    </section>
  );
}
