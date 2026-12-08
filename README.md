# Combat Online Plagiarism with AI

An educational local NLP similarity checker. Compare a submitted document with supplied source text, including text lawfully collected from online pages. No internet crawling, external API, database or TensorFlow required. Similarity is a review signal, not proof of plagiarism; quotations and common phrases can be legitimate, and semantic paraphrases may be missed.

## Setup
Python 3.10+ recommended. From this directory:
```bash
python -m pip install -r requirements.txt
python demo.py
python -m unittest discover -s tests -v
python app.py
```
Open http://127.0.0.1:8000. Paste your text and reference documents, separating references with a line containing `---`. Set the review threshold (default 65), click Check similarity and download the JSON report. The server binds only to localhost; it is not hardened for public hosting. Inputs are not saved by the web server. Downloaded reports contain excerpts: handle confidential texts appropriately.

## CLI and notebook
```bash
python cli.py --query data/query.txt --sources data/sources --threshold 65 --out outputs/check
jupyter notebook
```
Open `plagiarism_checker.ipynb` and run all cells. Use UTF-8 `.txt` files with 3 or more words, at most 12,000 characters each and 1–20 source documents. Save original source titles/URLs in filenames or a separate provenance list; URL labels do not trigger web fetching. Use only authorized source text. The CLI exports CSV summaries and JSON reports with passage evidence. Web exports JSON. Do not publish private source documents or reports.

## Method
Unicode normalization and NLTK regular-expression tokenization; word 1–2 gram and character 3–5 gram TF-IDF cosine similarity; RapidFuzz ratio. Whole-document score = 55% word cosine + 25% character cosine + 20% fuzzy ratio (all on 0–100 scale). The final score is the maximum of that weighted score and the fraction of unique query five-word sequences present in the reference. A source is flagged when its final score reaches the threshold or a passage-level fuzzy match reaches it. For passages, compare sentence windows of up to 35 words, with overlap, and display up to five matches. Exact normalized copies receive 100%. Results depend on the supplied comparison corpus and are not probabilities. Threshold 65 is an illustrative heuristic, not fitted to an external benchmark.

## Data and results
`data/query.txt` and `data/sources/` contain four original fictional demonstration documents created for this project. No third-party corpus or live search is included. Exact copy: 100%; partial copy: 62.50% (flagged by passage matches); related topic: 13.34%; unrelated: 11.66%. The two intended copy examples were flagged; the others were not. These four hand-authored examples are only a functional demonstration, not an accuracy estimate. For validation use independently labeled copied/non-copied and paraphrased examples, and tune thresholds on a separate validation set before reporting test precision/recall/F1.

![Similarity scores](outputs/demo/01_similarity_scores.png)
![Web output](outputs/demo/web_app_screenshot.png)

The screenshot is rendered in Chromium from actual generated report HTML. Direct browser navigation was blocked by the execution environment; local HTTP GET, successful POST and invalid POST were checked separately with Python. All 11 unit tests passed; notebook executed successfully. See `outputs/test_log.txt`.

## Project files
- `checker.py`: normalization, vectorization, fuzzy and passage matching
- `cli.py`: file reading and JSON/CSV export
- `app.py`: local browser interface with escaped HTML and bounded inputs
- `demo.py`: reproducible example and three charts
- `plagiarism_checker.ipynb`: executed notebook
- `tests/`: automated tests
- `outputs/demo/`: plots, reports, HTML and screenshot

## Submission checklist
Run tests, check examples and edge cases, capture your own app screenshot if required, update README with your independently evaluated results, create a public repository, commit and push. Keep the included `.gitignore` and do not upload private text. Suggested repository name: `ai-plagiarism-checker`. The Slash Mark starter URL returned an LMS page, so this implementation was developed independently.

## References
- https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html
- https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html
- https://rapidfuzz.github.io/RapidFuzz/Usage/fuzz.html
- https://www.nltk.org/api/nltk.tokenize.regexp.html
- https://docs.github.com/en/get-started/start-your-journey/hello-world
