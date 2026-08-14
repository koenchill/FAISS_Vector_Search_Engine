# FAISS Vector Search Engine

Colab notebook that builds a small semantic search engine with Sentence Transformers and FAISS, then layers on a Gradio UI, FastAPI service, and deployment/security artifacts.

## What it does

- Embeds a demo review corpus with `all-MiniLM-L6-v2` (384-d, L2-normalized)
- Builds three FAISS indexes: exact `IndexFlatIP`, approximate `IndexIVFFlat`, and compressed `IndexHNSWPQ`
- Retrieves results with metadata filters (category, rating, year) via `IDSelectorArray`
- Benchmarks latency/QPS and exports CSV/JSON metrics
- Serves search through Gradio and an in-notebook FastAPI `/health` + `/search` API

Later cells write Docker, Helm, Kyverno, Falco, monitoring, Terraform/EKS/Karpenter, Crossplane, and GitHub Actions files when the notebook is executed.

## Run locally

```bash
pip install faiss-cpu sentence-transformers gradio fastapi uvicorn pydantic pandas numpy matplotlib seaborn scikit-learn
jupyter notebook FAISS_Vector_Search_Engine_Notebook.ipynb
```

Or open the notebook in Google Colab and run the cells in order.

## License

MIT. See [LICENSE](LICENSE).
