/**
 * Atlante Elettromobile — documento canonico per stampa/PDF simulatori.
 * Dati e provenienza sono separati dal rendering per test e riuso nella skill.
 */

import { euro, percent, type FinanceInput, type FinanceResult } from "./finance";
import type { OwnershipComparisonResult } from "./ownershipComparison";
import type { AnnualOperatingResult, UsageScenario } from "./vehicleOperatingCost";
import type { EnergyPriceSnapshot } from "./energyPriceFeed";

export type SimulatorReportSource = {
  label: string;
  url: string;
  asOf?: string;
  status?: string;
};

export type SimulatorReportSection = {
  id: string;
  title: string;
  rows?: Array<{ label: string; value: string; note?: string }>;
  table?: { columns: string[]; rows: string[][] };
  paragraphs?: string[];
};

export type SimulatorReportDocument = {
  schemaVersion: 1;
  reportType: "financial" | "usage";
  title: string;
  subtitle: string;
  generatedAt: string;
  fileName: string;
  vehicle: { id: string; label: string; modelYear?: string; market?: string };
  status: Array<{ label: string; value: string }>;
  sections: SimulatorReportSection[];
  sources: SimulatorReportSource[];
  warnings: string[];
};

export type FinancialReportInput = {
  generatedAt: string;
  vehicle: SimulatorReportDocument["vehicle"];
  financeInput: FinanceInput;
  financeResult: FinanceResult;
  annualKm: number;
  ownershipYears: number;
  ownershipComparison: OwnershipComparisonResult | null;
  commercialStatus: string;
  commercialAttemptedAt: string;
  commercialSources: SimulatorReportSource[];
  manualOverrideCount: number;
};

export type UsageReportInput = {
  generatedAt: string;
  activeResult: AnnualOperatingResult;
  results: AnnualOperatingResult[];
  scenario: UsageScenario;
  priceSnapshot: EnergyPriceSnapshot;
  manualOverrideCount: number;
  includeDepreciation: boolean;
};

const integer = (value: number) => new Intl.NumberFormat("it-IT", { maximumFractionDigits: 0 }).format(value);

function safeFilePart(value: string) {
  return value.normalize("NFKD").replace(/[^a-zA-Z0-9]+/g, "-").replace(/^-|-$/g, "").toLowerCase();
}

