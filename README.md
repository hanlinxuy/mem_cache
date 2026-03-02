# mem_cache

Screenshot-based RAG memory system with heat-aware prefix caching.

## Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        mem_cache 系统                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐     │
│  │ Screenshot   │───▶│   OCR        │───▶│  ChromaDB    │     │
│  │ Capture      │    │   Extract    │    │  (向量存储)   │     │
│  └──────────────┘    └──────────────┘    └──────┬───────┘     │
│                                                  │              │
│                                                  ▼              │
│                                    ┌─────────────────────────┐  │
│                                    │   热度追踪层 (SQLite)   │  │
│                                    │  ┌─────────────────┐   │  │
│                                    │  │ memory_access   │   │  │
│                                    │  │ - memory_id     │   │  │
│                                    │  │ - access_count  │   │  │
│                                    │  │ - last_access   │   │  │
│                                    │  │ - heat_score    │   │  │
│                                    │  └─────────────────┘   │  │
│                                    └─────────────────────────┘  │
│                                                                 │
│                                                                 ▼
│                                    ┌─────────────────────────┐  │
│                                    │   Query API             │  │
│                                    │   1. 语义检索          │  │
│                                    │   2. 加载热记忆        │  │
│                                    │   3. 拼接 system prompt│  │
│                                    │   4. 调用 LLM           │  │
│                                    └─────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## Core Concept: Heat-Aware Prefix Cache

**Problem**: External LLM APIs (OpenAI/Anthropic) don't expose KV cache control.

**Solution**: Track memory access frequency and prepend hot memories to prompts to reduce token usage.

### Heat Score Calculation

```
heat_score = access_count * e^(-days_since_access / 7)
```

- **High frequency access** → Higher heat score
- **Recent access** → Higher heat score (time decay)
- **7 days of no access** → Heat approaches zero

### Query Flow

```
用户查询
    │
    ▼
1. ChromaDB similarity search (语义检索)
    │
    ▼
2. 更新热度表 (memory_id +1, 更新时间)
    │
    ▼
3. 加载热记忆 (查热度表，取 Top N)
    │
    ▼
4. 构建 Prompt:
   System: 你是xxx
   
   [热记忆1] ← 拼接热记忆作为 context
   [热记忆2]
   ...
   
   User: {query}
    │
    ▼
5. 调用 LLM (OpenAI API)
```

## Installation

```bash
pip install -e .
```

## Configuration

Copy `config.yaml` to your home directory or project root and customize:

```bash
cp config.yaml ~/.mem_cache.yaml
```

### Key Config Options

```yaml
cache:
  heat_decay_days: 7        # 热度衰减周期
  top_hot_memories: 5       # 热记忆选取数量
  max_tokens_per_memory: 500 # 单条记忆最大 token 数

search:
  top_k: 5
  min_similarity: 0.5
```

## Usage

```bash
python -m mem_cache
```

### Start as API Server (Future)

```bash
python -m mem_cache serve --port 8080
```

## Project Structure

```
mem_cache/
├── src/mem_cache/    # Main package
│   ├── scheduler.py      # Screenshot capture loop
│   ├── vector_store.py   # ChromaDB wrapper
│   ├── heat_tracker.py   # NEW: Heat tracking (SQLite)
│   ├── query.py         # NEW: Query API with hot memory
│   └── ...
├── tests/             # Test suite
├── data/              # Data storage
│   ├── screenshots/
│   ├── ocr_texts/
│   ├── summaries/
│   ├── user_profile/
│   ├── chroma_db/
│   └── heat.db         # NEW: SQLite heat tracking
├── config.yaml        # Configuration template
├── pyproject.toml     # Package configuration
└── requirements.txt   # Dependencies
```

## Development

```bash
pip install -e ".[dev]"
pytest
ruff check .
```

## Implementation Plan

### Phase 1: Heat Tracking (0.5d)
- [ ] SQLite model for `memory_access` table
- [ ] Heat score calculation with time decay
- [ ] Hot memory query interface

### Phase 2: Query Integration (0.5d)
- [ ] Query API refactoring
- [ ] Auto-prepend hot memories to prompt
- [ ] Integration with existing ChromaDB search

### Phase 3: Optimization (0.5d)
- [ ] Token budget control
- [ ] Deduplication logic
- [ ] Configuration externalization
