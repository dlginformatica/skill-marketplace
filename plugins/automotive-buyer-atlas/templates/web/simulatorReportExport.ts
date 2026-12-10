/** Atlante Elettromobile — stampa A4 e PDF vettoriale interamente client-side. */

import type { SimulatorReportDocument } from "./simulatorReport";
import { jsPDF } from "jspdf";

const escapeHtml = (value: string) => value.replace(/[&<>"']/g, (character) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;",
}[character] ?? character));

export function renderSimulatorReportHtml(report: SimulatorReportDocument) {
  const sections = report.sections.map((section) => `
    <section>
      <h2>${escapeHtml(section.title)}</h2>
      ${section.paragraphs?.map((paragraph) => `<p>${escapeHtml(paragraph)}</p>`).join("") ?? ""}
      ${section.rows ? `<dl>${section.rows.map((row) => `<div><dt>${escapeHtml(row.label)}</dt><dd>${escapeHtml(row.value)}${row.note ? `<small>${escapeHtml(row.note)}</small>` : ""}</dd></div>`).join("")}</dl>` : ""}
      ${section.table ? `<table><thead><tr>${section.table.columns.map((column) => `<th>${escapeHtml(column)}</th>`).join("")}</tr></thead><tbody>${section.table.rows.map((row) => `<tr>${row.map((cell) => `<td>${escapeHtml(cell)}</td>`).join("")}</tr>`).join("")}</tbody></table>` : ""}
    </section>`).join("");
  return `<!doctype html><html lang="it"><head><meta charset="utf-8"><title>${escapeHtml(report.title)}</title><style>
    @page{size:A4;margin:16mm 14mm 18mm}*{box-sizing:border-box}body{font:10pt Arial,sans-serif;color:#181817;margin:0}header{border-bottom:2px solid #e43b2f;padding-bottom:8mm;margin-bottom:8mm}h1{font-size:24pt;line-height:1;margin:0 0 3mm}header p{margin:1mm 0;color:#555}h2{font-size:13pt;text-transform:uppercase;border-left:3px solid #e43b2f;padding-left:3mm;margin:8mm 0 3mm;break-after:avoid}dl{margin:0}dl div{display:grid;grid-template-columns:42% 58%;border-bottom:.2mm solid #ddd;padding:2mm 0;break-inside:avoid}dt{color:#555}dd{margin:0;font-weight:700}dd small{display:block;font-weight:400;color:#666}table{width:100%;border-collapse:collapse;font-size:8.5pt;margin-top:3mm}thead{display:table-header-group}tr{break-inside:avoid}th,td{border:.2mm solid #bbb;padding:1.8mm;text-align:left;vertical-align:top}th{background:#eee}footer{margin-top:10mm;border-top:.2mm solid #bbb;padding-top:4mm;font-size:8pt;color:#555}ul{padding-left:5mm}.sources a{color:#181817;overflow-wrap:anywhere}@media print{button{display:none}}
  </style></head><body><header><h1>${escapeHtml(report.title)}</h1><p>${escapeHtml(report.subtitle)}</p><p>Generato: ${escapeHtml(new Date(report.generatedAt).toLocaleString("it-IT"))}</p>${report.status.map((item) => `<p><b>${escapeHtml(item.label)}:</b> ${escapeHtml(item.value)}</p>`).join("")}</header>${sections}<section class="sources"><h2>Fonti</h2><ol>${report.sources.map((source) => `<li><b>${escapeHtml(source.label)}</b>${source.asOf ? ` · ${escapeHtml(source.asOf)}` : ""}${source.status ? ` · ${escapeHtml(source.status)}` : ""}<br><a href="${escapeHtml(source.url)}">${escapeHtml(source.url)}</a></li>`).join("")}</ol></section><footer><b>Avvertenze</b><ul>${report.warnings.map((warning) => `<li>${escapeHtml(warning)}</li>`).join("")}</ul></footer></body></html>`;
}

export function printSimulatorReport(report: SimulatorReportDocument) {
  const popup = window.open("", "_blank", "width=900,height=1100");
  if (!popup) throw new Error("Il browser ha bloccato la finestra di stampa");
  popup.opener = null;
  popup.document.open();
  popup.document.write(renderSimulatorReportHtml(report));
  popup.document.close();
  popup.focus();
  window.setTimeout(() => popup.print(), 250);
}

export function createSimulatorReportPdf(report: SimulatorReportDocument) {
  const pdf = new jsPDF({ unit: "mm", format: "a4", orientation: "portrait", compress: true });
  pdf.setProperties({ title: report.title, subject: report.subtitle, author: "Manus AI — Automotive Buyer Atlas", creator: "Automotive Buyer Atlas" });
  const pageWidth = 210, pageHeight = 297, margin = 15, usable = pageWidth - margin * 2;
  let y = margin;
  const ensure = (height: number) => { if (y + height > pageHeight - margin) { pdf.addPage(); y = margin; } };
  const text = (value: string, size = 9, bold = false, indent = 0) => {
    pdf.setFont("helvetica", bold ? "bold" : "normal"); pdf.setFontSize(size);
    const lines = pdf.splitTextToSize(value, usable - indent);
    ensure(lines.length * (size * 0.42) + 2); pdf.text(lines, margin + indent, y); y += lines.length * (size * 0.42) + 2;
  };
  pdf.setTextColor(228, 59, 47); text(report.title, 20, true); pdf.setTextColor(24, 24, 23);
  text(report.subtitle, 10, true); text(`Generato: ${new Date(report.generatedAt).toLocaleString("it-IT")}`, 8);
  report.status.forEach((item) => text(`${item.label}: ${item.value}`, 8));
  y += 3;
  for (const section of report.sections) {
    ensure(14); pdf.setDrawColor(228, 59, 47); pdf.setLineWidth(0.8); pdf.line(margin, y - 1, margin, y + 6);
    text(section.title.toUpperCase(), 12, true, 3);
    section.paragraphs?.forEach((paragraph) => text(paragraph));
    section.rows?.forEach((row) => { text(`${row.label}: ${row.value}`, 9, true); if (row.note) text(row.note, 8, false, 3); });
    if (section.table) {
      const columnWidth = usable / section.table.columns.length;
      const drawRow = (cells: string[], header = false) => {
        const wrapped = cells.map((cell) => pdf.splitTextToSize(cell, columnWidth - 3));
        const height = Math.max(...wrapped.map((lines) => lines.length)) * 3.6 + 3;
        ensure(height);
        cells.forEach((_, index) => { const x = margin + index * columnWidth; const shade = header ? 235 : 255; pdf.setFillColor(shade, shade, shade); pdf.rect(x, y, columnWidth, height, header ? "FD" : "S"); pdf.setFont("helvetica", header ? "bold" : "normal"); pdf.setFontSize(7); pdf.text(wrapped[index], x + 1.5, y + 3); });
        y += height;
      };
      drawRow(section.table.columns, true); section.table.rows.forEach((row) => drawRow(row)); y += 3;
    }
  }
  text("FONTI", 12, true); report.sources.forEach((source) => { text(`${source.label}${source.asOf ? ` · ${source.asOf}` : ""}${source.status ? ` · ${source.status}` : ""}`, 8, true); text(source.url, 7); });
  text("AVVERTENZE", 12, true); report.warnings.forEach((warning) => text(`- ${warning}`, 8));
  return pdf;
}

export async function exportSimulatorReportPdf(report: SimulatorReportDocument) {
  const pdf = createSimulatorReportPdf(report);
  pdf.save(report.fileName);
}
