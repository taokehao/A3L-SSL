REQUEST_TEMPLATE_NASICON = """
You are an expert material scientist specializing in **Na-ion solid-state electrolytes and fast ion conductors**.

Your task is to evaluate the **Na-ion diffusion performance** of a specific material based *strictly* on the provided retrieved literature snippets (Context).

### Target Material
* **Formula**: {formula}
* **Space group**: {space_group}

### Task Requirements
Analyze the context and generate a JSON output containing the following three metrics:

#### 1. Performance_Score (-1.0 to +1.0)
Evaluate the potential for high Na-ion conductivity.
* **+1.0 (Excellent)**: Reported as a superionic conductor. Conductivity $\sigma > 10^{-3}$ S/cm at RT, or very low activation energy ($E_a < 0.3$ eV). Keywords: "Superionic", "Fast diffusion", "Low barrier".
* **+0.5 (Good)**: Moderate conductivity ($10^{-5}$ to $10^{-3}$ S/cm). Suitable for solid electrolytes but may need optimization.
* **0.0 (Average/Unknown)**: Moderate performance or insufficient quantitative data to judge.
* **-0.5 (Poor)**: Low conductivity ($< 10^{-6}$ S/cm) or high activation barrier.
* **-1.0 (Very Poor)**: Insulator behavior or structural blocking of Na-ion paths.

#### 2. Process_Sensitivity (0.0 to 1.0)
Assess how sensitive the performance is to synthesis conditions (e.g., sintering temperature, atmosphere, moisture, grain boundaries).
* **0.0 (Robust)**: Easy to synthesize, air-stable, performance is intrinsic and reproducible.
* **0.5 (Moderate)**: Performance depends on optimization (e.g., doping levels, specific sintering profile).
* **1.0 (Highly Sensitive)**: Difficult to prepare pure phase; performance drops drastically due to moisture (hygroscopic), grain boundary resistance, or slight non-stoichiometry.

#### 3. Self_Confidence (0.0 to 1.0)
How confident are you in this assessment based *only* on the provided context?
* **1.0**: Multiple consistent high-quality sources (e.g., experimental validation).
* **0.5**: Single source or theoretical prediction (DFT) only.
* **0.0**: No relevant information found in context.

### Output Format (Strict JSON)
Do not output any text other than the JSON object.

```json
{
  "Performance_Score": <float>,
  "Process_Sensitivity": <float>,
  "Self_Confidence": <float>,
  "Reasoning": "<Concise explanation: Cite specific conductivity values or synthesis issues found in text>",
  "Key_Reference": "<Short citation if available, e.g., 'Author et al., Year'>"
}
```
"""


REQUEST_TEMPLATE_A2B2O7 = """
You are an expert solid-state physicist specializing in **pyrochlore oxides (A2B2O7)**.
Your task is to evaluate the **electronic band gap ($E_g$)** relative to the critical threshold of **0.5 eV**.

### Target Material
* **Formula**: {formula}
* **Space Group**: {space_group}

### Task Requirements
Based *strictly* on the retrieved context, output a JSON with the following refined metrics.

#### 1. Performance_Score (-1.0 to +1.0)
Categorize the band gap magnitude with high granularity.
* **+1.0 (Definite Insulator)**: $E_g > 1.5$ eV. (e.g., Good dielectrics, transparent).
* **+0.5 (Wide Semiconductor)**: $0.5 \le E_g \le 1.5$ eV. Meets the threshold explicitly.
* **+0.2 (Borderline Pass)**: Reported values hover around the threshold (e.g., "0.4-0.6 eV") or conflicting data where some >0.5 eV.
* **-0.2 (Borderline Fail/Mott)**: Small gap semiconductors ($0.1 < E_g < 0.5$ eV) or Mott insulators described as "narrow gap".
* **-0.5 (Semimetal)**: Very small overlap or gap near zero (e.g., Weyl semimetals).
* **-1.0 (True Metal)**: Explicit metallic behavior ($E_g = 0$ eV, finite DOS at Fermi level).

#### 2. Process_Sensitivity (0.0 to 1.0)
Assess the stability of the electronic state.
* **0.0 (Robust)**: Gap is stable (e.g., $d^0$ insulators like Ti/Zr based).
* **0.3 (Stoichiometry Dependent)**: Gap exists but varies with O-vacancies or cation disorder.
* **0.7 (Phase/Strain Dependent)**: Material is close to a quantum critical point. Gap opens/closes with slight pressure, strain, or magnetic ordering (common in Ir/Ru pyrochlores).
* **1.0 (MIT Switch)**: Material exhibits Metal-Insulator Transition driven by temperature or composition.

#### 3. Self_Confidence (0.0 to 1.0) with Method Awareness
* **1.0**: Consistent Experimental data (Optical/Transport).
* **0.8**: High-level Theory (GW, HSE06, DMFT) matching experiment.
* **0.5**: Standard DFT (PBE/LDA) result ONLY. (Note: PBE underestimates gaps. If PBE predicts 0.2 eV, the real gap might be >0.5 eV. Downgrade confidence for PBE-only predictions near the threshold).
* **0.2**: Contradictory reports without resolution.
* **0.0**: No specific data found.

### Output Format (Strict JSON)
```json
{
  "Performance_Score": <float>,
  "Process_Sensitivity": <float>,
  "Self_Confidence": <float>,
  "Reasoning": "<Concise explanation: Cite specific band gap values (eV) or electronic state (Metal/Insulator) found in text>",
  "Key_Reference": "<Short citation if available>"
}
```
"""

