# Drawings

Use with `{"when": "...", "show": "ID", "kind": "model", "model": "NAME", "at": [1290, 590], "size": 620}` plus the settings below.
Point at a part with a label: `"to": "ID.part"`. Close-up: `"camera": {"on": "ID.part", "zoom": 2}`. Dim the rest: `"focus": ["part"]`. Hide or keep parts: `"without"`, `"only"`.
Settings marked ~ can be animated smoothly with `move` (for example `"release": 1, "take": 1.4`). Others change at once.
Pictures of all of them are in `design-system/drawings-1.jpg` to `-6.jpg`: look before choosing.

## Chemistry: particles and structure

| name | settings (default) | parts you can point at |
| --- | --- | --- |
| molecule | `formula` "H2O", `style` "ball", `atoms` None, `bonds` None, `charges` None. style: ball (clay atoms), displayed (letters and lines). Or give atoms [["C",0,0],...] and bonds [[0,1,2],...] | BrN, CN, ClN, HN, NN, ON, SN, bondN |
| atom | `symbol` "Na", `shells` None, `charge` "", `nucleus` True, `electron_color` "blue". shells such as [2,8,1]; worked out for you for the first 20 elements | charge, eN, nucleus, shellN |
| nucleus | `protons` 6, `neutrons` 6 | neutronN, protonN |
| orbital | `kind` "s" | above, below, lobeN, s, sigma |
| electron_boxes | `levels` [["1s", 2], ["2s", 2], ["2p", 4]]. energy level boxes with arrows; each level is [name, electrons] | 1s, 1s_N, 2p, 2p_N, 2s, 2s_N |
| ionic_lattice | `rows` 4, `cols` 5, `pos` "Na⁺", `neg` "Cl⁻", `shift`~ 0. shift 0 to 1 slides the top half one ion along, to show why it shatters | ionN |
| metal_lattice | `rows` 4, `cols` 5, `ion` "+", `electrons` 14, `t`~ 0, `color` "grey" | eN, ionN |
| alloy | `rows` 4, `cols` 5, `every` 4 | atomN |
| diamond | none | CN, bondN |
| graphite | `layers` 3, `slide`~ 0 | forceN, layerN |
| giant_covalent | none | SiN, bond, oxygen |
| tetrahedral | `centre` "C", `groups` ["H", "H", "H", "H"], `lone_pairs` 0. 3D shape with wedge and dash bonds; groups: 4 labels, last positions become lone pairs | centre, dash, groupN, loneN, wedge |
| hydrogen_bonds | none | HN, ON, bondN, delta_minus, delta_plus, hydrogen_bond |
| complex_ion | `metal` "Cu²⁺", `ligand` "H₂O", `n` 6, `color` "blue" | bondN, ligandN, metal |

## Chemistry: organic

| name | settings (default) | parts you can point at |
| --- | --- | --- |
| benzene | `style` "ring", `groups` None. style: ring or kekule; groups such as {"0":"NO₂"} | delocalised, doubleN, groupN, ring |
| skeletal | `chain` 4, `double` None, `group` "", `at_end` True | chain, double, group |
| cis_trans | `kind` "cis", `group` "CH₃" | double_bond, group, hydrogen |
| optical_isomers | `centre` "C", `groups` ["H", "CH₃", "OH", "COOH"] | centre, dash, groupN, mirror, wedge |
| polymer | `units` 4, `kind` "addition", `label` "n" | backbone, unitN |

## Chemistry: apparatus and processes

