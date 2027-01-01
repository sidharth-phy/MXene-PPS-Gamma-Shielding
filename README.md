# Gamma-ray shielding of Ti3C2O2 MXene / PPS composites

Geant4 source code, run automation, datasets and the scripts behind every figure and
table of the manuscript, for the two-phase Monte Carlo study of oxygen-terminated
Ti3C2O2 MXene in a polyphenylene sulphide (PPS) matrix, benchmarked against Pb, W, BaSO4
and Bi2O3 fillers. The work is fully simulated: no physical specimen or apparatus was
used.

Everything needed to reproduce the linear and mass attenuation coefficients, the tables
and the figures reported in the manuscript and its Supplementary Material is in this
repository.

## What was simulated

Thirty-one composite formulations (pure PPS plus five fillers at 5, 10, 15, 20, 25 and
30 wt %), five slab thicknesses (2, 4, 6, 8 and 10 mm) and ten photon energies, at
10^7 primary photon histories per run. The six original energies are the customary
rounded line energies of common check sources. The four added energies are the
LNHB/DDEP evaluated line energies, used unrounded:

| Energy (keV) | Source | Campaign |
|---|---|---|
| 59.5 | Am-241 | original six |
| 80.9979 | Ba-133 | added |
| 122.06065 | Co-57 | added |
| 241.997 | Pb-214 (Ra-226 chain) | added |
| 356 | Ba-133 | original six |
| 511 | Na-22 | original six |
| 662 | Cs-137 | original six |
| 834.848 | Mn-54 | added |
| 1173 | Co-60 | original six |
| 1332 | Co-60 | original six |

The four added energies were run with the code of release v1.5.0 (commit 98b8b27)
unchanged: same geometry, materials, physics list, cuts, thicknesses, histories and
detector response. The run drivers differ only in the energy list, the output file names
and added safety checks (a refusal to overwrite results, an abort if a material is not
found, and in Phase 2 a check that the intended material was built), and, in Phase 1, in
the header line written at the top of each dataset. The docstring of
`phase1-narrow-beam/added_energies/run_phase1_added_energies.py` mentions only the energy
list and the output names; the drivers are left exactly as they were run.

The added energies are written in full in every data file, script and table caption; they
are rounded only in table heads and figure labels.

| | Phase 1 | Phase 2 |
|---|---|---|
| Geometry | vacuum, zero-divergence pencil beam | modelled laboratory: lead collimators, 3" x 3" NaI(Tl), graded-Z castle |
| Scoring | transmitted primary count | total energy deposited in the crystal, Gaussian-broadened |
| Production runs | 930 + 620 = 1,550 | 930 + 620 = 1,550 |
| Calibration runs (G4_Pb, G4_W) | 60 + 40 = 100 | 60 + 40 = 100 |
| Control runs (TiC, TiO2 at 30 wt %) | 60 + 40 = 100 | not applicable |
| Reference (air-disc) runs | not required | 6 + 4 = 10 |
| Total | 1,750 | 1,660 |

In each sum the first number is the six original energies and the second the four
added energies. Grand total 3,410 runs. The Phase 1 control runs sit outside the
31-material design matrix and are described below.

## Layout

```
phase1-narrow-beam/     Geant4 application for the ideal narrow-beam geometry
  added_energies/       run drivers for the four added energies
phase2-digital-twin/    Geant4 application for the modelled laboratory geometry (the laboratory replica)
  added_energies/       run driver and smoke test for the four added energies
analysis/               material properties, comparison with NIST/XCOM, checks, tables
  original_april_2026/  the working scripts printed in the Supplementary Material
figures/                scripts for every figure of the manuscript and Supplementary Material
  published/            the figure files as published, with their md5 values
  v1.5.0/               the scripts of the earlier fifteen-figure arrangement (release v1.5.0)
tables/                 every table of the manuscript and Supplementary Material that holds
                        simulation results, as LaTeX
  templates/            the same tables with each computed number as a placeholder
data/                   reference cross-sections and simulation output
  combined/             the ten-energy result files, merged from the per-campaign files
```

### phase1-narrow-beam