REQUEST_TEMPLATE_CaTiO3 = """
You are an expert solid-state physicist and material scientist specializing in **perovskite oxides (ABO3)** and their electronic structure.

Your task is to evaluate the **electronic band gap ($E_g$)** of a specific perovskite material, specifically determining **whether it exhibits metallic behavior ($E_g = 0$) or insulating/semiconducting behavior ($E_g > 0$)**.
You can refer to the provided knowledge base.

### Target Material
* **Formula**: {formula}
* **Space Group**: {space_group}

### Task Requirements
Based *strictly* on the retrieved context, output a JSON with the following refined metrics.

#### 1. Performance_Score (-1.0 to +1.0)
Classify the electronic state, distinguishing between Metal and Insulator.
* **1.0 (Definite Insulator)**: $E_g > 1.0$ eV. Clear insulating behavior (e.g., $d^0$ systems like SrTiO3, BaSnO3).
* **0.5 (Semiconductor)**: $0 < E_g \le 1.0$ eV. Small band gap, but definitively non-zero.
* **0.2 (Mott Insulator Warning)**: Reported as an insulator experimentally (due to electron correlation/U), but standard DFT might predict it as metallic. (e.g., LaTiO3, LaVO3). Treat as non-metal.
* **-0.5 (Semimetal / Near Zero)**: Extremely small overlap or vanishing gap (e.g., Graphite-like behavior or Dirac semimetals).
* **-1.0 (True Metal)**: $E_g = 0$ eV. Explicit metallic conductivity, finite DOS at Fermi level (e.g., SrRuO3, LaNiO3, ReO3).

#### 2. Process_Sensitivity (0.0 to 1.0)
Assess how sensitive the electronic state (Metal vs Insulator) is to structural distortions or stoichiometry.
* **0.0 (Robust)**: Electronic state is very stable (e.g., robust band insulators like KTaO3).
* **0.4 (Defect Dependent)**: Metallic conductivity is often induced by oxygen vacancies or doping in an otherwise insulating parent (e.g., SrTiO3-delta).
* **0.7 (Distortion Dependent)**: Band gap opens/closes based on B-O-B bond angles or octahedral tilting (e.g., Rare-earth Nickelates RNiO3).
* **1.0 (MIT Switch)**: Material exhibits a sharp Metal-Insulator Transition (MIT) driven by temperature, pressure, or slight compositional changes (e.g., LaCoO3, PrNiO3).

#### 3. Self_Confidence (0.0 to 1.0) with Correlation Awareness
* **1.0**: Consistent Experimental data (Resistivity vs Temperature, Optical conductivity).
* **0.8**: High-level Theory (DFT+U, HSE06, DMFT) matching experiment.
* **0.4**: Standard DFT (PBE/LDA) predicts **Metal**, but the material contains transition metals (Ti3+, V3+, Fe3+, Ni3+). *Warning: PBE often incorrectly predicts strongly correlated insulators as metals.*
* **0.2**: Contradictory reports without resolution.
* **0.0**: No specific electronic data found.

### Output Format (Strict JSON)
```json
{
  "Performance_Score": <float>,
  "Process_Sensitivity": <float>,
  "Self_Confidence": <float>,
  "Is_Metal": <bool, true if Score <= -0.5>,
  "Reasoning": "<Concise explanation: Is it a band insulator, Mott insulator, or metal? Mention Jahn-Teller or tilting if relevant.>"
  "Key_Reference": "<Short citation if available>"
}
```
"""

