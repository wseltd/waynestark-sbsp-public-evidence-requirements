**Table 1. Architecture revisions, kept separate by the fail-closed rule.**

| revision | date | delivered power | frequency | rectenna | mass figure | authority |
|---|---|---|---|---|---|---|
| REV_2019_CASSIOPEIA_ORIGINAL | 2019 | 2,050 MW_AC (4-sun GLP; 2 GW headline) | 2.45 / 5.8 GHz | ~2,000 ha/GW | 2,010 t (4-sun GLP; 2,000 t headline) | verified_primary_source (Cash 2019, Table 2) |
| REV_2023_CASSIOPEIA_4SUN_LEGACY | 2021 endpoints / 2023 architecture | 2 GW to grid | 2.45 GHz | ellipse 6.7 x 13 km | 2,000 t (boundary UNRESOLVED) | verified_primary_source |
| REV_2026_SPACE_SOLAR_650 | 2026-02-12 | 650 MW peak | 5.8 GHz | circle 6.7 km | 970.15 t implied | manufacturer_claimed, not verified |

**Table 2. Every public value used, with provenance and technology class. A dash is an absence, never a zero.**

| revision | key | value | unit | provenance | technology | source |
|---|---|---|---|---|---|---|
| 2023_CASSIOPEIA_4SUN_LEGACY | beam_capture_efficiency | 0.82 | 1 | DIRECT_SOURCE_VALUE | FUTURE_MODELLED | SRC_CASH_2023_CSAR printed slide 15 (PDF p. 16; historically slide 14) |
| 2023_CASSIOPEIA_4SUN_LEGACY | capture_area_m2 | 8.278e+06 | m^2 | SELECTED_SCENARIO_ASSUMPTION | - | DERIVED SELECTED for this scenario; equivalently an assumed intercepted 11.3000 GW at AM0 1365 W/m^2 (exact 11.300016 GW) |
| 2023_CASSIOPEIA_4SUN_LEGACY | dc_to_rf_efficiency | 0.85 | 1 | DIRECT_SOURCE_VALUE | FUTURE_MODELLED | SRC_CASH_2023_CSAR printed slide 15 (PDF p. 16; historically slide 14) |
| 2023_CASSIOPEIA_4SUN_LEGACY | delivered_power_w | 2e+09 | W | DIRECT_SOURCE_VALUE | FUTURE_MODELLED | SRC_FN_2021_ENGFEAS section 2.1 |
| 2023_CASSIOPEIA_4SUN_LEGACY | design_margin_fraction | - | 1 | UNRESOLVED | - | NONE - |
| 2023_CASSIOPEIA_4SUN_LEGACY | end_of_life_efficiency | - | 1 | UNRESOLVED | - | NONE - |
| 2023_CASSIOPEIA_4SUN_LEGACY | final_dc_to_grid_efficiency | 0.949 | 1 | DERIVED_FROM_ASSUMPTION | - | DERIVED P_grid / (A_capture_assumed * q_rect); inherits the assumed area |
| 2023_CASSIOPEIA_4SUN_LEGACY | frequency_hz | 2.45e+09 | Hz | DIRECT_SOURCE_VALUE | FUTURE_MODELLED | SRC_FN_2021_ENGFEAS section 3.1.4 |
| 2023_CASSIOPEIA_4SUN_LEGACY | hcpv_assembly_areal_mass_kg_per_m2 | - | kg/m^2 | UNRESOLVED | - | NONE - |
| 2023_CASSIOPEIA_4SUN_LEGACY | illumination_taper_db | - | dB | UNRESOLVED | - | NONE - |
| 2023_CASSIOPEIA_4SUN_LEGACY | local_pv_to_rf_integration | 1 | 1 | DIRECT_SOURCE_VALUE | FUTURE_MODELLED | SRC_CASH_2023_CSAR slide 28 |
| 2023_CASSIOPEIA_4SUN_LEGACY | mass_boundary_definition | - | enumeration | UNRESOLVED | - | SRC_FN_2021_ENGFEAS - |
| 2023_CASSIOPEIA_4SUN_LEGACY | microscale_concentration_ratio | 125 | 1 | DERIVED_FROM_DIRECT_VALUES | FUTURE_MODELLED | DERIVED 500 / 4 |
| 2023_CASSIOPEIA_4SUN_LEGACY | optical_efficiency | 0.799 | 1 | DIRECT_SOURCE_VALUE | FUTURE_MODELLED | SRC_CASH_2023_CSAR printed slide 15 (PDF p. 16; historically slide 14) |
| 2023_CASSIOPEIA_4SUN_LEGACY | peak_ground_power_density_w_per_m2 | 230/240/245 | W/m^2 | CONFLICTING_PUBLIC_VALUES | FUTURE_MODELLED | MULTIPLE ENGFEAS 2.1, EXECSUM body, EXECSUM p.14 |
| 2023_CASSIOPEIA_4SUN_LEGACY | photovoltaic_efficiency | 0.394 | 1 | DIRECT_SOURCE_VALUE | NAMED_IN_SOURCE | SRC_CASH_2023_CSAR printed slide 15 (PDF p. 16; historically slide 14) |
| 2023_CASSIOPEIA_4SUN_LEGACY | platform_mass_boundary_kg | 2e+06 | kg | DIRECT_SOURCE_VALUE | FUTURE_MODELLED | SRC_FN_2021_ENGFEAS section 3.2 (corroborating Cash 2019 Acta Astronaut. 159:170-178 Sec. 1.5) |
| 2023_CASSIOPEIA_4SUN_LEGACY | rectenna_geometry_m | - | m x m | DIRECT_SOURCE_VALUE | FUTURE_MODELLED | SRC_FN_2021_EXECSUM p.14 and body |
| 2023_CASSIOPEIA_4SUN_LEGACY | redundancy_factor | - | 1 | UNRESOLVED | - | NONE - |
| 2023_CASSIOPEIA_4SUN_LEGACY | reflector_areal_mass_kg_per_m2 | - | kg/m^2 | UNRESOLVED | - | NONE - |
| 2023_CASSIOPEIA_4SUN_LEGACY | rf_panel_areal_mass_kg_per_m2 | - | kg/m^2 | UNRESOLVED | - | NONE - |
| 2023_CASSIOPEIA_4SUN_LEGACY | rf_to_dc_efficiency | 0.85 | 1 | DIRECT_SOURCE_VALUE | FUTURE_MODELLED | SRC_CASH_2023_CSAR printed slide 15 (PDF p. 16; historically slide 14) |
| 2023_CASSIOPEIA_4SUN_LEGACY | station_keeping_reserve_kg | - | kg | UNRESOLVED | - | NONE - |
| 2023_CASSIOPEIA_4SUN_LEGACY | structure_areal_mass_kg_per_m2 | - | kg/m^2 | UNRESOLVED | - | NONE - |
| 2023_CASSIOPEIA_4SUN_LEGACY | system_concentration_suns | 4 | suns | DIRECT_SOURCE_VALUE | FUTURE_MODELLED | SRC_CASH_2023_CSAR printed slide 28 |
| 2023_CASSIOPEIA_4SUN_LEGACY | total_concentration_ratio | 500 | 1 | DIRECT_SOURCE_VALUE | FUTURE_MODELLED | SRC_CASH_2023_CSAR printed slide 15 (PDF p. 16; historically slide 14) |
| 2023_CASSIOPEIA_4SUN_LEGACY | transmitter_diameter_m | 1600/1700 | m | CONFLICTING_PUBLIC_VALUES | FUTURE_MODELLED | MULTIPLE ENGFEAS section 3.2 vs EXECSUM p.14 |
| 2023_CASSIOPEIA_4SUN_LEGACY | whole_satellite_areal_mass_kg_per_m2 | 0.24 | kg/m^2 | DIRECT_SOURCE_VALUE | FUTURE_MODELLED | SRC_CASH_2023_CSAR printed slide 15 (PDF p. 16; historically slide 14) |
| 2026_SPACE_SOLAR_650 | atmospheric_transmission | 0.98 | 1 | DIRECT_SOURCE_VALUE | FUTURE_MODELLED | SRC_DESNZ_2026_RAF036 Table 1, p.12 |
| 2026_SPACE_SOLAR_650 | availability_basis | - | 1 | UNRESOLVED | - | NONE - |
| 2026_SPACE_SOLAR_650 | capture_area_m2 | 2.601e+06 | m^2 | DERIVED_FROM_DIRECT_VALUES | - | DERIVED 3.55 GW / 1365 W/m^2 |
| 2026_SPACE_SOLAR_650 | conversion_and_delivery_efficiency | 0.95 | 1 | DIRECT_SOURCE_VALUE | FUTURE_MODELLED | SRC_DESNZ_2026_RAF036 Table 1, p.12 |
| 2026_SPACE_SOLAR_650 | dc_to_rf_and_antenna_efficiency | 0.69 | 1 | DIRECT_SOURCE_VALUE | FUTURE_MODELLED | SRC_DESNZ_2026_RAF036 Table 1, p.12 |
| 2026_SPACE_SOLAR_650 | end_of_life_efficiency | - | 1 | UNRESOLVED | - | NONE - |
| 2026_SPACE_SOLAR_650 | frequency_hz | 5.8e+09 | Hz | DIRECT_SOURCE_VALUE | FUTURE_MODELLED | SRC_DESNZ_2026_RAF036 Table 1, p.12 |
| 2026_SPACE_SOLAR_650 | hcpv_assembly_areal_mass_kg_per_m2 | - | kg/m^2 | UNRESOLVED | - | NONE - |
| 2026_SPACE_SOLAR_650 | illumination_taper_db | - | dB | UNRESOLVED | - | NONE - |
| 2026_SPACE_SOLAR_650 | implied_platform_mass_kg | 9.701e+05 | kg | DERIVED_FROM_DIRECT_VALUES | FUTURE_MODELLED | DERIVED 650,000 kW / 0.67 kW/kg |
| 2026_SPACE_SOLAR_650 | incident_solar_power_w | 3.55e+09 | W | DIRECT_SOURCE_VALUE | FUTURE_MODELLED | SRC_DESNZ_2026_RAF036 Table 1, p.12 |
| 2026_SPACE_SOLAR_650 | mass_boundary_definition | - | enumeration | UNRESOLVED | - | NONE - |
| 2026_SPACE_SOLAR_650 | peak_delivered_power_w | 6.5e+08 | W | DIRECT_SOURCE_VALUE | FUTURE_MODELLED | SRC_DESNZ_2026_RAF036 Table 1, p.12 |
| 2026_SPACE_SOLAR_650 | photovoltaic_efficiency | 0.37 | 1 | DIRECT_SOURCE_VALUE | FUTURE_MODELLED | SRC_DESNZ_2026_RAF036 Table 1, p.12 |
| 2026_SPACE_SOLAR_650 | rectenna_collection_efficiency | 0.77 | 1 | DIRECT_SOURCE_VALUE | FUTURE_MODELLED | SRC_DESNZ_2026_RAF036 Table 1, p.12 |
| 2026_SPACE_SOLAR_650 | rectenna_diameter_m | 6,700 | m | DIRECT_SOURCE_VALUE | FUTURE_MODELLED | SRC_DESNZ_2026_RAF036 Table 1, p.12 |
| 2026_SPACE_SOLAR_650 | rf_panel_areal_mass_kg_per_m2 | - | kg/m^2 | UNRESOLVED | - | NONE - |
| 2026_SPACE_SOLAR_650 | specific_power_kw_per_kg | 0.67 | kW/kg | DIRECT_SOURCE_VALUE | FUTURE_MODELLED | SRC_DESNZ_2026_RAF036 Table 1, p.12 |
| 2026_SPACE_SOLAR_650 | system_concentration_suns | - | suns | UNRESOLVED | - | NONE - |
| 2026_SPACE_SOLAR_650 | transmitter_diameter_m | - | m | UNRESOLVED | - | NONE - |