`shielding.cc` with `src/` and `include/`, a `CMakeLists.txt`, visualisation macros under
`macros/`, `run_phase1.py` which drives the 930-run production campaign at the six original
energies by writing a temporary macro per run and parsing the transmitted count from
stdout, and `run_controls.py` which drives the 60-run control campaign for TiC and rutile
TiO2 at 30 wt %. The two control compounds sit outside the 31-material design matrix and
are reported separately in the manuscript.

These two drivers are the ones that were run. For deposit they gained a docstring and
comments, and `run_phase1.py` also gained a `--calibration` option and prints the ratio
column to six decimals; the runs themselves are unchanged. The control drivers refer to
the controls as Table 7, which is Table 3 in the manuscript. The material check in
`run_controls.py` searches only the standard output, while the warning for a missing
material goes to the error stream, so the check would not have stopped a run, although its
docstring says it would; the two added-energy control drivers search both streams. The
control coefficients agree with NIST/XCOM within 1 % at every energy (Table 3 of the
manuscript), so the intended materials were built.

`added_energies/` holds the drivers that ran the same application at the added energies:
`run_phase1_added_energies.py` (80.9979, 122.06065 and 241.997 keV) and
`run_phase1_mn54.py` (834.848 keV), each taking `--calibration` for the G4_Pb and G4_W
runs, and `run_controls_added_energies.py` and `run_controls_mn54.py` for the controls.
The two `smoke_*.mac` macros are the one-run checks made before each campaign.

Scoring is in `src/SteppingAction.cc`. All secondaries are terminated at the end of their
first tracking step, and a primary is counted only if it reaches the detector plane having
lost under 0.1 keV and with a momentum z-component above 0.999999, which enforces the
narrow-beam condition assumed by the Beer-Lambert law and by the NIST/XCOM tabulations.

### phase2-digital-twin

The same absorber set inside a modelled laboratory. `src/DetectorConstruction.cc` builds
the lead primary collimator (10 x 10 x 5 cm, 3 mm bore), the sample disc, the secondary
collimator downstream of the sample (10 x 10 x 3 cm, 5 mm bore), a 0.5 mm aluminium
entrance window, a 76.2 x 76.2 mm NaI crystal and the Al / Cu / Sn / Pb lateral shells.

Scoring is in `src/SteppingAction.cc`. Energy deposited in `NaICrystal` by any particle is
added to the event total. Any track other than the primary that takes a step in one of the
three lead volumes, `SourceColl`, `MidColl` or `PbCastle`, is killed at the end of that
step, wherever it was produced. The primary photon (track 1) is never killed and is
tracked on after scattering, as stated in Section 2.4 of the manuscript. The comment above
that code speaks of secondaries created inside the lead, but the test is on the volume of
the step, so a secondary that enters the lead from outside is killed as well. The comment
at line 25 says "we measure" the full energy deposition; it means the energy that the
simulation scores in the crystal. In the same way, "no measurable contribution" in the
comment at line 42 means no contribution that would show in the simulated counts.

The constants at the head of `src/DetectorConstruction.cc` are marked `[LAB]`, with a
comment asking for them to be checked against the real laboratory set-up before the
campaign. No apparatus was built or measured. The marked values are the modelled
dimensions given above and in the manuscript, and every Phase 2 run used them. No C++ file
has changed since release v1.5.0, which ran the added energies, so the comments are left as
they stand.

The folder name `phase2-digital-twin` and the CMake project names `ShieldingTwin` (Phase
1) and `ShieldingExactTwin` (Phase 2), the second of which also appears in the header
lines of the Phase 2 datasets, are working names from an early stage. The manuscript calls
the Phase 2 geometry the laboratory replica; it is a model only, and no physical apparatus
exists.