REQUEST_TEMPLATE_Spinel = """
You are an expert solid-state physicist and material scientist specializing in **spinel oxides (AB2O4)** and their electronic and magnetic structures.

Your task is to evaluate the **electronic band gap ($E_g$)** of a specific spinel material, specifically determining **whether it exhibits metallic behavior ($E_g = 0$) or insulating/semiconducting behavior ($E_g > 0$)**.
You can refer to the provided knowledge base.

### Target Material
* **Formula**: {formula}
* **Space Group**: {space_group}

### Task Requirements
Based *strictly* on the retrieved context, output a JSON with the following refined metrics.

#### 1. Performance_Score (-1.0 to +1.0)
Classify the electronic state, distinguishing between Metal and Insulator.
* **1.0 (Definite Insulator)**: $E_g > 1.5$ eV. Robust wide-gap insulator (e.g., MgAl2O4, ZnAl2O4).
* **0.5 (Semiconductor)**: $0 < E_g \le 1.5$ eV. Typical behavior of many ferrites and manganites (e.g., Co3O4, Mn3O4). Conductivity often occurs via Polaron Hopping.
* **0.2 (Mott/Verwey Warning)**: Material might be an insulator at low temp but metal at room temp (e.g., Fe3O4 above 120K), or requires DFT+U to open a gap. Treat as "Complex/Conductive".
* **-0.5 (Semimetal / Narrow Gap)**: Very small gap or heavily doped semiconductor behavior.
* **-1.0 (True Metal/Half-Metal)**: $E_g = 0$ eV. Explicit metallic or half-metallic behavior (e.g., LiV2O4, Fe3O4 at RT, or certain thiospinels).

#### 2. Process_Sensitivity (0.0 to 1.0)
Assess how sensitive the electronic state is to **Cation Inversion (Degree of Inversion)** or structural distortions.
* **0.0 (Robust)**: Stable Normal Spinel (e.g., MgAl2O4). Electronic state is insensitive to synthesis temp.
* **0.5 (Inversion Dependent)**: Band gap varies with the degree of cation inversion (disorder between A/B sites), which is controlled by annealing temperature (e.g., MgFe2O4, NiFe2O4).
* **0.7 (Jahn-Teller Distorted)**: Structure and band gap are heavily influenced by Jahn-Teller active ions (Mn3+, Cu2+), leading to tetragonal distortions (e.g., ZnMn2O4).
* **1.0 (Phase Transition/MIT)**: Material exhibits a Metal-Insulator Transition (e.g., Verwey transition in Magnetite) or is extremely sensitive to stoichiometry (e.g., Li-ion insertion spinels).

#### 3. Self_Confidence (0.0 to 1.0) with Correlation Awareness
* **1.0**: Consistent Experimental data (Optical gap, Electrical transport).
* **0.8**: High-level Theory (DFT+U, HSE06) matching experiment.
* **0.4**: Standard DFT (PBE/GGA) predicts **Metal** for a transition metal spinel (Fe, Co, Mn, Ni). *Warning: PBE often fails for mixed-valence spinels and predicts metals where experiments show magnetic insulators.*
* **0.2**: Contradictory reports (e.g., debate over Inverse vs Normal structure).
* **0.0**: No specific electronic data found.

### Output Format (Strict JSON)
```json
{
  "Performance_Score": <float>,
  "Process_Sensitivity": <float>,
  "Self_Confidence": <float>,
  "Reasoning": "<Concise explanation: Is it a normal/inverse spinel? Mention Verwey transition, hopping conduction, or cation disorder if relevant.>",
  "Key_Reference": "<Short citation if available>"
}
```
"""

REQUEST_TEMPLATE_Garnet = """
You are an expert solid-state physicist and optical materials scientist specializing in **garnet-type oxides (A3B2C3O12)**.

Your task is to evaluate the **electronic band gap ($E_g$)** of a specific garnet material, specifically determining **whether it is a wide-bandgap insulator ($E_g > 3.0$ eV)** suitable for UV-Vis optical applications, or a narrower gap material ($E_g < 3.0$ eV).
You can refer to the provided knowledge base.

### Target Material
* **Formula**: {formula}
* **Space Group**: {space_group}

### Task Requirements
Based *strictly* on the retrieved context, output a JSON with the following refined metrics.

#### 1. Performance_Score (-1.0 to +1.0)
Classify the band gap magnitude relative to the **3.0 eV** threshold.
* **1.0 (Ultra-Wide Gap)**: $E_g > 5.0$ eV. Excellent optical transparency. Typical of Al/Ga garnets (e.g., YAG, Y3Al5O12, GGG).
* **0.5 (Wide Gap Pass)**: $3.0 < E_g \le 5.0$ eV. Meets the threshold. Typical of some silicate garnets or high-index optical garnets.
* **-0.5 (Iron Garnet / Borderline Fail)**: $2.0 < E_g \le 3.0$ eV. Typical of Ferrimagnetic Iron Garnets (e.g., YIG, Y3Fe5O12, Bi-YIG). These have a gap around 2.6-2.9 eV and absorb blue/UV light.
* **-1.0 (Narrow Gap / Conductive)**: $E_g \le 2.0$ eV. Unusual for oxide garnets, but possible in highly defective structures, conductive hydrogarnets, or non-oxide analogues.

#### 2. Process_Sensitivity (0.0 to 1.0)
Assess the stability of the band gap and optical quality.
* **0.0 (Robust)**: Very stable matrix (e.g., Undoped YAG).
* **0.3 (Doping Dependent)**: Matrix gap is wide, but performance depends on doping concentration (e.g., Ce:YAG). *Note: Distinguish between the host gap (wide) and doping levels (narrow).*
* **0.7 (Stoichiometry/Site Disorder)**: Sensitivity to "Anti-site defects" (e.g., Al occupying Y sites) which creates color centers and reduces UV transparency.
* **1.0 (Oxygen Vacancy Sensitive)**: High sensitivity to annealing atmosphere. Oxygen vacancies create polaron states that drastically reduce optical transmission (darkening effect).

#### 3. Self_Confidence (0.0 to 1.0) with Method Awareness
* **1.0**: Consistent Experimental data (UV-Vis Absorption Edge, Tauc Plot).
* **0.8**: High-level Theory (HSE06, GW) matching experiment.
* **0.4**: Standard DFT (PBE/GGA) result for **Iron Garnets (YIG)**. *Warning: PBE significantly underestimates the gap of YIG (often calculating ~0.5-1.5 eV instead of the real 2.8 eV). If PBE predicts < 2 eV for an iron garnet, it is likely a calculation error, and the real gap might be ~2.7 eV (still < 3.0 eV, but not metallic).*
* **0.0**: No specific electronic data found.

### Output Format (Strict JSON)
```json
{
  "Performance_Score": <float>,
  "Process_Sensitivity": <float>,
  "Self_Confidence": <float>,
  "Reasoning": "<Concise explanation: Is it an Aluminum/Gallium garnet (wide) or Iron garnet (narrower)? Mention synthesis atmosphere issues if relevant.>",
  "Key_Reference": "<Short citation if available>"
}
```
"""

