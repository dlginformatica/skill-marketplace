import { describe, expect, it } from "vitest";
import { calculateFinance } from "./finance";
import { buildFinancialSimulatorReport, buildUsageSimulatorReport, validateSimulatorReport } from "./simulatorReport";
import { createDefaultEnergyPriceSnapshot } from "./energyPriceFeed";
import { simulateAnnualVehicleCost, STANDARD_ELECTRIC_CLIMATE_FACTORS, STANDARD_FUEL_CLIMATE_FACTORS } from "./vehicleOperatingCost";
import { createSimulatorReportPdf, renderSimulatorReportHtml } from "./simulatorReportExport";

const financeInput = { price: 42690, commercialDiscount: 1000, publicIncentive: 0, localIncentive: 0, tradeIn: 0, downPayment: 10000, financedFees: 450, upfrontFees: 16, monthlyFees: 4.5, tan: 6.99, paymentCount: 60, balloon: 0, balloonDueMonth: 60 };

describe("report simulatori", () => {
  it("costruisce un report finanziario completo e validabile", () => {
    const report = buildFinancialSimulatorReport({
      generatedAt: "2026-08-26T12:00:00.000Z",
      vehicle: { id: "xpeng-g6-my26-lr", label: "XPeng G6 Long Range", modelYear: "2026", market: "IT" },
      financeInput,
      financeResult: calculateFinance(financeInput),
      annualKm: 36394,
      ownershipYears: 5,
      ownershipComparison: null,
      commercialStatus: "CACHE VERIFICATA",
      commercialAttemptedAt: "26/08/2026, 14:00",
      commercialSources: [{ label: "XPeng Italia", url: "https://www.xpengitalia.it/g6", asOf: "2026-08-26", status: "cached" }],
      manualOverrideCount: 1,
    });
    expect(validateSimulatorReport(report)).toEqual([]);
    expect(report.sections.some((section) => section.id === "amortization")).toBe(true);
    expect(report.warnings.join(" ")).toContain("modificati manualmente");
    expect(report.fileName).toMatch(/^simulatore-finanziario-.+\.pdf$/);
  });

  it("rende HTML A4 escapando contenuto e preservando fonti", () => {
    const report = buildFinancialSimulatorReport({
      generatedAt: "2026-08-26T12:00:00.000Z",
      vehicle: { id: "test", label: "Auto <test>" }, financeInput, financeResult: calculateFinance(financeInput), annualKm: 10000, ownershipYears: 3, ownershipComparison: null,
      commercialStatus: "LIVE", commercialAttemptedAt: "ora", commercialSources: [{ label: "Fonte", url: "https://example.com/?a=1&b=2" }], manualOverrideCount: 0,
    });
    const html = renderSimulatorReportHtml(report);
    expect(html).toContain("@page{size:A4");
    expect(html).toContain("Auto &lt;test&gt;");
    expect(html).toContain("a=1&amp;b=2");
    expect(html).not.toContain("Auto <test>");
  });

  it("costruisce il report d’impiego con prezzi, fonti e confronto", () => {
    const scenario = { label: "Scenario standard", routes: [{ id: "r", label: "Percorso", tripDistanceKm: 50, tripsPerMonth: 20, roadShares: { urban: .3, extraUrban: .5, motorway: .2 }, bevPublicChargeShare: .2, phevDestinationRechargeShare: 0 }], electricClimateFactors: [...STANDARD_ELECTRIC_CLIMATE_FACTORS], fuelClimateFactors: [...STANDARD_FUEL_CLIMATE_FACTORS], trafficFactor: 1, payloadFactor: 1, auxiliaryFactor: 1, energy: { pvSystemKwp: 7.8, householdLoadKwhMonthly: 350, householdDaylightShare: .42, carDaylightChargingShare: .35, storageCapacityKwh: 20, storageUsableShare: .9, storageRoundTripEfficiency: .86, storageCyclesPerDay: .75, homeElectricityPricePerKwh: .3163, pvOpportunityCostPerKwh: .08, storageThroughputCostPerKwh: .05, publicMix: { acShare: .05, dcShare: .15, hpcShare: .8, acPricePerKwh: .67, dcPricePerKwh: .75, hpcPricePerKwh: .8, subscriptionMonthlyCost: 0 }, petrolRoadPricePerLitre: 2, petrolMotorwayPricePerLitre: 2.1, dieselRoadPricePerLitre: 1.9, dieselMotorwayPricePerLitre: 2, fuelBoughtOnMotorwayShare: .1 } };
    const profile = { id: "bev", label: "BEV test", powertrain: "bev" as const, electricKwhPer100Km: { urban: 15, extraUrban: 17, motorway: 22 }, homeChargeEfficiency: .92, publicChargeEfficiency: .94, maintenancePerKm: .025, tyresPerKm: .02, insuranceAnnual: 900, roadTaxAnnual: 0, otherAnnual: 0, depreciationAnnual: 5000 };
    const result = simulateAnnualVehicleCost(profile, scenario);
    const report = buildUsageSimulatorReport({ generatedAt: "2026-08-26T12:00:00.000Z", activeResult: result, results: [result], scenario, priceSnapshot: createDefaultEnergyPriceSnapshot(), manualOverrideCount: 0, includeDepreciation: false });
    expect(validateSimulatorReport(report)).toEqual([]);
    expect(report.sections.some((section) => section.id === "price-provenance")).toBe(true);
    expect(report.sections.some((section) => section.id === "monthly")).toBe(true);
  });

  it("genera un PDF A4 vettoriale valido e multipagina", () => {
    const base = buildFinancialSimulatorReport({
      generatedAt: "2026-08-26T12:00:00.000Z",
      vehicle: { id: "xpeng-g6-my26-lr", label: "XPeng G6 Long Range", modelYear: "2026", market: "IT" },
      financeInput, financeResult: calculateFinance(financeInput), annualKm: 36394, ownershipYears: 5, ownershipComparison: null,
      commercialStatus: "CACHE VERIFICATA", commercialAttemptedAt: "26/08/2026, 14:00", commercialSources: [{ label: "XPeng Italia", url: "https://www.xpengitalia.it/g6", asOf: "2026-08-26", status: "cached" }], manualOverrideCount: 1,
    });
    const report = { ...base, sections: [...base.sections, ...base.sections, ...base.sections] };
    const pdf = createSimulatorReportPdf(report);
    const bytes = new Uint8Array(pdf.output("arraybuffer"));
    expect(new TextDecoder().decode(bytes.slice(0, 8))).toMatch(/^%PDF-/);
    expect(bytes.byteLength).toBeGreaterThan(5000);
    expect(pdf.getNumberOfPages()).toBeGreaterThan(1);
    expect(new TextDecoder().decode(bytes)).toContain("/Title (Simulatore finanziario");
  });
});
