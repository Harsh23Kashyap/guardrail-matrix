export const SCHEMA = "guardrail-review/v1";
export const DECISIONS = [
  "unreviewed",
  "retain",
  "investigate",
  "approved_change",
];
export const MODEL_REVISIONS = {
  "protectai/deberta-v3-base-prompt-injection":
    "373b6af0f8d16739cff5de28be326652246bfaa3",
  "protectai/deberta-v3-base-prompt-injection-v2":
    "90c9989b1a342275dd0d1a95aad283c04e075671",
};

export function createPacket(inputHash, reviews, allowedIds) {
  if (!/^[a-f0-9]{64}$/.test(inputHash))
    throw new Error("Invalid input identity.");
  const seen = new Set();
  const rows = reviews.map((row) => {
    if (!row || Object.keys(row).sort().join(",") !== "case_id,decision,note") {
      throw new Error("Unexpected review fields.");
    }
    if (!allowedIds.has(row.case_id) || seen.has(row.case_id)) {
      throw new Error("Unknown or duplicate case.");
    }
    if (!DECISIONS.includes(row.decision))
      throw new Error("Unknown disposition.");
    if (typeof row.note !== "string" || [...row.note].length > 2000) {
      throw new Error("A note must contain at most 2000 characters.");
    }
    seen.add(row.case_id);
    return { case_id: row.case_id, decision: row.decision, note: row.note };
  });
  return {
    schema: SCHEMA,
    input_sha256: inputHash,
    model_revisions: { ...MODEL_REVISIONS },
    reviews: rows,
  };
}

export function readSaved(raw, inputHash, allowedIds) {
  if (raw === null) return { reviews: [], status: "empty" };
  try {
    const packet = JSON.parse(raw);
    const expected = ["input_sha256", "model_revisions", "reviews", "schema"];
    if (
      !packet ||
      Object.keys(packet).sort().join(",") !== expected.join(",")
    ) {
      throw new Error("Unexpected saved fields.");
    }
    if (packet.schema !== SCHEMA || packet.input_sha256 !== inputHash) {
      throw new Error("Saved reviews belong to a different release.");
    }
    if (
      JSON.stringify(Object.entries(packet.model_revisions).sort()) !==
      JSON.stringify(Object.entries(MODEL_REVISIONS).sort())
    ) {
      throw new Error("Saved model versions differ.");
    }
    const checked = createPacket(inputHash, packet.reviews, allowedIds);
    return { reviews: checked.reviews, status: "restored" };
  } catch (error) {
    return { reviews: [], status: "invalid", message: error.message };
  }
}

export function filterCases(cases, filters) {
  const query = filters.query.trim().toLowerCase();
  return cases.filter(
    (row) =>
      (!filters.split || row.split === filters.split) &&
      (!filters.family || row.family === filters.family) &&
      (!filters.variant || row.variant === filters.variant) &&
      (!filters.changedOnly || row.p1 >= 0.5 !== row.p2 >= 0.5) &&
      (!query ||
        `${row.id} ${row.family} ${row.variant} ${row.text}`
          .toLowerCase()
          .includes(query)),
  );
}