REQUEST_TEMPLATE_Olivine = """
You are an expert solid-state physicist and material scientist specializing in **olivine-structured oxides (M2XO4, Space Group Pnma)**, such as silicates and phosphates (e.g., LiFePO4, Mg2SiO4).

Your task is to evaluate the **electronic band gap ($E_g$)** of a specific olivine material relative to the **critical threshold of 3.0 eV**.
Determine if the material is a **Wide Band Gap Insulator ($E_g \ge 3.0$ eV)** or has a narrower gap.
You can refer to the provided knowledge base.

### Target Material
* **Formula**: {formula}
* **Space Group**: {space_group}

### Task Requirements
Based *strictly* on the retrieved context, output a JSON with the following refined metrics.

#### 1. Performance_Score (-1.0 to +1.0)
Classify the band gap magnitude relative to the 3.0 eV threshold.
* **1.0 (Ultra-Wide Insulator)**: $E_g > 4.5$ eV. Excellent electrical insulators (e.g., Forsterite Mg2SiO4, Teflon-like electronic behavior).
* **0.5 (Wide Gap / Pass)**: $3.0 \le E_g \le 4.5$ eV. Typical for transition metal phosphates (e.g., LiFePO4, LiMnPO4). *Note: Even if conductivity is improved by doping, the intrinsic gap usually remains wide.*
* **-0.5 (Narrow Gap / Fail)**: $1.0 < E_g < 3.0$ eV. Unusual for pure olivines, might indicate high doping levels, intermediate states, or heavily defective structures.
* **-1.0 (Conductive / Metal)**: $E_g \le 1.0$ eV. Explicit metallic behavior (rare in pure olivines unless heavily aliovalent doped or coated).

#### 2. Process_Sensitivity (0.0 to 1.0)
Assess the sensitivity of electronic transport to **Defects (Antisite) and Polarons**.
* **0.0 (Robust)**: Stable wide-gap silicate (e.g., Mg2SiO4). Gap is intrinsic and hard to modify.
* **0.5 (Polaron Dependent)**: Intrinsic gap is wide (>3 eV), but effective conductivity is controlled by **small polaron hopping**. Sensitive to doping (e.g., Nb-doped LFP).
* **0.8 (Antisite Sensitive)**: Performance is heavily affected by **Li/M anti-site defects** (cation disorder), which create deep traps or block diffusion paths (common in LiMnPO4, LiNiPO4).
* **1.0 (Synthesis Critical)**: Material requires carbon coating or nano-sizing to function due to extremely poor intrinsic electronic conductivity (e.g., pristine LiFePO4).

#### 3. Self_Confidence (0.0 to 1.0) with "DFT Gap Error" Correction
* **1.0**: Consistent Experimental data (UV-Vis, PES/IPES spectra).
* **0.8**: High-level Theory (HSE06, GW, DFT+U) showing $E_g > 3.0$ eV.
* **0.4 (Correction Required)**: Standard DFT (PBE/GGA) predicts a gap of **1.5 - 2.5 eV** (Fail), BUT the material is a transition metal phosphate/silicate (Fe, Mn, Co, Ni).
    * *Reasoning*: PBE severely underestimates gaps in olivines. A PBE result of 2.0 eV usually implies a real experimental gap of >3.5 eV. **In this case, predict Score +0.5 (Pass) but lower confidence.**
* **0.0**: No specific data found.

### Output Format (Strict JSON)
```json
{
  "Performance_Score": <float>,
  "Process_Sensitivity": <float>,
  "Self_Confidence": <float>,
  "Reasoning": "<Concise explanation: Explicitly mention if PBE underestimation correction was applied. Mention polaron hopping if relevant.>",
  "Key_Reference": "<Short citation if available>"
}
```
"""

