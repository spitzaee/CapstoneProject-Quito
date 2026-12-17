# Quito, Ecuador – Human and LLM-generated city descriptions

Capstone Project WS 2026, *Spatial Data Science and Geocommunication*, University of Vienna
Author: Fabio Spitzenstätter

This project compares how large language models (LLMs) and human sources describe the city of Quito.
LLM descriptions were generated from **16 perspectives** (e.g. tourist, low-income resident, child)
with **18 model configurations** (GPT-5.5, Claude Opus 4.8, Gemini 3.5 Flash, Mistral Large 3,
Sonar Reasoning Pro) and **5 repetitions** each. They are compared with **4 human sources**
(Wikipedia, Wikivoyage, the travel blog Wanderworthy and a Reddit thread from r/Quito).

The analysis has three parts:

1. **Spatial signature** – which places are mentioned, and where are they on the map (place name extraction, geocoding, KDE maps)
2. **Semantic signature** – how similar are the LLM descriptions to each other (Jaccard index, cosine similarity of text embeddings)
3. **AI–human alignment** – how similar are the LLM descriptions to the human descriptions

## Repository structure

```
quito-capstone/
├── data/
│   ├── raw/            aiQuito.xlsx (all LLM descriptions), humanQuito.xlsx (human sources)
│   └── processed/      outputs of the notebooks (CSV, XLSX, GeoJSON)
├── notebooks/          analysis notebooks, numbered in running order
├── skripts/            reddit_text_extrahieren.py (raw text from a saved Reddit page)
└── results/            maps, heatmaps and result tables
```

## Notebooks (running order)

| No. | Notebook | What it does | Main output |
| --- | --- | --- | --- |
| 01 | `01_llm_generation_*.ipynb` | Generates the LLM descriptions (one notebook per model) via the university LLM API | `quito-<model>.csv` → `aiQuito.xlsx` |
| 02 | `02_place_extraction_gliner.ipynb` | Extracts place names with GLiNER (24 labels adapted to Quito) | `glinerQuito_places.csv` |
| 03 | `03_place_cleaning.ipynb` | Cleans and merges place names (removes generic words, places outside Quito, merges variants) | `quito_places_clean.csv`, `quito_places_to_geocode.csv` |
| 04 | `04_geocoding_nominatim.ipynb` | Geocodes the places with Nominatim (OpenStreetMap) | `quito_places_coordinates.csv` |
| 05 | `05_kde_maps.ipynb` | Weighted kernel density maps (bandwidth 1 km) per model, setting and perspective | `results/kde_maps_quito/` |
| 06 | `06_entity_extraction_gliner.ipynb` | Extracts and cleans named entities (people, food, festivals, religion …) | `quito_entities_clean.csv` |
| 07 | `07_semantic_signature.ipynb` | Jaccard index and cosine similarity (text-embedding-3-large) between LLM descriptions | `results/semantic_signature_quito/` |
| 08 | `08_human_alignment.ipynb` | Jaccard index and cosine similarity between LLM and human descriptions | `results/human_alignment_quito/` |

## How to run

1. Install the packages: `pip install -r requirements.txt`
2. **The notebooks expect all input files in the same folder as the notebook.**
   Copy the needed files from `data/raw/` and `data/processed/` next to the notebook before running it.
3. **API keys are not included.** Insert your own credentials where the notebooks say
   `YOUR_CLIENT_ID`, `YOUR_CLIENT_SECRET` or `YOUR_API_KEY`.
4. The text embeddings are cached in `text3_embedding_cache/` (not part of the repository) and are
   created again on the first run of notebook 07.

## Main findings (short)

- **Spatial:** LLMs and humans name the same core of Quito (Centro Histórico, La Mariscal, La Floresta, La Carolina); the south of the city is almost invisible in both. Humans name many more different places.
- **Semantic:** LLM descriptions are very similar to each other. The perspective changes the content most; model, temperature and reasoning effort change it little.
- **AI–human:** LLM descriptions are only moderately similar to human ones (mean cosine 0.59) and share very few place names (≈ 5 %) and almost no named entities. They are closest to the travel blog and furthest from Wikipedia and Reddit.

## Limitations

- Gemini 3.5 Flash (medium / high reasoning) produced very short texts; 6 texts were excluded.
- Many Mistral texts were cut off at the 1,000-token limit.
- Only about half of the cleaned place names were found by Nominatim.
- High semantic similarity does not mean that the content is factually correct or reflects real lived experience.

## Data sources

- Wikipedia and Wikivoyage articles on Quito (CC BY-SA)
- Wanderworthy travel blog and a Reddit thread from r/Quito (used for research purposes only)
- Basemap: Esri World Light Gray Canvas; boundaries and geocoding: OpenStreetMap / Nominatim
