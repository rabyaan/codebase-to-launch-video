/**
 * Demo data is invented; product capabilities are not. Numbers here should be
 * plausible, short enough to read in under a second on screen, and chosen to make
 * the product's point - a flat chart demonstrates nothing. Never paste real
 * customer records, internal metrics or anything from a production database.
 */
export const kpis = [
  { label: "Revenue", value: "$412,880", delta: "+18.2%", positive: true },
  { label: "Active teams", value: "1,204", delta: "+94", positive: true },
  { label: "Churn", value: "1.8%", delta: "-0.6pt", positive: true },
];

export const series = [
  { label: "Mon", value: 42 },
  { label: "Tue", value: 58 },
  { label: "Wed", value: 51 },
  { label: "Thu", value: 74 },
  { label: "Fri", value: 96 },
  { label: "Sat", value: 88 },
  { label: "Sun", value: 112 },
];

export const rows = [
  { name: "Northwind", plan: "Enterprise", mrr: "$14,200", status: "Healthy" },
  { name: "Lumen Labs", plan: "Growth", mrr: "$4,850", status: "Healthy" },
  { name: "Harbor Co", plan: "Growth", mrr: "$3,110", status: "At risk" },
  { name: "Fieldstone", plan: "Starter", mrr: "$980", status: "Healthy" },
];