**Table 3. Power-chain reconstruction. The two chains are never compared stage by stage: the 2026 stages bundle quantities the legacy chain separates.**

| revision | node | value | unit | provenance | note |
|---|---|---|---|---|---|
| legacy | solar intercepted | 11.3000 | GW | DERIVED | capture area x 1365 W/m^2 |
| legacy | optical output | 9.0287 | GW | DIRECT | x 0.799 |
| legacy | photovoltaic DC | 3.5573 | GW | DIRECT | x 0.394 |
| legacy | RF generated | 3.0237 | GW | DIRECT | x 0.85 |
| legacy | rectenna DC | 2.1075 | GW | DIRECT | x 0.82 x 0.85 |
| legacy | grid AC | 2.0000 | GW | DERIVED | x 0.9490 inferred, not published |
| legacy | distribution stage | - | - | UNRESOLVED | not separately represented in the public chain |
| 2026 | incident solar | 3.5500 | GW | DIRECT | Table 1 |
| 2026 | photovoltaic DC | 1.3135 | GW | DIRECT | x 0.37 |
| 2026 | RF emitted | 0.9063 | GW | DIRECT | x 0.69 (bundles antenna emission) |
| 2026 | delivered | 0.649710 | GW | DIRECT | x 0.98 x 0.77 x 0.95; states 650 MW |