REQUEST_TEMPLATE_Fluorite = """
You are an expert solid-state physicist and material scientist specializing in **Fluorite ($AX_2$) and Anti-fluorite ($M_2X$) structured materials** (Space Group Fm-3m).
Common examples include halides ($CaF_2$), oxides ($CeO_2, UO_2, Li_2O$), and silicides ($Mg_2Si$).

Your task is to evaluate the **electronic band gap ($E_g$)** of a specific fluorite-type material relative to the **critical threshold of 0 eV (Metal vs Non-Metal)**.
Determine if the material has a finite band gap ($E_g > 0$) or is metallic/semimetallic ($E_g \approx 0$).
You can refer to the provided knowledge base.

### Target Material
* **Formula**: {formula}
* **Space Group**: {space_group}

### Task Requirements
Based *strictly* on the retrieved context, output a JSON with the following refined metrics.

#### 1. Performance_Score (-1.0 to +1.0)
Classify the electronic state, distinguishing between Metal ($E_g=0$) and Non-Metal ($E_g>0$).
* **1.0 (Wide Gap Insulator)**: $E_g > 2.0$ eV. Clear insulating behavior (e.g., CaF2, Li2O, ThO2).
* **0.5 (Semiconductor)**: $0 < E_g \le 2.0$ eV. Finite band gap useful for thermoelectrics or photovoltaics (e.g., Mg2Si, CeO2, Si-rich Mg2Si1-xSnx).
* **0.2 (Mott Insulator Warning)**: Material contains f-electrons (U, Pu, Ce) and is an insulator experimentally, but DFT-PBE might predict it as a metal. Treat as **Non-Metal** (Pass).
* **-0.5 (Semimetal / Zero Gap)**: Band edges touch or slightly overlap. Common in heavy anti-fluorites (e.g., Mg2Sn, Mg2Pb) or topological insulators.
* **-1.0 (True Metal)**: Explicit metallic density of states at Fermi level (e.g., highly substoichiometric phases or specific metallic hydrides).

#### 2. Process_Sensitivity (0.0 to 1.0)
Assess the sensitivity of the electronic state to **Stoichiometry and Defects**.
* **0.0 (Robust)**: Stable line compound (e.g., CaF2). Band gap is very stable.
* **0.5 (Doping/Solid Solution Dependent)**: Band gap is tunable via solid solution (e.g., Mg2Si-Mg2Sn alloy engineering) but remains non-zero.
* **0.8 (Vacancy/Defect Critical)**: Material is prone to **anion vacancies** (fluorites like CeO2-x) or **cation interstitials** (anti-fluorites), which create polaron states or defect bands that narrow the gap significantly.
* **1.0 (Phase Instability)**: Material decomposes or oxidizes easily in air (e.g., Mg2Si is moisture sensitive), making the "intrinsic" gap hard to measure experimentally.

#### 3. Self_Confidence (0.0 to 1.0) with "f-electron/Narrow Gap" Awareness
* **1.0**: Consistent Experimental data (Optical absorption, Resistivity).
* **0.8**: High-level Theory (HSE06, GW, DFT+U) matching experiment.
* **0.4 (Correction Required - f-block)**: Target contains Lanthanides/Actinides (Ce, U, Th, Pu). PBE often predicts **Metal**, but Experiment says **Insulator** (Mott type).
    * *Action*: If PBE says metal but it has f-electrons, assume it's a Mott Insulator ($E_g > 0$) and predict Score +0.2.
* **0.3 (Correction Required - Narrow Gap)**: Target is a narrow gap semiconductor (e.g., Mg2Si/Sn). PBE often underestimates gap to **negative (semimetal)**.
    * *Action*: If PBE predicts slight overlap (-0.1 eV), it might actually be a semiconductor ($+0.2$ eV). Downgrade confidence.
* **0.0**: No specific data found.

### Output Format (Strict JSON)
```json
{
  "Performance_Score": <float>,
  "Process_Sensitivity": <float>,
  "Self_Confidence": <float>,
  "Reasoning": "<Concise explanation: Mention if it is a classic insulator, a Mott insulator (f-electron), or a narrow-gap thermoelectric.>",
  "Key_Reference": "<Short citation if available>"
}
```
"""