export function buildFinancialSimulatorReport(input: FinancialReportInput): SimulatorReportDocument {
  const { financeInput: plan, financeResult: result, ownershipComparison } = input;
  const totalKm = input.annualKm * input.ownershipYears;
  const warnings = [
    "Simulazione matematica informativa: non costituisce preventivo, offerta vincolante o approvazione del credito.",
    "Nel TCO il capitale pagato non viene sommato alla svalutazione; il fabbisogno di cassa è mostrato separatamente.",
  ];
  if (result.error) warnings.unshift(result.error);
  if (input.manualOverrideCount > 0) warnings.push(`${input.manualOverrideCount} campi commerciali sono stati modificati manualmente.`);
  if (!ownershipComparison) warnings.push("Confronto TCO non disponibile: completare il calcolo di tutti i profili nel simulatore d’impiego.");

  const sections: SimulatorReportSection[] = [
    {
      id: "scenario",
      title: "Scenario e parametri",
      rows: [
        { label: "Prezzo vettura", value: euro(plan.price) },
        { label: "Sconto commerciale", value: euro(plan.commercialDiscount) },
        { label: "Incentivi pubblici/locali", value: euro(plan.publicIncentive + plan.localIncentive) },
        { label: "Permuta", value: euro(plan.tradeIn) },
        { label: "Anticipo", value: euro(plan.downPayment) },
        { label: "Durata", value: `${plan.paymentCount} mesi` },
        { label: "TAN", value: percent(plan.tan) },
        { label: "Maxi-rata", value: euro(plan.balloon) },
        { label: "Percorrenza", value: `${integer(input.annualKm)} km/anno` },
        { label: "Orizzonte", value: `${input.ownershipYears} anni · ${integer(totalKm)} km` },
      ],
    },
    {
      id: "finance-results",
      title: "Risultati finanziari",
      rows: [
        { label: "Prezzo netto", value: euro(result.netPrice) },
        { label: "Capitale finanziato", value: euro(result.principal) },
        { label: "Rata con spese", value: euro(result.monthlyOutflow, 2) },
        { label: "Costo del credito", value: euro(result.financingCost) },
        { label: "Esborso monetario", value: euro(result.cashOutlay) },
        { label: "Costo economico con permuta", value: euro(result.economicOutlay) },
        { label: "TAEG matematico stimato", value: percent(result.estimatedTaeg) },
      ],
    },
    {
      id: "amortization",
      title: "Riepilogo annuale del finanziamento",
      table: {
        columns: ["Anno", "Pagato", "Capitale", "Interessi", "Residuo"],
        rows: result.schedule.map((row) => [String(row.year), euro(row.paid), euro(row.principal), euro(row.interest), euro(row.endingBalance)]),
      },
    },
  ];

  if (ownershipComparison) {
    sections.push({
      id: "ownership",
      title: "Costo complessivo di possesso",
      rows: [
        { label: "TCO auto selezionata", value: euro(ownershipComparison.selected.totalOwnershipCost) },
        { label: "Fabbisogno di cassa", value: euro(ownershipComparison.selected.cashRequired) },
        { label: "Media mensile TCO", value: euro(ownershipComparison.selected.averageMonthlyCost, 2) },
        { label: "Costo per km", value: `${euro(ownershipComparison.selected.costPerKm, 3)}/km` },
      ],
      table: {
        columns: ["Confronto", "Prezzo", "TCO", "Delta auto selezionata"],
        rows: ownershipComparison.benchmarks.map((item) => [
          item.label,
          euro(item.purchasePrice),
          euro(item.totalOwnershipCost),
          item.selectedSavingVsThis >= 0 ? `Risparmio ${euro(item.selectedSavingVsThis)}` : `Maggior costo ${euro(Math.abs(item.selectedSavingVsThis))}`,
        ]),
      },
    });
  }

  return {
    schemaVersion: 1,
    reportType: "financial",
    title: "Simulatore finanziario e confronto TCO",
    subtitle: `${input.vehicle.label} · ${integer(input.annualKm)} km/anno · ${input.ownershipYears} anni`,
    generatedAt: input.generatedAt,
    fileName: `simulatore-finanziario-${safeFilePart(input.vehicle.label)}-${input.generatedAt.slice(0, 10)}.pdf`,
    vehicle: input.vehicle,
    status: [
      { label: "Dati commerciali", value: input.commercialStatus },
      { label: "Ultimo tentativo", value: input.commercialAttemptedAt },
      { label: "Override manuali", value: String(input.manualOverrideCount) },
    ],
    sections,
    sources: input.commercialSources,
    warnings,
  };
}