**Table 4. Mass boundaries and what is inside them.**

| revision | quantity | value | unit | provenance | note |
|---|---|---|---|---|---|
| legacy | stated platform mass | 2,000 | t | DIRECT_SOURCE_VALUE | boundary definition UNRESOLVED |
| legacy | published areal mass | 0.240 | kg/m^2 of sunlight | DIRECT_SOURCE_VALUE | a total with no subsystem ledger |
| legacy | budget on capture basis | 0.24159 | kg/m^2 | DERIVED | 2.0e6 kg / 8.2784e6 m^2 |
| legacy | internal consistency | 1,986.8 | t | DERIVED | 0.240 kg/m^2 x capture area, against 2,000 t stated |
| 2026 | implied platform mass | 970.15 | t | DERIVED | MANUFACTURER_CLAIM_DERIVED_MASS_TARGET |
| 2026 | budget on capture basis | 0.37303 | kg/m^2 | DERIVED | more generous per unit capture than the legacy budget |
| both | M_fixed | 0 | kg | UNRESOLVED | no public source states any fixed subsystem mass |
| both | M_unresolved | interval | kg | UNRESOLVED | structure, connections, metrology, attitude, station-keeping, radiation and MMOD protection, assembly, redundancy, margin, servicing |

**Table 5. Source blockers. Every row is required by the model and absent, contested or unreachable in the public record.**