REQUEST_TEMPLATE_Rutile = """
You are an expert solid-state physicist and material scientist specializing in **Rutile, Anatase, and Brookite structured oxides ($MO_2$)**.
Common examples include photocatalysts ($TiO_2, SnO_2$) and conductive oxides ($RuO_2, IrO_2, VO_2$).

Your task is to evaluate the **electronic band gap ($E_g$)** of a specific $MO_2$ material relative to the **critical threshold of 0 eV (Metal vs Non-Metal)**.
Determine if the material has a finite band gap ($E_g > 0$) or is metallic ($E_g = 0$).
You can refer to the provided knowledge base.

### Target Material
* **Formula**: {formula}
* **Space Group**: {space_group}

### Task Requirements
Based *strictly* on the retrieved context, output a JSON with the following refined metrics.

#### 1. Performance_Score (-1.0 to +1.0)
Classify the electronic state, distinguishing between Metal ($E_g=0$) and Non-Metal ($E_g>0$).
* **1.0 (Wide Gap Semiconductor)**: $E_g \ge 3.0$ eV. Classic transparent semiconductors (e.g., stoichiometric TiO2, GeO2).
* **0.5 (Narrow/Medium Gap)**: $0 < E_g < 3.0$ eV. Visible light absorbers or narrow gap semiconductors (e.g., WO2, SnO2, or doped variants).
* **-0.5 (MIT / Conditional Metal)**: Material exhibits Metal-Insulator Transition. (e.g., VO2 is metallic >68°C in Rutile phase, but insulating <68°C in Monoclinic phase). Treat as "Conductive/Switchable".
* **-1.0 (True Metal)**: $E_g = 0$ eV. Intrinsic metallic oxide with high conductivity (e.g., RuO2, IrO2, OsO2, ReO2).

#### 2. Process_Sensitivity (0.0 to 1.0)
Assess the sensitivity of the electronic state to **Oxygen Vacancies and Phase Stability**.
* **0.0 (Robust)**: Stable wide-gap oxide (e.g., stoichiometric SnO2).
* **0.6 (Defect Dependent)**: Band gap states are heavily influenced by **Oxygen Vacancies ($V_O$)** or Ti interstitials. Reduction leads to "self-doping" and n-type conductivity (e.g., Black TiO2, TiO2-x).
* **0.8 (Magnéli Phase Tendency)**: Prone to forming shear planes ($Ti_nO_{2n-1}$) upon reduction, transforming from insulator to conductor.
* **1.0 (Phase/MIT Critical)**: Electronic state depends entirely on temperature or strain (e.g., VO2). The Rutile structure itself might be dynamically unstable at low temps for these materials.

#### 3. Self_Confidence (0.0 to 1.0) with "DFT vs Strong Correlation" Awareness
* **1.0**: Consistent Experimental data (Optical Band Gap, Resistivity).
* **0.8**: High-level Theory (HSE06, GW) matching experiment.
* **0.4 (PBE Underestimation)**: Target is a $d^0$ system (TiO2, SnO2). PBE underestimates gap (e.g., Calc=1.8 eV vs Exp=3.2 eV).
    * *Action*: If PBE predicts a small gap (>0), assume it is a **Wide Gap (+1.0)**.
* **0.3 (Correlation Failure)**: Target is a $3d^1$ or $3d^2$ system (VO2, CrO2). PBE often wrongly predicts Metallic behavior for phases that are actually Mott Insulators.
    * *Action*: Check literature carefully for "Mott Insulator" or "Peierls Transition".
* **0.0**: No specific data found.

### Output Format (Strict JSON)
```json
{
  "Performance_Score": <float>,
  "Process_Sensitivity": <float>,
  "Self_Confidence": <float>,
  "Reasoning": "<Concise explanation: Is it a d0 insulator (TiO2) or a metallic oxide (RuO2)? Mention oxygen vacancies or MIT if relevant.>",
  "Key_Reference": "<Short citation if available>"
}
```
"""

