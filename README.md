<div align="center">

# Mirza Md Tasnim Mukarram

## SEES 3050 Geospatial Programming — Course Portfolio
### University of Iowa · Fall 2026

**Hydroclimatic Extremes | Machine Learning | Satellite Remote Sensing**

**Disaster Risk Reduction & Early Warning Systems**

<p>
  <a href="https://ee-phdstudentuiowa.projects.earthengine.app/view/floodcedarlgbm">
    <img src="https://img.shields.io/badge/Launch-Live%20GEE%20App-2E7D32?style=for-the-badge&logo=googleearth&logoColor=white" alt="Launch Live Google Earth Engine App">
  </a>
  <a href="./CV_MMTM_2027.pdf">
    <img src="https://img.shields.io/badge/Curriculum%20Vitae-PDF-1565C0?style=for-the-badge" alt="Curriculum Vitae (PDF)">
  </a>
  <a href="https://mirza9003.github.io/">
    <img src="https://img.shields.io/badge/Portfolio-mirza9003.github.io-6A1B9A?style=for-the-badge" alt="Personal portfolio">
  </a>
</p>

<p>
  <img src="https://img.shields.io/badge/Inventory-Sentinel--1%20SAR-6A1B9A?style=flat-square" alt="Sentinel-1 SAR inventory">
  <img src="https://img.shields.io/badge/Resolution-30%20m-C62828?style=flat-square" alt="30 metre resolution">
  <img src="https://img.shields.io/badge/Model-LightGBM-00796B?style=flat-square" alt="LightGBM">
  <img src="https://img.shields.io/badge/ROC--AUC-0.913-00796B?style=flat-square" alt="ROC-AUC 0.913">
  <img src="https://img.shields.io/badge/Basin-6%20HUC8%20Subwatersheds-00796B?style=flat-square" alt="Six HUC8 subwatersheds">
</p>

</div>

<p align="center">
  <img src="./Final%20Project/assets/susceptibility_map.svg" alt="Cedar River Basin flood susceptibility map classified by Jenks natural breaks" width="78%">
</p>

<p align="center">
  <sub>
    Cedar River Basin flood susceptibility (LightGBM, 30 m), five Jenks natural-break classes.
    Very low covers 79% of the basin; High and Very high together cover about 7%,
    concentrated in flat valley bottoms along drainage lines.
    This is a relative susceptibility score, not a flood probability or depth.
  </sub>
</p>

---

## 🎓 Affiliation

a. IIHR—Hydroscience and Engineering, Department of Civil & Environmental Engineering

b. Informatics, Department of Computer Science

The University of Iowa, United States

🛰️ **Research focus:** Remote sensing, hydroclimatic extremes, geospatial artificial intelligence

🚨 **Applications:** Flood risk, drought monitoring, early warning systems

🧠 **Methods:** Machine learning, deep learning, geospatial modeling

---

## Final Project

### [Automated Flood Susceptibility Mapping of the Cedar River Basin with LightGBM](Final%20Project/)

**A reproducible GIS workflow that learns where flooding has been observed in the Cedar River Basin and maps relative flood susceptibility at 30 m — from satellite inventory to a web-ready raster.**

An automated GIS and machine-learning workflow across the six HUC8 subwatersheds
of the Cedar River Basin (Iowa + Minnesota) at 30 m resolution. Nine GIS
conditioning factors and a Sentinel-1 observed flood inventory
(Sep 2016, Sep 2018, Mar 2019) feed a LightGBM model, evaluated with
25 km spatial blocks (**ROC-AUC 0.913**) against logistic regression,
frequency-ratio, and null baselines.

| Resource | Link |
|---|---|
| **Live Google Earth Engine App** | [Launch the app](https://ee-phdstudentuiowa.projects.earthengine.app/view/floodcedarlgbm) |
| **Final Project** | [Open the project](Final%20Project/) |
| **Colab Notebook (Run All)** | [`SEES3050_Cedar_Flood_LightGBM.ipynb`](Final%20Project/notebook/SEES3050_Cedar_Flood_LightGBM.ipynb) |
| **Results Tables** | [`Final Project/output/`](Final%20Project/output/) |
| **Curriculum Vitae** | [PDF](CV_MMTM_2027.pdf) · [Word](CV_MMTM_2027.docx) |

The project README describes the workflow, conditioning factors, how to run
the notebook in Google Colab, and the full results.

---

## Other Work

- [Assignment readme](3050_assignment_readme.md)
- [Assignment 3](mtasnimmukarram_assignment3.py)

---

## About Me

Doctoral researcher at the University of Iowa. I work on flood susceptibility,
urban flood risk, remote sensing, radar-based precipitation, and machine
learning for disaster resilience.

Recent publication: Mukarram, Linderman & Shokrana (2026),
*Where floods meet cities: National-scale assessment of flood susceptibility
and urban exposure priority in Bangladesh*,
Environmental Impact Assessment Review.
[DOI: 10.1016/j.eiar.2026.108880](https://doi.org/10.1016/j.eiar.2026.108880)

📫 **Contact:** [mtasnimmukarram@uiowa.edu](mailto:mtasnimmukarram@uiowa.edu)

🌐 **Personal website:** [mirza9003.github.io](https://mirza9003.github.io/)

💻 **GitHub:** [github.com/Mirza9003](https://github.com/Mirza9003)