| revision | missing value | unit | required precision | status |
|---|---|---|---|---|
| 2023_CASSIOPEIA_VARIANTS | subsystem decomposition of the 0.240 kg/m^2 whole-satellite areal mass | kg/m^2 per named subsystem | +/-0.005 kg/m^2 per subsystem (2%  | BLOCKED_no_public_source |
| 2023_CASSIOPEIA_VARIANTS | reflector and concentrator mass (primary conical film, secondary, microscale o | kg or kg/m^2 | +/-10% of the term | BLOCKED_no_public_source |
| 2023_CASSIOPEIA_VARIANTS | cell mass | kg or kg/m^2 of cell area | +/-10% of the term | BLOCKED_no_public_source |
| 2023_CASSIOPEIA_VARIANTS | radiation-cover mass | kg/m^2 | +/-10% of the term | BLOCKED_no_public_source |
| 2023_CASSIOPEIA_VARIANTS | substrate mass | kg/m^2 | +/-10% of the term | BLOCKED_no_public_source |
| 2023_CASSIOPEIA_VARIANTS | interconnect mass | kg/m^2 | +/-10% of the term | BLOCKED_no_public_source |
| 2023_CASSIOPEIA_VARIANTS | RF-panel areal mass | kg/m^2 | +/-10% of the term | BLOCKED_no_public_source |
| 2023_CASSIOPEIA_VARIANTS | thermal hardware mass | kg or kg/m^2 | +/-10% of the term | BLOCKED_no_public_source |
| 2023_CASSIOPEIA_VARIANTS | primary and secondary structural mass | kg | +/-10% of the term | BLOCKED_no_public_source |
| 2021_CASSIOPEIA_LEGACY_2GW | illumination taper | dB edge taper | +/-1 dB | BLOCKED_no_public_source |
| 2021_CASSIOPEIA_LEGACY_2GW | transmitter diameter | m | +/-50 m, and a statement of which  | CONFLICTING_PUBLIC_VALUES |
| 2021_CASSIOPEIA_LEGACY_2GW | exact 2,000 tonne mass boundary | enumerated inclusions/excl | unambiguous enumeration; no numeri | BLOCKED_no_public_source |
| 2021_CASSIOPEIA_LEGACY_2GW | station-keeping and disposal reserves | kg | +/-20% | BLOCKED_no_public_source |
| 2021_CASSIOPEIA_LEGACY_2GW | redundancy assumption | multiplicative factor >= 1 | +/-0.05 on the factor | BLOCKED_no_public_source |
| 2021_CASSIOPEIA_LEGACY_2GW | design margin | per cent | +/-5 percentage points | BLOCKED_no_public_source |
| 2021_CASSIOPEIA_LEGACY_2GW | BOL and EOL efficiencies with the degradation model | fraction, and rate per yea | +/-1 percentage point; degradation | BLOCKED_no_public_source |
| 2021_CASSIOPEIA_LEGACY_2GW | peak ground power density | W/m^2 | +/-5 W/m^2 and a statement of whic | CONFLICTING_PUBLIC_VALUES |
| 2021_CASSIOPEIA_LEGACY_2GW | which values belong to 2021 vs which to the 2023 variants | assignment, not a number | unambiguous per-parameter assignme | BLOCKED_no_public_source |
| 2021_CASSIOPEIA_LEGACY_2GW | power node | node name | n/a - resolved | RESOLVED_P1_GRID_DELIVERED |
| 2021_CASSIOPEIA_LEGACY_2GW | carrier frequency | GHz | n/a - resolved | RESOLVED_2.45_GHz_for_the_2_GW_class |
| 2021_CASSIOPEIA_LEGACY_2GW | rectenna geometry | m x m | n/a - resolved | RESOLVED_ellipse_6.7_x_13_km,_68.4082_km^2 |
| 2023_CASSIOPEIA_VARIANTS | system and total concentration | suns / ratio | n/a - resolved | RESOLVED_4-sun_system,_500x_total,_125x_microscal |
| 2026_SPACE_SOLAR_FIRST_GEO_650MW | subsystem ledger underlying 0.67 kW/kg | kg per named subsystem | +/-5% per subsystem | BLOCKED_manufacturer_claimed_unverified |
| 2026_SPACE_SOLAR_FIRST_GEO_650MW | transmitter diameter | m | +/-50 m | BLOCKED_not_in_table_1 |
| 2026_SPACE_SOLAR_FIRST_GEO_650MW | illumination taper | dB | +/-1 dB | BLOCKED_no_public_source |
| 2026_SPACE_SOLAR_FIRST_GEO_650MW | RF-panel areal mass | kg/m^2 | +/-10% | BLOCKED_no_public_source |
| 2026_SPACE_SOLAR_FIRST_GEO_650MW | complete HCPV assembly mass | kg | +/-10% | BLOCKED_no_public_source |
| 2026_SPACE_SOLAR_FIRST_GEO_650MW | BOL and EOL efficiencies | fraction | +/-1 percentage point | BLOCKED_no_public_source |
| 2026_SPACE_SOLAR_FIRST_GEO_650MW | radiation environment and lifetime assumptions | years; fluence per year | service life +/-2 yr | BLOCKED_no_public_source |
| 2026_SPACE_SOLAR_FIRST_GEO_650MW | exact mass boundary for 0.67 kW/kg | enumerated inclusions/excl | unambiguous enumeration | BLOCKED_no_public_source |
| 2026_SPACE_SOLAR_FIRST_GEO_650MW | availability and storage treatment; peak vs mean | fraction; MWh | +/-0.01 on capacity factor | BLOCKED_no_public_source |
| 2026_SPACE_SOLAR_FIRST_GEO_650MW | assembly and servicing allocation | kg | +/-20% | BLOCKED_no_public_source |
| 2019_CASSIOPEIA_ORIGINAL | complete text of Cash 2019, Acta Astronautica 159, 170-178 | document | complete text with figures | RESOLVED_retrieved_hash_pinned_cash_2019 |
| ANY | 2021 Cash technical presentation | document | complete slides | ACCESS_BLOCKED_not_located |
| ANY | independent adversarial review of 18 August 2026 | document | complete document | UNAVAILABLE_not_supplied |
| ANY | Caltech HCPV and flexible phased-array papers | document | complete text | PENDING_RETRIEVAL |
| ANY | NASA 1989 photovoltaic-system report | document | complete text | PENDING_RETRIEVAL |
| ANY | NASA 2024 SBSP assessment | document | complete text | PENDING_RETRIEVAL |

**Table 6. Technology-evidence classification. The class states the maturity the evidence examined here supports; the verification status states whether a locator for it is held. NOT_VERIFIED_IN_THIS_AUDIT is a statement about this audit and not a finding that the technology is immature. No entry is in a class that may support a claim that closure holds now.**

| input | subsystem | class | verification status | may support present closure | forbidden as CASSIOPeiA analogue |
|---|---|---|---|---|---|
| azurspace_cp44_triple_junction_cell | HCPV | NAMED_IN_SOURCE | SOURCE_BACKED | NO | no |
| conventional_flown_flexible_blanket | HCPV | UNVERIFIED_BACKGROUND | NOT_VERIFIED_IN_THIS_AUDIT | NO | YES |
| caltech_high_concentration_photovoltaic_demonstration | HCPV | UNVERIFIED_BACKGROUND | NOT_VERIFIED_IN_THIS_AUDIT | NO | no |
| cassiopeia_four_sun_system_concentration | HCPV | FUTURE_MODELLED | SOURCE_BACKED | NO | no |
| cassiopeia_microscale_hcpv_125x | HCPV | FUTURE_MODELLED | SOURCE_BACKED | NO | no |
| cassiopeia_conical_film_reflector | HCPV | FUTURE_MODELLED | SOURCE_BACKED | NO | no |
| astral_ultrathin_radiation_protection | HCPV | FUTURE_MODELLED | NOT_VERIFIED_IN_THIS_AUDIT | NO | no |
| whole_satellite_areal_mass_0p240 | HCPV+RF+structure | FUTURE_MODELLED | SOURCE_BACKED | NO | no |
| solid_state_gan_amplifier_2p45_5p8_ghz | RF | UNVERIFIED_BACKGROUND | NOT_VERIFIED_IN_THIS_AUDIT | NO | no |
| printed_patch_array_panel | RF | UNVERIFIED_BACKGROUND | NOT_VERIFIED_IN_THIS_AUDIT | NO | YES |
| caltech_flexible_phased_array_demonstration | RF | UNVERIFIED_BACKGROUND | NOT_VERIFIED_IN_THIS_AUDIT | NO | no |
| cassiopeia_helical_phased_array | RF | FUTURE_MODELLED | SOURCE_BACKED | NO | no |
| qub_cassie_112_element_cross_helix_array | RF | SUBSCALE_EXPERIMENTALLY_DEMONSTRATED | SOURCE_BACKED | NO | no |
| space_solar_harrier_360_wpt_demonstrator | RF | SUBSCALE_EXPERIMENTALLY_DEMONSTRATED | SOURCE_BACKED | NO | no |
| kilometre_scale_retrodirective_beam_control | RF | FUTURE_MODELLED | NOT_VERIFIED_IN_THIS_AUDIT | NO | no |
| rectenna_installed_areal_mass | RF ground | FUTURE_MODELLED | NOT_VERIFIED_IN_THIS_AUDIT | NO | no |
