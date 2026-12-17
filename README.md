# envcheck

A zero-dependency Python CLI tool that validates a `.env` file against `.env.example` so you can catch missing keys, empty values, and leftover variables before running or deploying an app.

## Requirements

- Python 3.8+

## Usage

Run it in any project directory containing `.env` and `.env.example`:

```bash
python envcheck.py