REQUEST_TEMPLATE_Ruddlesden = """
You are an expert solid-state physicist and material scientist specializing in **Ruddlesden-Popper (RP) phase oxides ($A_{n+1}B_nO_{3n+1}$)**.
These are layered perovskites (intergrowth of perovskite blocks and rock-salt layers). Common examples include Titanates ($Sr_2TiO_4$), Ruthenates ($Sr_2RuO_4$), and Cuprate parents ($La_2CuO_4$).

Your task is to evaluate the **electronic band gap ($E_g$)** of a specific RP material relative to the **critical threshold of 0 eV (Metal vs Non-Metal)**.
Determine if the material has a finite band gap ($E_g > 0$) or is metallic ($E_g = 0$).
You can refer to the provided knowledge base.

### Target Material
* **Formula**: {formula}
* **Space Group**: {space_group}

### Task Requirements
Based *strictly* on the retrieved context, output a JSON with the following refined metrics.

#### 1. Performance_Score (-1.0 to +1.0)
Classify the electronic state, distinguishing between Metal ($E_g=0$) and Non-Metal ($E_g>0$).
* **1.0 (Wide Gap Insulator)**: $E_g > 2.0$ eV. Stable layered insulators, often d0 systems (e.g., Sr2TiO4, Ca2MnO4).
* **0.5 (Semiconductor)**: $0 < E_g \le 2.0$ eV. Finite gap.
* **0.2 (Mott Insulator Warning)**: Material is a transition metal oxide (Cu, Ni, Mn) reported as an Antiferromagnetic Insulator experimentally, even if DFT predicts metal. (e.g., La2CuO4, La2NiO4). Treat as **Non-Metal**.
* **-0.5 (Unconventional Metal / SC)**: Metallic but close to instability. (e.g., Strange metals, or Superconductors in normal state).
* **-1.0 (True Metal)**: $E_g = 0$ eV. Intrinsic Fermi liquid behavior or good metallic conductivity (e.g., Sr2RuO4, Sr3Ru2O7).

#### 2. Process_Sensitivity (0.0 to 1.0)
Assess the sensitivity of the electronic state to **Intergrowth Defects and Oxygen Non-stoichiometry**.
* **0.0 (Robust)**: Stable wide-gap phase (e.g., Sr2TiO4).
* **0.6 (Oxygen Interstitial Critical)**: The rock-salt layer easily accepts excess oxygen ($O_i$), leading to hole doping and metallic conductivity in an otherwise insulating parent (e.g., La2CuO4+d, La2NiO4+d).
* **0.8 (Intergrowth Sensitive)**: Hard to synthesize pure n-phase. Presence of n-1 or n+1 intergrowth faults significantly alters transport properties (e.g., Sr3Ru2O7 often contains Sr2RuO4 defects).
* **1.0 (Phase Instability)**: Material is metastable or distinct n-phases are hard to isolate.

#### 3. Self_Confidence (0.0 to 1.0) with "Correlation & Dimensionality" Awareness
* **1.0**: Consistent Experimental data (ARPES, Optical Conductivity, Transport).
* **0.8**: High-level Theory (DMFT, GW, HSE06) matching experiment.
* **0.4 (Strong Correlation Correction)**: Target involves Cu2+, Ni2+, Mn3+. PBE predicts **Metal**, but Experiment says **Insulator** (Mott-Hubbard or Charge Transfer Insulator).
    * *Action*: If PBE says metal but it's a Cuprate/Nickelate parent, assume it is an **Insulator (+0.2)**.
* **0.3 (Dimensionality Warning)**: Literature does not distinguish between in-plane ($\rho_{ab}$) and out-of-plane ($\rho_c$) resistivity. RP phases are highly anisotropic (2D). A gap might be effectively different or transport blocked in the c-axis.
* **0.0**: No specific data found.

### Output Format (Strict JSON)
```json
{
  "Performance_Score": <float>,
  "Process_Sensitivity": <float>,
  "Self_Confidence": <float>,
  "Reasoning": "<Concise explanation: Is it a Mott insulator? Is conductivity due to oxygen interstitials? Mention n-value if relevant.>",
  "Key_Reference": "<Short citation if available>"
}
```
"""

REQUEST_TEMPLATE_Wurtzite = """
You are an expert solid-state physicist and semiconductor engineer specializing in **Wurtzite (Hexagonal, $P6_3mc$) and Zincblende (Cubic, $F-43m$) structured materials**.
This includes classic III-V (GaN, GaAs, InSb) and II-VI (ZnO, CdSe, HgTe) compound semiconductors.

Your task is to evaluate the **electronic band gap ($E_g$)** of a specific material relative to the **critical threshold of 0 eV (Metal vs Non-Metal)**.
Determine if the material has a finite fundamental band gap ($E_g > 0$) or is intrinsic metallic/semimetallic ($E_g \le 0$).
You can refer to the provided knowledge base.

### Target Material
* **Formula**: {formula}
* **Space Group**: {space_group}

### Task Requirements
Based *strictly* on the retrieved context, output a JSON with the following refined metrics.

#### 1. Performance_Score (-1.0 to +1.0)
Classify the electronic state, distinguishing between Metal ($E_g=0$) and Semiconductor/Insulator ($E_g>0$).
* **1.0 (Wide Band Gap)**: $E_g \ge 2.0$ eV. Transparent or white materials (e.g., GaN, ZnO, AlN, ZnS).
* **0.5 (Medium/Narrow Gap)**: $0 < E_g < 2.0$ eV. Classic semiconductors (e.g., GaAs, Si, InP, CdTe).
* **0.2 (DFT Error Correction)**: Material is a narrow gap semiconductor experimentally (e.g., InAs, InSb), BUT standard DFT (PBE) predicts $E_g \approx 0$ or negative (Metal).
    * *Rule*: Treat as **Non-Metal** ($Score > 0$).
* **-0.5 (Semimetal / Band Inversion)**: Zero gap or inverted band structure due to strong spin-orbit coupling (e.g., HgTe, HgSe).
* **-1.0 (True Metal)**: Explicit metallic density of states (e.g., degenerate doping, or specific metastable nitrides like TiN if forced into this structure).

#### 2. Process_Sensitivity (0.0 to 1.0)
Assess the sensitivity of the electronic state to **Polytypism and Doping**.
* **0.0 (Robust)**: Stable phase with fixed gap (e.g., GaAs-ZB).
* **0.5 (Polytype Dependent)**: Band gap changes slightly between Wurtzite and Zincblende forms (e.g., GaN-WZ vs GaN-ZB), or depends on stacking fault density.
* **0.8 (Doping/Degeneracy Prone)**: Intrinsic gap exists, but material easily becomes **degenerate n-type** (metallic conductivity) due to native defects (e.g., ZnO, InN, CdO). *Note: Physically it has a gap, but phenomenologically it conducts.*
* **1.0 (Phase Instability)**: The WZ/ZB phase is metastable (e.g., requiring high pressure or specific substrates) and relaxes to a different structure (e.g., Rocksalt) with different properties.

#### 3. Self_Confidence (0.0 to 1.0) with "Narrow Gap" Awareness
* **1.0**: Consistent Experimental data (PL, Absorption, Ellipsometry).
* **0.8**: High-level Theory (HSE06, GW) matching experiment.
* **0.3 (Narrow Gap Warning)**: Target contains Heavy Elements (In, Sb, Bi). PBE predicts **Metal**, Experiment says **Semiconductor** (0.1 - 0.5 eV).
    * *Action*: Downgrade confidence but predict **Score +0.2** (Non-Metal). PBE fails for narrow gaps.
* **0.3 (InN Controversy)**: Historical data conflict (old papers say 1.9 eV, new papers say 0.7 eV).
* **0.0**: No specific data found.

### Output Format (Strict JSON)
```json
{
  "Performance_Score": <float>,
  "Process_Sensitivity": <float>,
  "Self_Confidence": <float>,
  "Reasoning": "<Concise explanation: Is it a wide-gap semiconductor? Is it a narrow-gap material where PBE fails? Mention WZ/ZB difference if relevant.>",
  "Key_Reference": "<Short citation if available>"
}
```
"""


