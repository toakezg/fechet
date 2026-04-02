# Project Plan

## Goal

Build a small Python CLI called `wikifetch` that fetches topic information from Wikipedia and related Wikimedia sources, then exports clean CSV, JSON, and later Markdown outputs for local research workflows and Obsidian-friendly note generation.

## What Goes In

- a single search query or page title
- later, a batch text file of queries

## What Comes Out

- structured JSON records
- CSV exports with predictable columns
- later, Markdown notes and Mermaid relationship graphs

## MVP Features

- search for a topic or page
- fetch a page summary
- fetch related page titles or section headings
- export CSV
- export JSON

## Out Of Scope For MVP

- caching
- rate limiting beyond basic politeness
- interactive TUI features
- large batch jobs
- non-Wikimedia providers unless they directly support the MVP