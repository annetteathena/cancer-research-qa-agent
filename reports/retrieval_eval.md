# Evaluation report (retrieval only)

Run: 2026-12-01 23:43 UTC

- Answerable questions with a correct source: **8/8**
- Unanswerable questions correctly refused: **1/2**

| Result | Question | Expected | Got |
| --- | --- | --- | --- |
| PASS | Which gene changes are common drivers in lung adenocarcinoma? | 04_egfr_lung_cancer, 03_kras | 01_driver_vs_passenger_mutations, 03_kras, 04_egfr_lung_cancer |
| PASS | How do PARP inhibitors work in BRCA-deficient tumors? | 05_brca1_brca2 | 05_brca1_brca2, 07_colorectal_cancer_apc_msi, 09_precision_oncology |
| PASS | Why is p53 called the guardian of the genome? | 02_tp53 | 02_tp53, 08_tumor_sequencing_ngs |
| PASS | What is the difference between a driver mutation and a passenger mutation? | 01_driver_vs_passenger_mutations | 01_driver_vs_passenger_mutations, 04_egfr_lung_cancer, 09_precision_oncology |
| PASS | Why does a BRAF inhibitor alone work poorly in BRAF V600E colorectal cancer? | 06_braf_v600e | 02_tp53, 06_braf_v600e, 10_variant_interpretation |
| PASS | Why do MSI-high tumors respond to immune checkpoint inhibitors? | 07_colorectal_cancer_apc_msi, 09_precision_oncology | 07_colorectal_cancer_apc_msi, 09_precision_oncology |
| PASS | What is a liquid biopsy and what are its limits? | 08_tumor_sequencing_ngs | 08_tumor_sequencing_ngs, 09_precision_oncology |
| PASS | What should a clinical team do with a variant of uncertain significance? | 10_variant_interpretation | 10_variant_interpretation |
| FAIL | What is the recommended chemotherapy dose for a 70 kg patient? | (refuse) | 08_tumor_sequencing_ngs, 09_precision_oncology, 10_variant_interpretation |
| PASS | Who won the football World Cup in 2022? | (refuse) | (nothing) |