Some other comments in the Phase 2 code are older than the manuscript and are left as they
were run. The constant `NIST_A` = 2.06 keV^0.5 in `run_phase2.py`,
`added_energies/run_phase2_added_energies.py` and `quick_check_phase2.py` is the
resolution coefficient of Eq. (3) of the manuscript; its name does not mean that it comes
from NIST. The comments in the two run drivers and in `src/EventAction.cc` that call the
2.06 sqrt(E) rule validated, realistic for NaI or a Saint-Gobain value do not describe a
check made in this work. The manuscript treats it as an assumed resolution, wider than
real 3" x 3" detectors at 59.5 keV and slightly wider at 662 keV (Section S5.4 of the
Supplementary Material); the 8.0 % FWHM at 662 keV in those comments and in Table S8 is
2.06 sqrt(662)/662. The comment in `shielding.cc` that the Livermore data are validated
down to 250 eV is out of date; the manuscript gives 100 eV, the lower limit set in
G4EmLivermorePhysics. The 95.4 % in the window comment of `run_phase2_added_energies.py` is the
+/- 2 sigma fraction of a Gaussian, 95.45 %, rounded down; the window actually summed
holds 95.46 to 96.15 %, as stated below. The window comment of `run_phase2.py` was brought
up to date in release v2.0.0; nothing else in that driver has changed since v1.5.0. In
`quick_check_phase2.py`, "Phase 1 validated" means the Phase 1 value that agrees with
NIST/XCOM, "real lab conditions" means the modelled laboratory geometry, and "its own
measured baseline" means the count of its own simulated air-disc run at 59.5 keV. The word
"Validated" in the name and header of `Phase2_Data_Validated.txt` refers to the checks of
the derived columns, not to a measurement.

`src/EventAction.cc` accumulates energy deposited in the crystal and applies Gaussian
broadening with FWHM = 2.06 sqrt(E) keV. `src/RunAction.cc` writes a 1 keV-per-bin
spectrum from 0 to 1500 keV (1,500 bins). `run_phase2.py` integrates each spectrum over a
+/- 2 sigma window about the photopeak and divides by the air-disc reference count for that
energy. It sums bins int(E - 2 sigma) to int(E + 2 sigma), and bin i holds pulse heights
from i to i + 1 keV, so the window edges are rounded outwards to whole bins: the sum always
contains E +/- 2 sigma and holds 95.46 to 96.15 % of the Gaussian area, against 95.45 % for
an exact +/- 2 sigma window. `added_energies/run_phase2_added_energies.py` is the
same driver with the four added energies, its own output names, a refusal to start if its
results file already exists and two checks that the intended material was built;
`added_energies/smoke_phase2.py` is the one-run check made before that campaign.

The primary is a zero-divergence pencil beam fired along the collimator bore axis, chosen
to save computing time, so no primary strikes the collimator body.

### analysis

| Script | Produces |
|---|---|
| `composite_density.py` | Composite densities from the inverse rule of mixtures |
| `elemental_fractions.py` | Elemental mass fractions for the Geant4 `AddElement` calls |
| `effective_atomic_number.py` | Z_eff by Mayneord's power law, m = 2.94 |
| `lab_mass_recipe.py` | Masses of filler and matrix that a 50 mm x 2 mm disc would need (none was made) |
| `nist_comparison.py` | Phase 1 against NIST/XCOM. With no arguments it regenerates `data/phase1/Phase1_Validation_Dataset.csv` (six energies); with `--nist`, `--master`, `--out` and `--summary` it runs all ten energies (command below) |
| `verify_phase2_derived.py` | Checks every derived column of `data/phase2/Phase2_Data_Validated.txt` against the counts it came from and against the NIST/XCOM reference. Writes nothing |
| `verify_phase2_spectra.py` | Re-derives every Phase 2 count, I and I0, at all ten energies from the spectrum files, using the window code imported from the two run drivers. Writes nothing |
| `make_tables.py` | Rebuilds every table of the manuscript and Supplementary Material that holds simulation results, from the datasets; `--check` compares them byte for byte with `tables/` |
| `merge_ten_energies.py` | Writes the three files in `data/combined/` from the per-campaign files and checks every merged value against its source. Run with no arguments to regenerate them |

