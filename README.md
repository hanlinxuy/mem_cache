# mem_cache

Screenshot-based RAG memory system.

## Installation

```bash
pip install -e .
```

## Configuration

Copy `config.yaml` to your home directory or project root and customize:

```bash
cp config.yaml ~/.mem_cache.yaml
```

## Usage

```bash
python -m mem_cache
```

## Project Structure

```
mem_cache/
├── src/mem_cache/    # Main package
├── tests/             # Test suite
├── data/              # Data storage
│   ├── screenshots/
│   ├── ocr_texts/
│   ├── summaries/
│   ├── user_profile/
│   └── chroma_db/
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