| name | settings (default) | parts you can point at |
| --- | --- | --- |
| beaker | `fill`~ 0.55, `liquid` [120, 190, 226], `label` "" | glass, liquid |
| flask | `fill`~ 0.4, `liquid` [120, 190, 226], `label` "" | glass, liquid |
| test_tube | `fill`~ 0.5, `liquid` [120, 190, 226], `bubbles`~ 0, `solid` "" | glass, liquid |
| burette | `fill`~ 0.7, `liquid` [120, 190, 226] | glass, liquid, tap |
| titration | `fill`~ 0.6, `colour` "pink" | glass, liquid, tap |
| bunsen | `flame`~ 1.0 | barrel, base, flame, gas |
| filtration | none | filter_paper, funnel, glass, liquid, residue |
| distillation | none | condenser, cooling_water, distillate, flask, heat, liquid |
| chromatography | `spots` [["red", 0.35], ["blue", 0.6], ["yellow", 0.8]], `front` 0.88, `run`~ 1.0 | baseline, matchN, paper, solvent_front, spotN |
| gas_syringe | `volume`~ 0.5 | barrel, plunger |
| calorimeter | none | flame, glass, liquid, spirit_burner, thermometer |
| electrolysis | `liquid` [120, 190, 226], `anode_bubbles` 5, `cathode_bubbles` 5, `coat` "" | anode, anode_bubbles, battery, cathode, cathode_bubbles, glass, liquid, minus, plus, wire |
| voltaic_cell | `left` "Zn", `right` "Cu", `volts` "1.10 V" | Cu, Zn, glass, liquid, salt_bridge, voltmeter, wire |
| fuel_cell | none | anode, cathode, circuit, hydrogen_in, hydrogen_ions, lamp, membrane, oxygen_in, water_out |
| fractionating_column | none | bitumen, column, crude_oil, diesel, fuel_oil, gases, kerosene, petrol |
| blast_furnace | none | furnace, hot_air, hot_zone, iron_out, molten_iron, ore_coke_limestone, slag |
| mass_spectrometer | none | acceleration, deflection, detector, ionisation, ions, magnet |

## Chemistry: charts

| name | settings (default) | parts you can point at |
| --- | --- | --- |
| periodic_table | `highlight` [], `color` "orange". highlight: group1 group2 group7 group0 transition period2 period3 metals nonmetals, or symbols | Ag, Al, Ar, As, At, Au, B, Ba, Be, Bi, Br, C, ... |
| ph_scale | `value` 7, `mark` True | ph0, ph1, ph10, ph11, ph12, ph13, ph14, ph2, ph3, ph4, ph5, ph6, ph7, ph8, ph9, pointer |
| energy_levels | `levels` [["Na[s] + ½Cl₂[g]", 0.0], ["Na⁺[g] + Cl⁻[g]", 0.8], ["NaCl[s]", -0.8]], `arrows` [[0, 1], [1, 2]], `shown` 99. horizontal levels with heights -1 to 1, and arrows between them: Born-Haber, Hess and enthalpy diagrams | arrowN, levelN |
| formula_triangle | `top` "m", `left` "n", `right` "M", `cover` "" | left, right, top, triangle |
| ozone_layer | none | earth, ozone, sun, uv |

## Biology: cells

| name | settings (default) | parts you can point at |
| --- | --- | --- |
| animal_cell | none | cytoplasm, membrane, mitochondrion, nucleolus, nucleus, ribosome |
| plant_cell | `water`~ 0.7. water 1 = turgid, 0.5 = flaccid, 0 = plasmolysed (the membrane pulls away from the wall); animate it with move | cell_membrane, cell_wall, chloroplast, cytoplasm, mitochondrion, nucleus, vacuole |
| red_cell_in_water | `water`~ 0.5. an animal cell with no wall: water 0.5 = normal, 1 = burst, 0 = shrunken | cell, dimple |
| osmosis | `net`~ 0.0, `t`~ 0.0, `left` 4, `right` 11. a partially permeable membrane, more solute on the right. net 0 to 1 moves water across: more to the right than to the left | level_left, level_right, membrane, solute, tank, water |
| bacterium | `plasmid` True, `flagellum` True, `color` "teal" | cell_wall, cytoplasm, dna, flagellum, plasmid, ribosome |
| virus | `color` "purple" | capsid, genetic_material, protein |
| yeast | none | bud, cell_wall, nucleus, vacuole |
| specialised_cell | `kind` "red_blood". red_blood white_blood sperm egg root_hair palisade guard ciliated nerve muscle goblet xylem phloem | axon, axon_terminal, bands, cell, cell_body, cell_wall, chloroplast, cilia, companion_cell, cytoplasm, dendrites, dimple, ... |
| mitochondrion | none | cristae, matrix, outer_membrane |
| chloroplast | none | envelope, granum, lamella, starch_grain, stroma |
| cell_membrane | `n` 11, `protein` True, `channel` True, `cholesterol` False | carrier_protein, channel_protein, heads, tails |
| neuron | none | axon, axon_terminal, cell_body, dendrites, myelin_sheath, nucleus |
| synapse | `release`~ 0.5, `bound` 0 | mitochondrion, neurotransmitter, postsynaptic, presynaptic, receptor, vesicle |
| mitosis | `stage` "metaphase". prophase metaphase anaphase telophase meiosis1 meiosis2 | cell, chromatid, chromosome, daughterN, gamete, nucleus, spindle |
| chromosome | `color` "purple", `color2` None, `crossed` False | centromere, chromatid |