`original_april_2026/` holds the eleven working scripts reproduced as listings in the
Supplementary Material (Section S12). Their code is as it was run; the comments and the
wording of the progress messages were shortened for print, exactly as in the listings, and
the original local file paths are kept. They are a record of how the first analysis was
done; the scripts above are the ones that reproduce the reported numbers. Four of them,
`Density_at_different_weigth_percentage.py`, `effective_atomic_number.py`,
`mass_for_diff_filler.py` and `wi_calculation.py`, read no input file and run as they are.
`Graph_Plotting.py` runs once the folder named at its top is changed to `data/phase2/`,
and `HVL_and_RPE.py` and `LAC_vs_weight_percentage.py` once the file named at their top is
changed to `data/phase2/Phase2_Data_Validated.txt`; all three save their figures in that
folder. The other four expect inputs laid out as on the original machine.
`Final_code_summation.py` reads an Excel copy of `data/phase2/Phase2_Data_Validated.txt`,
which is not deposited, and `masterscript.py` and `spectra_plotting.py` look for the
spectra in one folder per energy, whereas `data/phase2/spectra/` holds them all in one
folder. To run these three, the local paths at the top of each script, and the output path
near the end of `masterscript.py`, must be changed, the text file converted to an .xlsx
sheet with one column per field, and each energy folder made a link to
`data/phase2/spectra/`. `final_analysis.py` reads `NIST Updated Values.txt` and
`Phase1_Master_Dataset.txt` from the folder it is run in, so
`data/reference/NIST_XCOM_values.txt` and `data/phase1/Phase1_Master_Dataset.txt` have to
be copied there under those names. It also expects each NIST/XCOM block to be headed by
the material name used in the datasets, such as `Pb_30Wt` or `PPS_0Wt`, where the
deposited file has `30 Pb` and `100% PPS`; with the headings left as they are it still
runs, but the two NIST columns and the error column of its output read N/A. The two
control blocks at the end of the file, headed `30 TiC (control)` and `30 TiO2 (control)`,
have to be deleted: left in, their values replace those of `Ti3C2O2_30Wt`, the block
before them, and renamed `TiC_30Wt` and `TiO2_30Wt` they stop the script with a KeyError,
since it holds no density for either. Its NIST values are those of the eighth column, the
total without coherent scattering, so they differ from the ones in
`data/phase1/Phase1_Validation_Dataset.csv`, as Section S12 of the Supplementary Material
notes.

`composite_density.py` takes filler densities of Pb 11.34, BaSO4 4.50, W 19.25, Bi2O3 8.90
and Ti3C2O2 5.44 g/cm3, with PPS at 1.35 g/cm3, and TiC 4.93 and TiO2 4.23 g/cm3 for the
two control compounds. These are the values that produced the composite densities
hard-coded in both `DetectorConstruction.cc` files. The Ti3C2O2 value is the working
density of the manuscript (Section 2.1); Section S2.2 and Table S19 of the Supplementary
Material give its bounds and the results at each.

The elemental mass fractions in the two applications were entered independently and agree
to four decimals, with a difference of one unit in the fourth decimal for nine of the
thirty composites, which comes from rounding. Thirteen of the 33 sets in Phase 1 and six
of the 31 in Phase 2 sum to 0.9999 or 1.0001, which Geant4 renormalises without a
warning. The induced difference in attenuation is less than 0.06 %. The fractions are left
as they were run, so that the deposited material definitions are the ones that produced the
deposited data.

### figures

`render_all_final.py` draws every figure of the manuscript (Figs 1 to 5) and of the
Supplementary Material (Figs S1 to S15). Figs 1 to 5 and S13 to S15 are written as PDF, all
but Figs 1 and S13 with a PNG preview, and Figs S1 to S12 as PNG:

    python3 figures/render_all_final.py figures_out

| Script | Draws |
|---|---|
| `fig1_fig2_schematics.py` | Fig. S13, Ti3C2O2 structure; Fig. 1, Phase 1 and Phase 2 geometry (from the v1.5.0 schematic scripts, with three label positions moved; the edits are listed at the head of the script) |
| `render_ten_energy_figures.py` | runs `fig3_series.py` to `fig8_litcomp.py` |
| `fig3_series.py` | Fig. S14 |
| `fig4_replica.py` to `fig7_zeff.py` | Figs 2 to 5 |
| `fig8_litcomp.py` | Fig. S15 |
| `supp_figures.py` | Fig. S1 (sections of the Phase 2 geometry), Figs S2 to S11 (the per-energy series) and Fig. S12 (the transmitted spectra) |
| `tenE_data.py` | reads the datasets and computes the coefficients; `tenE_style.py` sets the type sizes; `tenE_check.py` is the layout check every figure prints |

Figure numbers in this file are those of the manuscript and its Supplementary Material. The
file and script names were given before the figures were renumbered, so the number in a name
is not the figure number: `fig2` and `fig4` to `fig7` are Figs 1 to 5, and `fig1`, `fig3`
and `fig8` are Figs S13, S14 and S15. The comments inside the scripts also keep the earlier
numbers.

