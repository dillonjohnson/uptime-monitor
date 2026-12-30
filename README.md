# Uptime Monitor

An open source uptime monitor you host yourself. It will check your apps every
minute and email you when one goes down or recovers. Deploy it to your own
cloud, log in and add your sites.

**Status:** in development, not ready to use yet.

## Planned features

- Current status and history for each site
- Email alerts for outages and recoveries, with an escalation after six hours
- A heatmap that shows when a site tends to go down
- One Docker image that runs on AWS, GCP or any server

## Built with

Python, FastAPI, Postgres, React and TypeScript.

## Development

Requires [uv](https://docs.astral.sh/uv/).

```
uv sync
uv run pytest
```

- [Spec](docs/spec.md)
- [Milestones](docs/learning/milestones.md)

## License

[MIT](LICENSE)