## Biology: molecules of life

| name | settings (default) | parts you can point at |
| --- | --- | --- |
| dna | `turns` 2, `unzip`~ 0, `pairs` True | bases, strandN |
| base_pairs | `sequence` "ATGC", `show` "dna". ladder with letters; show: dna (both strands), rna (template and mRNA) | baseN, pairN, strandN |
| ribosome | `codons` ["AUG", "GCU", "UAC"], `chain` 2 | amino_acidN, codonN, large_subunit, mrna, small_subunit, trnaN |
| protein_chain | `n` 9, `fold`~ 0, `bonds` False | aaN, peptide_bonds |
| polysaccharide | `kind` "starch", `n` 8. starch glycogen cellulose | branch, chain, glucose, hydrogen_bonds |
| triglyceride | `unsaturated` True | fatty_acid, glycerol, unsaturated_tail |
| enzyme | `substrate` "star", `bound` False, `bend`~ 0.0, `color` "orange" | enzyme, substrate |
| atp | `charged` True | adenine, phosphateN, ribose |
| antibody | `antigen` False | binding_site, constant_region, heavy_chain, light_chain |

## Biology: the human body

| name | settings (default) | parts you can point at |
| --- | --- | --- |
| body | none | arm, head, leg, torso |
| heart | `blood` True | aorta, bicuspid_valve, left_atrium, left_ventricle, pulmonary_artery, pulmonary_vein, right_atrium, right_ventricle, tricuspid_valve, vena_cava, wall |
| blood_vessel | `kind` "artery" | lumen, muscle, red_blood_cell, wall |
| lungs | `inflated`~ 0.5 | bronchioles, bronchus, diaphragm, lung, trachea |
| alveolus | none | air_space, alveolus, bronchiole, capillary, red_blood_cell |
| digestive_system | none | gall_bladder, large_intestine, liver, oesophagus, pancreas, rectum, small_intestine, stomach |
| villus | none | capillary, epithelium, lacteal, microvilli |
| tooth | none | blood_vessel, cementum, dentine, enamel, gum, nerve, pulp |
| kidney | none | cortex, medulla, pelvis, renal_artery, renal_vein, ureter |
| nephron | none | afferent_arteriole, bowmans_capsule, collecting_duct, distal_tubule, efferent_arteriole, glomerulus, loop_of_henle, proximal_tubule |
| brain | none | cerebellum, cerebrum, hypothalamus, medulla, pituitary |
| eye | none | ciliary_muscle, cornea, fovea, iris, lens, optic_nerve, retina, sclera, suspensory_ligament, vitreous |
| ear | none | auditory_nerve, cochlea, ear_canal, eardrum, eustachian_tube, ossicles, pinna, semicircular_canals |
| skin | `hot`~ 0 | capillary, dermis, epidermis, fat, hair, hair_erector_muscle, sweat_gland |
| joint | none | bone, cartilage, ligament |
| arm | `bent`~ 0.5 | biceps, elbow, hand, humerus, radius, triceps |
| sarcomere | `contracted`~ 0.0 | actin, myosin, z_line |
| female_reproductive | none | cervix, ovary, oviduct, uterus, vagina |
| male_reproductive | none | bladder, prostate, sperm_duct, testis, urethra |
| foetus | none | amniotic_fluid, body, head, placenta, umbilical_cord, uterus |