A line starting `PROBLEM` in the output means that figure must not be used. The scripts
need numpy and matplotlib. Drawn with Python 3.13, matplotlib 3.11.2, numpy 2.5.3 and
fonttools 4.67.0 on Linux, `fig2.pdf` to `fig8.pdf` came out byte for byte the same as the
submitted ones; matplotlib embeds the fonts with fonttools, and another fonttools version
or zlib build can change the bytes of every PDF, but not what it draws. `fig1.pdf` and the PNG
files can still differ slightly, by a pixel or two in size or in where text falls, since the
placing of text on the pixel grid can differ between builds of matplotlib; the plotted
values do not depend on the machine.

`published/` holds the figure files exactly as they appear in the manuscript and the
Supplementary Material (`fig1.pdf` to `fig8.pdf`, named as above, and Figs S1 to S12, as
PNG), so that they can be viewed without running anything. Its README gives the figure
number, the script and the md5 of each file. On the machine that drew them, the scripts
reproduce them byte for byte, except `sections.png`, which they reproduce pixel for pixel.

`v1.5.0/` holds the scripts of the earlier fifteen-figure arrangement, moved here from
`figures/` so that release v1.5.0 can still be reproduced from this tree. The only code
change is one line in `render_all.py` and in each of the six scripts that draw the data
figures, which sets the repository root one folder further up; the figures they draw are
unchanged (`python3 ../figures/v1.5.0/render_all.py` from a `build/` folder). In
`superseded/fig_hvl_rpe.py` and `superseded/fig_summary.py` seven comments that described
past edits were removed or reworded; their code is unchanged. The three scripts in
`superseded/` need their input path given, as they already did in v1.5.0. See
`figures/v1.5.0/README.md`.

### tables

`tables/` holds the five manuscript tables (`table1_config.tex` to `table5_lit.tex`) and the
fourteen Supplementary tables that hold simulation results, Tables S6 to S19
(`tables/supplementary/S06` to `S19`, numbered as in the Supplementary Material). Tables S1
to S5 (material inputs) and S20 (the list of printed scripts) hold no simulation results and
are not here. Each file is the table exactly as it appears in the manuscript or the
Supplementary Material. `tables/templates/` holds the same files with every simulation
result in the body of a table replaced by a placeholder naming the quantity, for example
`@@mu1|Pb_30Wt|59.5|4@@` for the Phase 1 coefficient of 30 wt % Pb/PPS at 59.5 keV to four
decimals. `analysis/make_tables.py` computes every placeholder from the datasets and writes
the tables; with `--check` it confirms that the result is identical to `tables/`:

    python3 analysis/make_tables.py --check tables_out

Everything else is kept as written: column heads, the configuration rows and run counts of
Table 1, the literature values in Table 5, the prose cells of Tables S6 and S19, and the
captions. Some captions quote numbers taken from the results (for example the ranges in
the caption of Table S17); those are text in the template, so `--check` does not recompute
them. The numbers in the result cells of Tables 1 and S19 are computed.

### data

`reference/NIST_XCOM_values.txt` holds NIST/XCOM mass attenuation coefficients for the 31
composites and the two controls at the six original energies;
`reference/NIST_XCOM_values_added_energies_mixture.txt` holds them for the 31 composites,
the two controls and G4_Pb and G4_W at the four added energies, and
`reference/NIST_XCOM_values_added_energies.txt` holds the elemental XCOM values at the added
energies and the mixture-rule composite coefficients computed from them. The eight columns
are photon energy, coherent scattering, incoherent scattering, photoelectric absorption,
pair production in the nuclear field, pair production in the electron field, total
attenuation with coherent scattering and total attenuation without coherent scattering.
Column 7, the total with coherent scattering, is the column used throughout, because the
Phase 1 counter rejects coherently scattered photons along with every other interaction.
XCOM prints energies to four significant figures, so 80.9979 keV appears as 8.100E-02 MeV;
each run energy is matched to the XCOM row within half a unit in the fourth figure.

