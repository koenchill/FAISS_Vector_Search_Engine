import os
import time

import gradio as gr
import pandas as pd
import requests

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
RESULT_COLUMNS = ["Rank", "Similarity Score", "Category", "Rating", "Year", "Text"]


def fetch_meta() -> dict:
    last_error = None
    for _ in range(30):
        try:
            response = requests.get(f"{BACKEND_URL}/meta", timeout=3)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as exc:
            last_error = exc
            time.sleep(1)
    raise RuntimeError(f"Backend not reachable at {BACKEND_URL}: {last_error}")


def search(query: str, category: str, min_rating: float, min_year: int, top_k: int, index_name: str):
    empty = pd.DataFrame(columns=RESULT_COLUMNS)
    if not query or not query.strip():
        return empty, "Status: Ready"

    started = time.perf_counter()
    response = requests.post(
        f"{BACKEND_URL}/search",
        json={
            "query": query,
            "category": category,
            "min_rating": float(min_rating),
            "min_year": int(min_year),
            "top_k": int(top_k),
            "index_name": index_name,
        },
        timeout=30,
    )
    response.raise_for_status()
    payload = response.json()
    results = pd.DataFrame(payload["results"], columns=RESULT_COLUMNS)
    latency_ms = (time.perf_counter() - started) * 1000
    metrics = (
        f"**Execution metrics**\n"
        f"- API latency: `{payload['latency_ms']} ms`\n"
        f"- End-to-end latency: `{latency_ms:.2f} ms`\n"
        f"- Results: `{payload['results_count']}`\n"
        f"- Index: `{payload['index_name']}`"
    )
    return results, metrics


meta = fetch_meta()
categories = meta.get("categories") or ["All"]
indexes = meta.get("indexes") or ["flat"]

with gr.Blocks(title="Vector Search Engine") as demo:
    gr.Markdown("## FAISS Vector Search Engine")
    gr.Markdown(f"Frontend calls `{BACKEND_URL}`. In Docker, nginx also exposes this UI at `/` and the API at `/api`.")

    with gr.Row():
        with gr.Column(scale=1):
            query_in = gr.Textbox(
                label="Search query",
                placeholder="e.g., lost baggage and customer service...",
                lines=2,
            )
            category_in = gr.Dropdown(choices=categories, value="All", label="Category")
            rating_in = gr.Slider(minimum=1.0, maximum=5.0, value=1.0, step=0.5, label="Minimum rating")
            year_in = gr.Slider(minimum=2020, maximum=2026, value=2020, step=1, label="Minimum year")
            top_k_in = gr.Slider(minimum=1, maximum=8, value=3, step=1, label="Top-K")
            index_in = gr.Dropdown(choices=indexes, value=meta.get("default_index", indexes[0]), label="FAISS index")
            button = gr.Button("Execute vector search", variant="primary")
        with gr.Column(scale=1.5):
            status = gr.Markdown("**Execution metrics**: Ready")
            results = gr.Dataframe(headers=RESULT_COLUMNS, label="Retrieved results", wrap=True)

    inputs = [query_in, category_in, rating_in, year_in, top_k_in, index_in]
    button.click(fn=search, inputs=inputs, outputs=[results, status])
    query_in.submit(fn=search, inputs=inputs, outputs=[results, status])


if __name__ == "__main__":
    root_path = os.getenv("ROOT_PATH", "").strip()
    demo.launch(
        server_name=os.getenv("HOST", "0.0.0.0"),
        server_port=int(os.getenv("PORT", "7860")),
        root_path=root_path or None,
        share=False,
    )
