# API Notes

## Wikipedia REST API

Primary summary endpoint:

```text
GET https://en.wikipedia.org/api/rest_v1/page/summary/{title}
```

Useful fields:

- `title`
- `extract`
- `content_urls.desktop.page`
- `description`
- `wikibase_item`

Topic search option:

```text
GET https://en.wikipedia.org/w/api.php?action=opensearch&search={query}&limit=10&namespace=0&format=json
```

Useful fields:

- result titles
- result descriptions
- result URLs

Sections endpoint candidate:

```text
GET https://en.wikipedia.org/w/api.php?action=parse&page={title}&prop=sections&format=json
```

Useful fields:

- section line
- section level
- section number

## Wikidata API

Entity lookup candidate for phase 2:

```text
GET https://www.wikidata.org/w/api.php?action=wbsearchentities&search={query}&language=en&format=json
```

Useful fields:

- `id`
- `label`
- `description`
- `concepturi`

## Notes

- Use official endpoints.
- Keep request volume low.
- Add a custom user agent once the CLI exists.
- Record fetch timestamps in exported rows.