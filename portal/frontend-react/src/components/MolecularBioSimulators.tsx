import React, { useEffect, useState } from "react";

export const ScientificDiagram: React.FC<{ type: string; caption?: string }> = ({ type, caption }) => {
  const [zoom, setZoom] = useState(false);

  return (
    <div style={{ background: "#F8FAFC", border: "1px solid #CBD5E1", borderRadius: "10px", padding: "14px", margin: "14px 0" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "8px" }}>
        <span style={{ fontSize: "12px", fontWeight: 700, color: "#4B2878" }}>Scientific Diagram ({type.toUpperCase()})</span>
        <button onClick={() => setZoom(!zoom)} style={{ padding: "4px 10px", fontSize: "11px", borderRadius: "4px", border: "1px solid #CBD5E1", background: "#fff", cursor: "pointer" }}>
          {zoom ? "Reset Zoom" : "Zoom 1.25x"}
        </button>
      </div>
      <div style={{ overflowX: "auto", textAlign: "center" }}>
        <svg
          viewBox="0 0 520 180"
          style={{ width: zoom ? "640px" : "100%", maxWidth: "100%", height: "auto", background: "#FFFFFF", borderRadius: "8px", border: "1px solid #E8DFF0" }}
          role="img"
          aria-label={caption || `Scientific diagram of ${type}`}
        >
          {type === "cell" && (
            <g>
              <ellipse cx="260" cy="90" rx="200" ry="75" fill="#E9DDF8" stroke="#7041A6" strokeWidth="2.5" />
              <circle cx="240" cy="90" r="42" fill="#DDD6FE" stroke="#8064CC" strokeWidth="2" />
              <circle cx="240" cy="90" r="14" fill="#8064CC" />
              <text x="240" y="94" textAnchor="middle" fontSize="10" fill="#fff" fontWeight="bold">Nucleus (DNA)</text>
              <ellipse cx="130" cy="65" rx="24" ry="12" fill="#DCFCE7" stroke="#259B75" strokeWidth="1.5" />
              <text x="130" y="69" textAnchor="middle" fontSize="9" fill="#4B2878">Mitochondrion</text>
              <circle cx="350" cy="70" r="6" fill="#8B5CC7" />
              <circle cx="368" cy="85" r="6" fill="#8B5CC7" />
              <text x="360" y="106" textAnchor="middle" fontSize="10" fill="#4B2878">Ribosomes</text>
              <text x="260" y="158" textAnchor="middle" fontSize="10" fill="#64748B">Plasma Membrane &amp; Cytoplasm</text>
            </g>
          )}
          {(type === "helix" || type === "nucleotide") && (
            <g>
              <line x1="60" y1="45" x2="460" y2="45" stroke="#7041A6" strokeWidth="5" />
              <line x1="60" y1="135" x2="460" y2="135" stroke="#8B5CC7" strokeWidth="5" />
              <text x="35" y="49" fontSize="12" fontWeight="bold" fill="#7041A6">5'</text>
              <text x="472" y="49" fontSize="12" fontWeight="bold" fill="#7041A6">3'</text>
              <text x="35" y="139" fontSize="12" fontWeight="bold" fill="#8B5CC7">3'</text>
              <text x="472" y="139" fontSize="12" fontWeight="bold" fill="#8B5CC7">5'</text>
              {[["A", "T", 2], ["T", "A", 2], ["G", "C", 3], ["C", "G", 3]].map(([b1, b2, hb], i) => {
                const x = 130 + i * 85;
                return (
                  <g key={i}>
                    <rect x={x - 16} y="48" width="32" height="24" rx="4" fill="#E9DDF8" stroke="#7041A6" />
                    <text x={x} y="64" textAnchor="middle" fontSize="12" fontWeight="bold" fill="#4B2878">{b1}</text>
                    <line x1={x} y1="72" x2={x} y2="108" stroke="#8064CC" strokeDasharray="3,3" strokeWidth="2" />
                    <text x={x + 14} y="94" fontSize="9" fill="#8064CC">{hb}H</text>
                    <rect x={x - 16} y="108" width="32" height="24" rx="4" fill="#ECFEFF" stroke="#8B5CC7" />
                    <text x={x} y="124" textAnchor="middle" fontSize="12" fontWeight="bold" fill="#4B2878">{b2}</text>
                  </g>
                );
              })}
            </g>
          )}
          {type === "chromosome" && (
            <g>
              <rect x="200" y="25" width="32" height="130" rx="16" fill="#DBEAFE" stroke="#7041A6" strokeWidth="2" />
              <rect x="242" y="25" width="32" height="130" rx="16" fill="#DBEAFE" stroke="#7041A6" strokeWidth="2" />
              <circle cx="237" cy="75" r="10" fill="#8064CC" />
              <text x="295" y="79" fontSize="11" fill="#8064CC" fontWeight="bold">Centromere</text>
              <text x="150" y="45" fontSize="11" fill="#4B2878">p-arm (short)</text>
              <text x="150" y="130" fontSize="11" fill="#4B2878">q-arm (long)</text>
              <text x="295" y="34" fontSize="11" fill="#259B75">Telomere</text>
            </g>
          )}
          {type === "replication" && (
            <g>
              <path d="M 60 90 L 220 90 L 420 35" fill="none" stroke="#7041A6" strokeWidth="4" />
              <path d="M 220 90 L 420 145" fill="none" stroke="#8B5CC7" strokeWidth="4" />
              <polygon points="210,75 240,90 210,105" fill="#8064CC" />
              <text x="220" y="65" textAnchor="middle" fontSize="11" fill="#8064CC" fontWeight="bold">Helicase</text>
              <line x1="250" y1="68" x2="410" y2="25" stroke="#259B75" strokeWidth="3" />
              <text x="340" y="22" fontSize="10" fill="#259B75">Leading Strand (5'→3')</text>
              <line x1="255" y1="110" x2="310" y2="125" stroke="#F59E0B" strokeWidth="3" />
              <line x1="330" y1="130" x2="395" y2="148" stroke="#F59E0B" strokeWidth="3" />
              <text x="340" y="165" fontSize="10" fill="#B45309">Lagging Strand (Okazaki)</text>
            </g>
          )}
          {(type === "transcription" || type === "translation" || type === "mutation" || type === "central_dogma") && (
            <g>
              <rect x="40" y="60" width="110" height="50" rx="8" fill="#E9DDF8" stroke="#7041A6" strokeWidth="2" />
              <text x="95" y="90" textAnchor="middle" fontSize="13" fontWeight="bold" fill="#4B2878">DNA</text>
              <line x1="150" y1="85" x2="200" y2="85" stroke="#64748B" strokeWidth="2" />
              <text x="175" y="75" textAnchor="middle" fontSize="9" fill="#7041A6">Transcription</text>
              <rect x="200" y="60" width="110" height="50" rx="8" fill="#ECFEFF" stroke="#8B5CC7" strokeWidth="2" />
              <text x="255" y="90" textAnchor="middle" fontSize="13" fontWeight="bold" fill="#4B2878">mRNA</text>
              <line x1="310" y1="85" x2="360" y2="85" stroke="#64748B" strokeWidth="2" />
              <text x="335" y="75" textAnchor="middle" fontSize="9" fill="#259B75">Translation</text>
              <rect x="360" y="60" width="120" height="50" rx="8" fill="#DCFCE7" stroke="#259B75" strokeWidth="2" />
              <text x="420" y="90" textAnchor="middle" fontSize="13" fontWeight="bold" fill="#4B2878">Protein</text>
            </g>
          )}
        </svg>
      </div>
      {caption && <div style={{ fontSize: "12px", color: "#475569", marginTop: "8px", textAlign: "center" }}>{caption}</div>}
    </div>
  );
};