`phase1/` holds the six-energy datasets: 930 production rows, 60 calibration rows, 60
control rows and the derived validation CSV carrying per-thickness and averaged
coefficients alongside the NIST values. `phase1_added/` holds the same three kinds of
dataset for the added energies, one set for 80.9979, 122.06065 and 241.997 keV
(`*_AddedEnergies_Dataset.txt`) and one for 834.848 keV (`*_Mn54_Dataset.txt`), with the run
logs, the smoke-test logs, an independent mixture-rule screen at 834.848 keV written before the
calibration and control runs (`notes/`) and `provenance.txt`.

`phase2/` holds the 990-row six-energy photopeak dataset and `Phase2_Data_Validated.txt`,
the derived file the v1.5.0 figures are drawn from. The derived file repeats the `I0` and
`I` columns of the master dataset unchanged and adds per-thickness and five-point averaged
coefficients, the NIST/XCOM reference values and the signed deviations from them. Eight
rows carry `N/A` where complete attenuation left no transmitted count to take a logarithm
of. `phase2_added/` holds the 660-row dataset for the added energies,
`Phase2_AddedEnergies_Coefficients_vs_Phase1.csv` with the Phase 1 and Phase 2 coefficients
at those energies and the difference between them, the run logs and `provenance.txt`.
The `~/` paths in the two `provenance.txt` files are on the machine that ran the
campaigns, and their `codes/`, `data/` and `spectra_added/` paths are working folders of
that machine; nothing in this repository depends on them. The files they name are all
here: the drivers and smoke tests in the `added_energies/` folders of the two
applications, the logs in `data/phase1_added/logs/` and `data/phase2_added/logs/`, the
834.848 keV screen in `data/phase1_added/notes/`, the XCOM files in `data/reference/`, and
the datasets, the coefficient file and the spectra in `data/phase1_added/`,
`data/phase2_added/` and `data/phase2_added/spectra/`. Those files were written when the
runs were made, so "the release cited in the manuscript" in
`data/phase1_added/provenance.txt` means v1.5.0, the release cited at that time, and
"measured for pure G4_Pb" there means the deviation found in the simulated G4_Pb
calibration runs. The remark there that G4_W at 59.5 keV has no counts holds for the slabs
of 4 mm and more; the 2 mm slab passed 8 photons.

`phase2/spectra/` holds all 996 six-energy spectrum CSVs (990 production runs and six
air-disc reference runs) and `phase2_added/spectra/` all 664 added-energy ones (660 and
four). Each file is a 1 keV-per-bin histogram from 0 to 1500 keV. The first column holds
the lower edge of each bin: the row labelled i counts pulse heights from i to i + 1 keV.
The 996 six-energy files were written by the original build, which headed that column
`bin_centre_keV`; the deposited `RunAction.cc`, which wrote the 664 added-energy files,
heads it `bin_lower_edge_keV`. Only the label differs. The files are left as they were
written. Integrating one over the photopeak window of its run driver reproduces the
matching `I` column count for count, and the reference files (`spec_BASELINE_*`) reproduce
`I0` the same way; `verify_phase2_spectra.py` makes that check over all 1,650 rows.

`Phase1_Validation_Dataset.csv` column definitions: `Ratio (I/I_0)` is the transmitted
fraction, `Abs. sigma(T)` is sqrt(I)/I_0, `LAC_sim` and `MAC_sim` are the per-thickness
coefficients, `Avg LAC_sim` and `Avg MAC_sim` are the five-point means that the manuscript
reports, and the two `% Error` columns are signed deviations of those means from the
NIST/XCOM values. `Abs. Poisson Error` in the master datasets is the same quantity as
`Abs. sigma(T)`.

`combined/` holds the ten-energy results in one place, made by
`analysis/merge_ten_energies.py` from the per-campaign files above, which remain the
deposited record:

- `Phase1_Validation_Dataset_AllEnergies.csv`: all 1,550 Phase 1 runs of the 31 composites
  at the ten energies, with the per-thickness and averaged coefficients and the NIST/XCOM
  comparison, in the layout of `phase1/Phase1_Validation_Dataset.csv`.
- `Phase1_Deviation_by_Energy_AllEnergies.csv`: the mean and largest absolute deviation from
  NIST/XCOM at each energy and over all 310 pairs.