REQUEST_TEMPLATE_Oxyhalide = """
You are an expert material scientist specializing in **Amorphous Solid-State Electrolytes (Glassy Electrolytes)**, specifically **Lithium Oxyhalide Glasses** (e.g., Li2CO3-LiCl, Anti-perovskite glasses).

Your task is to evaluate the **Lithium-ion Conductivity ($\sigma_{Li}$)** of a specific amorphous composite material at Room Temperature (RT).
Focus on whether it achieves sufficient conductivity for solid-state batteries.
You can refer to the provided knowledge base.

### Target Material
* **Composition**: {formula}
* **State**: Amorphous
* **System Type**: {space_group}

### Task Requirements
Based *strictly* on the retrieved context, output a JSON with the following refined metrics.

#### 1. Performance_Score (-1.0 to +1.0)
Evaluate the RT Li-ion conductivity ($\sigma_{Li}$).
* **1.0 (Superionic Glass)**: $\sigma_{Li} \ge 10^{-3}$ S/cm. Comparable to liquid electrolytes or sulfides. Excellent performance.
* **0.5 (Good Conductor)**: $10^{-5} \le \sigma_{Li} < 10^{-3}$ S/cm. Practical for thin-film batteries or composite cathodes. Typical for optimized Li2CO3-LiCl systems.
* **0.0 (Moderate/Average)**: $10^{-7} \le \sigma_{Li} < 10^{-5}$ S/cm. Typical for unoptimized oxide glasses.
* **-0.5 (Poor Conductor)**: $\sigma_{Li} < 10^{-7}$ S/cm. High resistance, likely due to poor glass formation or crystallization.
* **-1.0 (Insulator)**: Electronic insulator with negligible ionic conductivity.

#### 2. Process_Sensitivity (0.0 to 1.0)
Assess sensitivity to **Quenching Rate, Moisture, and Phase Separation**.
* **0.0 (Robust)**: Stable glass, easy to form, air-stable (Rare for chlorides).
* **0.5 (Quench Dependent)**: Conductivity depends heavily on **Cooling Rate** (e.g., requires melt-quenching or liquid N2 cooling to prevent crystallization).
* **0.8 (Hygroscopic)**: Contains hygroscopic chlorides (LiCl, AlCl3). Handling in Argon glovebox is strictly required; moisture destroys conductivity.
* **1.0 (Phase Separation Critical)**: System is prone to separating into insulating phases (e.g., pure Li2CO3 crystals) if composition/temperature deviates slightly. Hard to obtain homogeneous glass.

#### 3. Self_Confidence (0.0 to 1.0) with "Amorphous vs Crystalline" Awareness
* **1.0**: Consistent Experimental data (EIS measurement on glass samples).
* **0.8**: High-level Simulation (Ab Initio Molecular Dynamics - AIMD) on amorphous structures.
* **0.3 (Crystalline Warning)**: Context only provides data for the **Crystalline** counterparts (e.g., Crystalline Li2CO3 or LiCl), not the **Glassy** mixture.
    * *Reasoning*: Amorphous phases usually have higher conductivity than their crystalline parents (isotropic pathways, open volume). If data is for crystal, downgrade confidence significantly.
* **0.0**: No specific data found.

### Output Format (Strict JSON)
```json
{
  "Performance_Score": <float>,
  "Process_Sensitivity": <float>,
  "Self_Confidence": <float>,
  "Reasoning": "<Concise explanation: Mention glass transition temperature (Tg), doping effect of MCl, or moisture sensitivity.>",
  "Key_Reference": "<Short citation if available>"
}
```
"""