const CODON_TABLE: Record<string, string> = {
  AUG: "Met (Start)", GCU: "Ala", GCC: "Ala", UUU: "Phe", UUC: "Phe",
  GGU: "Gly", GGC: "Gly", UAA: "STOP", UAG: "STOP", UGA: "STOP",
  UAC: "Tyr", CAU: "His", CCG: "Pro", AAA: "Lys", GAA: "Glu",
};

export const MolecularBioSimulator: React.FC<{ simId: number }> = ({ simId }) => {
  const [organelle, setOrganelle] = useState<string>("Nucleus");
  const [dnaStrand, setDnaStrand] = useState<string>("ATGCCG");
  const [zoom, setZoom] = useState<number>(1);
  const [repStep, setRepStep] = useState<number>(0);
  const [repPlaying, setRepPlaying] = useState<boolean>(false);
  const [txStep, setTxStep] = useState<number>(0);
  const [mrnaSeq, setMrnaSeq] = useState<string>("AUGGCUUAA");
  const [mutType, setMutType] = useState<"NONE" | "SUB" | "INS" | "DEL">("NONE");
  const [dogmaStage, setDogmaStage] = useState<string>("DNA");

  useEffect(() => {
    if (!repPlaying) return;
    const t = setInterval(() => setRepStep((s) => (s >= 4 ? 0 : s + 1)), 1200);
    return () => clearInterval(t);
  }, [repPlaying]);

  const compDNA = (s: string) => s.split("").map((b) => ({ A: "T", T: "A", G: "C", C: "G" }[b] || "?")).join("");
  const toRNA = (s: string) => s.split("").map((b) => ({ A: "U", T: "A", G: "C", C: "G" }[b] || "?")).join("");
  const codons = (mrnaSeq.toUpperCase().match(/.{1,3}/g) || []).map((c) => ({
    codon: c,
    aa: CODON_TABLE[c] || "Xaa",
  }));

  const origMut = "ATGGCT";
  const mutated =
    mutType === "SUB" ? "ATTGCT" :
    mutType === "INS" ? "ATAGGCT" :
    mutType === "DEL" ? "ATGCT" : origMut;

  const repLabels = [
    "Step 0: Parental double-stranded DNA intact.",
    "Step 1: Helicase unwinds the double helix at the replication fork.",
    "Step 2: Primase places RNA primers on leading & lagging strands.",
    "Step 3: DNA Polymerase synthesizes leading strand continuously & Okazaki fragments on lagging strand.",
    "Step 4: DNA Ligase seals Okazaki fragments into two identical daughter DNA molecules.",
  ];

  return (
    <div style={{ background: "#F0F9FF", border: "1px solid #BAE6FD", borderRadius: "10px", padding: "16px", margin: "16px 0" }}>
      <div style={{ fontSize: "12px", fontWeight: 700, color: "#0369A1", marginBottom: "8px" }}>
        INTERACTIVE VIRTUAL LAB (SIMULATION #{simId}) — Educational Simulation
      </div>

      {simId === 1 && (
        <div>
          <div style={{ fontSize: "13px", marginBottom: "8px" }}>Click an organelle to inspect its molecular role:</div>
          <div style={{ display: "flex", gap: "8px", flexWrap: "wrap", marginBottom: "8px" }}>
            {["Nucleus", "Mitochondrion", "Ribosome", "Cytoplasm"].map((o) => (
              <button key={o} onClick={() => setOrganelle(o)} style={{ padding: "6px 12px", borderRadius: "6px", border: "none", cursor: "pointer", background: organelle === o ? "#7041A6" : "#fff", color: organelle === o ? "#fff" : "#4B2878", fontSize: "12px" }}>
                {o}
              </button>
            ))}
          </div>
          <div style={{ fontSize: "13px", background: "#fff", padding: "10px", borderRadius: "6px" }}>
            <strong>{organelle}:</strong>{" "}
            {organelle === "Nucleus" && "Houses chromosomal DNA and coordinates transcription."}
            {organelle === "Mitochondrion" && "Generates ATP and carries its own circular mtDNA."}
            {organelle === "Ribosome" && "Translates mRNA codons into polypeptide chains."}
            {organelle === "Cytoplasm" && "Aqueous environment where translation and metabolism occur."}
          </div>
        </div>
      )}

      {simId === 2 && (
        <div>
          <div style={{ display: "flex", gap: "6px", alignItems: "center", flexWrap: "wrap", marginBottom: "10px" }}>
            <span style={{ fontSize: "12px", fontWeight: 600 }}>Add Nucleotide:</span>
            {["A", "T", "G", "C"].map((b) => (
              <button key={b} onClick={() => setDnaStrand((s) => (s.length < 12 ? s + b : s))} style={{ padding: "5px 10px", borderRadius: "4px", border: "1px solid #7041A6", background: "#fff", cursor: "pointer", fontWeight: 700 }}>{b}</button>
            ))}
            <button onClick={() => setDnaStrand("ATGCCG")} style={{ padding: "5px 10px", borderRadius: "4px", border: "none", background: "#E8DFF0", cursor: "pointer", fontSize: "12px" }}>Reset</button>
            <button onClick={() => setZoom((z) => (z === 1 ? 1.2 : 1))} style={{ padding: "5px 10px", borderRadius: "4px", border: "none", background: "#E8DFF0", cursor: "pointer", fontSize: "12px" }}>Zoom {zoom}x</button>
          </div>
          <div style={{ fontFamily: "monospace", fontSize: `${14 * zoom}px`, background: "#fff", padding: "10px", borderRadius: "6px" }}>
            <div>5'- {dnaStrand} -3' (Sugar-Phosphate Backbone)</div>
            <div style={{ color: "#8064CC" }}>{"    "}{dnaStrand.split("").map((b) => (b === "G" || b === "C" ? "⋮" : ":")).join("")} (H-bonds: 2 for A-T, 3 for G-C)</div>
            <div>3'- {compDNA(dnaStrand)} -5' (Complementary Strand)</div>
          </div>
        </div>
      )}

      {simId === 3 && (
        <div style={{ fontSize: "13px", background: "#fff", padding: "10px", borderRadius: "6px" }}>
          <strong>Chromosome Explorer:</strong> 23 pairs (46 chromosomes) → ~3.1B bp → ~20,000 genes. Telomeres protect ends; Centromere joins sister chromatids.
        </div>
      )}

      {simId === 4 && (
        <div>
          <div style={{ display: "flex", gap: "8px", marginBottom: "10px" }}>
            <button onClick={() => setRepPlaying(!repPlaying)} style={{ padding: "6px 12px", borderRadius: "6px", border: "none", background: "#7041A6", color: "#fff", cursor: "pointer", fontSize: "12px" }}>
              {repPlaying ? "Pause" : "Play"}
            </button>
            <button onClick={() => setRepStep((s) => (s >= 4 ? 0 : s + 1))} style={{ padding: "6px 12px", borderRadius: "6px", border: "1px solid #CBD5E1", background: "#fff", cursor: "pointer", fontSize: "12px" }}>Step</button>
            <button onClick={() => { setRepPlaying(false); setRepStep(0); }} style={{ padding: "6px 12px", borderRadius: "6px", border: "none", background: "#E8DFF0", cursor: "pointer", fontSize: "12px" }}>Reset</button>
          </div>
          <div style={{ background: "#fff", padding: "10px", borderRadius: "6px", fontSize: "13px" }}>
            <strong>{repLabels[repStep]}</strong>
          </div>
        </div>
      )}

      {simId === 5 && (
        <div>
          <div style={{ display: "flex", gap: "8px", alignItems: "center", marginBottom: "8px" }}>
            <span style={{ fontSize: "12px" }}>DNA Template (3'→5'): <code>TACCGA</code></span>
            <button onClick={() => setTxStep((s) => (s >= 6 ? 0 : s + 1))} style={{ padding: "5px 10px", borderRadius: "6px", border: "none", background: "#7041A6", color: "#fff", cursor: "pointer", fontSize: "12px" }}>
              Transcribe Next Base ({txStep}/6)
            </button>
          </div>
          <div style={{ fontFamily: "monospace", background: "#fff", padding: "10px", borderRadius: "6px", fontSize: "14px" }}>
            mRNA (5'→3'): {toRNA("TACCGA").slice(0, txStep) || "(click Transcribe)"}
          </div>
        </div>
      )}

      {simId === 6 && (
        <div>
          <input value={mrnaSeq} onChange={(e) => setMrnaSeq(e.target.value)} style={{ padding: "6px 10px", borderRadius: "6px", border: "1px solid #CBD5E1", width: "220px", marginBottom: "8px", fontFamily: "monospace" }} />
          <div style={{ background: "#fff", padding: "10px", borderRadius: "6px", fontSize: "13px" }}>
            Polypeptide: {codons.map((c, i) => `${c.codon}→${c.aa}`).join(" | ")}
          </div>
        </div>
      )}

      {simId === 7 && (
        <div>
          <div style={{ display: "flex", gap: "8px", marginBottom: "8px" }}>
            {(["NONE", "SUB", "INS", "DEL"] as const).map((m) => (
              <button key={m} onClick={() => setMutType(m)} style={{ padding: "5px 10px", borderRadius: "6px", border: "none", cursor: "pointer", background: mutType === m ? "#8064CC" : "#fff", color: mutType === m ? "#fff" : "#4B2878", fontSize: "12px" }}>
                {m === "NONE" ? "Original" : m}
              </button>
            ))}
          </div>
          <div style={{ fontFamily: "monospace", background: "#fff", padding: "10px", borderRadius: "6px", fontSize: "13px" }}>
            <div>Original: {origMut} → mRNA: {toRNA(origMut)}</div>
            <div>Mutated : {mutated} → mRNA: {toRNA(mutated)}</div>
          </div>
        </div>
      )}

      {simId === 8 && (
        <div>
          <div style={{ display: "flex", gap: "8px", marginBottom: "8px" }}>
            {["DNA", "mRNA", "Protein"].map((st) => (
              <button key={st} onClick={() => setDogmaStage(st)} style={{ padding: "6px 12px", borderRadius: "6px", border: "none", cursor: "pointer", background: dogmaStage === st ? "#259B75" : "#fff", color: dogmaStage === st ? "#fff" : "#4B2878", fontSize: "12px" }}>
                {st}
              </button>
            ))}
          </div>
          <div style={{ background: "#fff", padding: "10px", borderRadius: "6px", fontSize: "13px" }}>
            {dogmaStage === "DNA" && "DNA stores heritable genetic information in the nucleus."}
            {dogmaStage === "mRNA" && "mRNA carries the transcribed coding message to ribosomes."}
            {dogmaStage === "Protein" && "Proteins execute cellular functions; altered expression is studied in cancer."}
          </div>
        </div>
      )}
    </div>
  );
};