## Biology: plants, animals and ecology

| name | settings (default) | parts you can point at |
| --- | --- | --- |
| leaf_section | none | chloroplast, guard_cell, lower_epidermis, palisade, phloem, spongy, upper_epidermis, vascular_bundle, waxy_cuticle, xylem |
| stem_section | `root` False | cortex, endodermis, epidermis, phloem, xylem |
| flower | none | anther, filament, ovary, ovule, petal, sepal, stem, stigma, style |
| seedling | none | leaf, root, root_hairs, seed, shoot, soil |
| potometer | `bubble`~ 0.5 | air_bubble, capillary_tube, glass, leaf, liquid, shoot |
| gill | none | filament, gill_arch, lamellae |
| insect_trachea | none | exoskeleton, muscle_cell, spiracle, trachea, tracheole |
| food_chain | `names` ["grass", "grasshopper", "frog", "snake"] | arrowN, frog, grass, grasshopper, snake |
| pyramid | `levels` ["producer", "primary consumer", "secondary consumer", "tertiary consumer"] | primary_consumer, producer, secondary_consumer, tertiary_consumer |
| tree | `tips` ["A", "B", "C", "D"] | A, B, C, D, branch, common_ancestor |
| dish | `clear`~ 0.4, `colonies` 26 | agar, antibiotic, bacteria, dish, zone |

## Biology: genes and biotechnology

| name | settings (default) | parts you can point at |
| --- | --- | --- |
| punnett | `mother` ["B", "b"], `father` ["B", "b"], `shown` 4, `dominant_color` "green", `recessive_color` "cream" | childN, fatherN, motherN |
| pedigree | `rows` [[["m", 0], ["f", 1]], [["f", 0], ["m", 1], ["f", 0]]]. each person is [m or f, affected 0 or 1]; row 1 is a couple, row 2 their children | personN |
| plasmid | `gene` True, `cut`~ 0 | gene, marker_gene, plasmid, restriction_site |
| pcr | `stage` 1 | bases, polymerase, primerN, strandN |
| gel | `lanes` [[0.2, 0.5, 0.8], [0.35, 0.8], [0.2, 0.65]], `run`~ 1.0 | gel, laneN, negative, positive, well |

## Both: cycles, steps, tables and charts

| name | settings (default) | parts you can point at |
| --- | --- | --- |
| cycle | `names` ["A", "B", "C", "D"], `active` -1, `shown` 99, `center` "" | arrowN, stepN |
| pathway | `steps` ["stimulus", "receptor", "response"], `shown` 99, `active` -1, `vertical` False | arrowN, stepN |
| table | `rows` [["Feature", "Artery", "Vein"], ["Wall", "thick", "thin"]], `shown` 99, `highlight` None | cellN |
| bars | `values` [["A", 0.4], ["B", 0.9]], `grow`~ 1.0, `unit` "", `colors` ["teal", "orange", "purple", "yellow", "green"] | barN |

`N` stands for a number, such as `step2` or `C0`.
Molecules ready by formula: H2, O2, N2, Cl2, HCl, CO, NO, H2O, CO2, SO2, NO2, NH3, CH4, CCl4, CH3Cl, CH3OH, C2H6, C2H4, C2H5OH, CH3COOH, C3H8, C2H5Br, CH3CHO. Any other: give `atoms` [["C",0,0],["H",0,-1]] and `bonds` [[0,1,1]] (last number 1, 2 or 3).
In lesson.json use lists with square brackets everywhere.
A drawing shows the idea clearly; it is simplified. Tell the teacher when a detail they may expect is left out.