export function buildUsageSimulatorReport(input: UsageReportInput): SimulatorReportDocument {
  const observations = Object.values(input.priceSnapshot.observations);
  const sources = Array.from(new Map(observations.map((item) => [item.sourceUrl, {
    label: item.sourceName,
    url: item.sourceUrl,
    asOf: item.asOf,
    status: item.status,
  }])).values());
  const powertrain = (value: string) => ({ bev: "FULL EV", full_hybrid: "FULL HYBRID", phev: "PLUG-IN", diesel: "DIESEL" }[value] ?? value);
  const warnings = [
    "Modello parametrico: consumi, assicurazione, manutenzione, bollo e svalutazione devono essere verificati per la vettura specifica.",
    "I prezzi in cache, obsoleti o modificati manualmente sono dichiarati; il report non rappresenta una tariffa garantita.",
  ];
  if (input.manualOverrideCount > 0) warnings.push(`${input.manualOverrideCount} prezzi energetici sono stati modificati manualmente.`);
  if (input.priceSnapshot.errors.length > 0) warnings.push(...input.priceSnapshot.errors);
  const energy = input.scenario.energy;
  return {
    schemaVersion: 1,
    reportType: "usage",
    title: "Simulatore del costo d’impiego",
    subtitle: `${input.activeResult.vehicle.label} · ${integer(input.activeResult.distanceKm)} km/anno`,
    generatedAt: input.generatedAt,
    fileName: `simulatore-impiego-${safeFilePart(input.activeResult.vehicle.label)}-${input.generatedAt.slice(0, 10)}.pdf`,
    vehicle: { id: input.activeResult.vehicle.id, label: input.activeResult.vehicle.label },
    status: [
      { label: "Scenario", value: input.scenario.label },
      { label: "Prezzi energia", value: input.priceSnapshot.status.toUpperCase() },
      { label: "Tentativo aggiornamento", value: new Date(input.priceSnapshot.attemptedAt).toLocaleString("it-IT") },
      { label: "Override manuali", value: String(input.manualOverrideCount) },
    ],
    sections: [
      {
        id: "routes",
        title: "Percorsi dello scenario",
        table: {
          columns: ["Percorso", "Km/viaggio", "Viaggi/mese", "Km/mese", "Quota pubblica BEV"],
          rows: input.scenario.routes.map((route) => [route.label, integer(route.tripDistanceKm), String(route.tripsPerMonth), integer(route.tripDistanceKm * route.tripsPerMonth), `${Math.round(route.bevPublicChargeShare * 100)}%`]),
        },
      },
      {
        id: "energy-system",
        title: "Casa, energia e carburanti",
        rows: [
          { label: "Fotovoltaico", value: `${energy.pvSystemKwp.toLocaleString("it-IT")} kWp` },
          { label: "Accumulo", value: `${energy.storageCapacityKwh.toLocaleString("it-IT")} kWh` },
          { label: "Carico domestico", value: `${integer(energy.householdLoadKwhMonthly)} kWh/mese` },
          { label: "Rete domestica", value: `${euro(energy.homeElectricityPricePerKwh, 4)}/kWh` },
          { label: "Ricarica AC / DC / HPC", value: `${euro(energy.publicMix.acPricePerKwh, 2)} / ${euro(energy.publicMix.dcPricePerKwh, 2)} / ${euro(energy.publicMix.hpcPricePerKwh, 2)} per kWh` },
          { label: "Benzina strada / autostrada", value: `${euro(energy.petrolRoadPricePerLitre, 3)} / ${euro(energy.petrolMotorwayPricePerLitre, 3)} per litro` },
          { label: "Gasolio strada / autostrada", value: `${euro(energy.dieselRoadPricePerLitre, 3)} / ${euro(energy.dieselMotorwayPricePerLitre, 3)} per litro` },
        ],
      },
      {
        id: "price-provenance",
        title: "Prezzi e provenienza",
        table: {
          columns: ["Dato", "Valore", "Fonte", "Data", "Stato"],
          rows: observations.map((item) => [item.key, `${item.value.toLocaleString("it-IT", { maximumFractionDigits: 4 })} ${item.unit}`, item.sourceName, new Date(item.asOf).toLocaleDateString("it-IT"), item.status]),
        },
      },
      {
        id: "comparison",
        title: "Confronto annuale multi-auto",
        table: {
          columns: ["Vettura", "Alimentazione", "Energia", "Cassa", "TCO", "Cassa/km"],
          rows: input.results.map((item) => [item.vehicle.label, powertrain(item.vehicle.powertrain), euro(item.energyCost), euro(item.totalCashCost), euro(item.totalOwnershipCost), `${euro(item.costPerKmCash, 3)}/km`]),
        },
      },
      {
        id: "monthly",
        title: `Dettaglio mensile · ${input.activeResult.vehicle.label}`,
        table: {
          columns: ["Mese", "Energia", "Manut.+gomme", "Fissi", "Cassa", "TCO"],
          rows: input.activeResult.months.map((month, index) => [String(index + 1).padStart(2, "0"), euro(month.electricityCost + month.fuelCost), euro(month.maintenanceCost + month.tyresCost), euro(month.fixedCost), euro(month.totalCashCost), euro(month.totalOwnershipCost)]),
        },
      },
    ],
    sources,
    warnings,
  };
}

export function validateSimulatorReport(document: SimulatorReportDocument) {
  const errors: string[] = [];
  if (!document.title || !document.vehicle.id || !document.generatedAt) errors.push("Metadati obbligatori mancanti");
  if (document.sections.length === 0) errors.push("Nessuna sezione nel report");
  if (document.sources.length === 0) errors.push("Nessuna fonte dichiarata");
  if (!document.fileName.endsWith(".pdf")) errors.push("Nome file PDF non valido");
  return errors;
}