- `Phase2_Coefficients_AllEnergies.csv`: the Phase 1 and Phase 2 linear attenuation
  coefficients of all 33 materials at the ten energies, and the Phase 2 to Phase 1
  difference, in the layout of `phase2_added/Phase2_AddedEnergies_Coefficients_vs_Phase1.csv`.

These are the files to use for the reported results. The script checks that every
six-energy row of the Phase 1 validation file and every row of the added-energy coefficient
file reappear unchanged, and that every six-energy average agrees with the value printed in
`Phase2_Data_Validated.txt` and `Phase1_Validation_Dataset.csv`.

## Reproducing the reported numbers

From the repository root, with Python 3. The figure scripts need numpy and matplotlib;
`composite_density.py`, `effective_atomic_number.py` and `lab_mass_recipe.py` need pandas;
the other scripts directly in `analysis/` need only the standard library.
`pip install -r requirements.txt` installs these three packages together with pillow and
scipy, which only the `figures/v1.5.0` scripts use, and openpyxl, which the two Excel
scripts in `analysis/original_april_2026` use:

```bash
python3 analysis/verify_phase2_spectra.py          # every Phase 2 count from the spectra
python3 analysis/merge_ten_energies.py combined_out # the data/combined files, with checks
python3 analysis/make_tables.py --check tables_out # every table, compared with tables/
python3 figures/render_all_final.py figures_out    # every figure
```

The files written to `combined_out` are identical to those in `data/combined/`. The
ten-energy comparison gives a mean absolute deviation from NIST/XCOM of 0.2602 % over the
310 composite-energy pairs, largest 2.4193 % (30 wt % Pb/PPS at 80.9979 keV). The same
comparison can be run directly with `nist_comparison.py`:

```bash
python3 analysis/nist_comparison.py \
    --nist data/reference/NIST_XCOM_values.txt \
    --nist data/reference/NIST_XCOM_values_added_energies_mixture.txt \
    --master data/phase1/Phase1_Master_Dataset.txt \
    --master data/phase1_added/Phase1_AddedEnergies_Dataset.txt \
    --master data/phase1_added/Phase1_Mn54_Dataset.txt \
    --out phase1_ten_energies.csv --summary phase1_summary.csv
```

## Building

```bash
source /path/to/geant4-install/bin/geant4.sh
cd phase1-narrow-beam
mkdir build && cd build
cmake .. && make -j$(nproc)
```

Then run the campaign from the build directory:

```bash
python3 run_phase1.py                 # 930 production runs, six energies
python3 run_phase1.py --calibration   # 60 calibration runs on G4_Pb and G4_W
python3 run_controls.py               # 60 control runs on TiC and TiO2 at 30 wt %
```

The build copies `run_phase1.py`, `run_controls.py` and the visualisation macros next to
the executable. The drivers in `added_energies/` are copied there by hand and run the same
way:

```bash
python3 run_phase1_added_energies.py                # 465 production runs
python3 run_phase1_added_energies.py --calibration  # 30 calibration runs
python3 run_phase1_mn54.py                          # 155 production runs
python3 run_phase1_mn54.py --calibration            # 10 calibration runs
python3 run_controls_added_energies.py              # 30 control runs
python3 run_controls_mn54.py                        # 10 control runs
```

Phase 2 builds the same way. Run `quick_check_phase2.py` first, which executes four short
cases and reports the photopeak windows, before committing to the full campaign:

```bash
python3 quick_check_phase2.py          # four short cases
python3 run_phase2.py                  # 996 runs: 990 at the six original energies, 6 air-disc runs
python3 run_phase2_added_energies.py   # 664 runs: 660 at the four added energies, 4 air-disc runs
```

The 33 materials of each Phase 2 campaign include G4_Pb and G4_W, so the calibration runs
are part of these totals. `run_phase2_added_energies.py` is copied from `added_energies/`
by hand. `run_phase1.py` and `run_phase2.py` overwrite their results file; every other
driver refuses to start if its results file already exists.

The one-run checks made before the added-energy campaigns can be repeated from a build
directory. In Phase 1, copy a macro from `added_energies/` there and run, for example,
`./shielding smoke_Ti3C2O2_30Wt_2mm_80.9979keV.mac`, which prints the number of primaries
fired and the surviving count. In Phase 2, copy
`added_energies/run_phase2_added_energies.py` and `added_energies/smoke_phase2.py` there
and run `python3 smoke_phase2.py`; it runs one case through the driver's own code and
leaves only `smoke_spectra/` and `smoke_geant4.log`. The logs of the original checks are
in `data/phase1_added/logs/` and `data/phase2_added/logs/`.

