# Retrieval pipeline

Questions from the dataset are indexed; each one carries its answer. The last six user messages help rewrite a follow-up into a search query.

```mermaid
flowchart TD
    subgraph Indexing
        HF[IT_Support dataset] --> DD[Remove duplicate questions<br/>keep up to 2,000]
        DD --> V[Dense and BM25 vectors<br/>of each question]
        V --> QD[(Qdrant)]
    end
    subgraph Answering
        Q([Question and history]) --> RW[Rewrite as search query]
        RW --> C{Cached?}
        C -->|Yes| A([Answer])
        C -->|No| H[Dense top 20 and BM25 top 20]
        H --> F[RRF fusion, top 20]
        F --> RR[Cross-encoder rerank, top 4]
        RR --> G[LLM answer with citations]
        G --> A
    end
    QD -.-> H
```

Caching applies only when Redis is configured, for one hour. If no model replies, the text of the top guide is returned.

[Back to README](../README.md)