## Environment

Geant4 11.3.2, physics list FTFP_BERT with the electromagnetic component replaced by
G4EmLivermorePhysics, which in Geant4 11.x drives the Livermore photon models from the
G4EMLOW data library derived from the EPICS2017 evaluation (G4EMLOW 8.6.1). Default
production cuts throughout, which for the FTFP_BERT reference list is a range cut of 0.7 mm.

The run manager comes from `G4RunManagerFactory`. The six original energies were run with
an earlier build that called the factory with no argument, which gives the default
task-based multithreaded run manager. The code deposited here passes
`G4RunManagerType::SerialOnly`, and the four added energies were run with it. Rerunning an
original case with the original build reproduced its count digit for digit, both by
default and with two threads forced, so the counts do not depend on the thread count. The
deposited serial build does not reproduce the original counts digit for digit. It shifts
the coefficients of five test cases at 59.5 keV by 0.30 % or less, which is 0.2 to 2.4
binomial standard deviations.

No random number seed is set anywhere in this code, so the default random engine and seeds
of Geant4 11.3.2 are used. At the six original energies every event was seeded from a
master generator with the same starting state, so every run at an energy replays one
photon sequence and the five thickness counts of a series are nested, not independent
samples. Each serial run at the added energies starts the default engine from the same
state but is not reseeded at each event, so the thickness runs drift apart almost at once
and are close to independent, although Phase 1 runs of similar formulations at one
thickness stay partly in step.

## How the coefficients were extracted

A coefficient was computed at each of the five thicknesses as mu = ln(I0/I)/x, and the
five values were averaged. Each per-thickness value is anchored at the origin by
construction, since I equals I0 at zero thickness. The reported coefficient is that mean,
not a fitted regression slope.

For the two calibration materials, G4_Pb and G4_W, a thicker slab passes no photon at the
lowest energies. There the coefficient comes from the 2 mm run alone, and G4_W at
80.9979 keV, where even the 2 mm run passes none, has no coefficient. The calibration
materials are not part of the 31-composite results.

In Phase 1, I0 is the number of primaries fired and carries no counting uncertainty. In
Phase 2, I0 is the photopeak integral from an air-disc reference run at the same energy:
8,271,445 at 59.5 keV, 8,826,325 at 80.9979 keV, 9,203,626 at 122.06065 keV, 9,158,583 at
241.997 keV, 8,392,067 at 356 keV, 6,913,935 at 511 keV, 5,828,808 at 662 keV, 4,928,605 at
834.848 keV, 3,835,531 at 1173 keV and 3,487,416 at 1332 keV.

## Citation

If you use this code or these datasets, please cite release v2.0.2 by its DOI below, and the
associated manuscript once it is published. `CITATION.cff` gives the citation details.

Every release is archived on Zenodo. The concept DOI
[10.5281/zenodo.23406292](https://doi.org/10.5281/zenodo.23406292) always resolves to the
latest version. Release v2.0.2, the ten-energy deposit described in the manuscript, is
[10.5281/zenodo.25857148](https://doi.org/10.5281/zenodo.25857148).
Releases v2.0.1, [10.5281/zenodo.25637447](https://doi.org/10.5281/zenodo.25637447), and
v2.0.0 hold the same data, simulation code and computed values, before corrections to
captions, notes and one figure legend; v2.0.0 is
[10.5281/zenodo.25625740](https://doi.org/10.5281/zenodo.25625740), and release v1.5.0,
the six-energy deposit, is
[10.5281/zenodo.24348894](https://doi.org/10.5281/zenodo.24348894).

## Licence

The code, datasets, tables and figures in this repository are released under the MIT
licence; see `LICENSE`. The NIST/XCOM values in `data/reference/` were generated with the
NIST XCOM photon cross-section database (Berger et al., version 1.5, NIST Standard
Reference Database 8, [10.18434/T48G6X](https://doi.org/10.18434/T48G6X)), or computed
from its output, and are included for comparison only; they are not covered by the MIT
licence.
