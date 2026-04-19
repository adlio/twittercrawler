from twittercrawler.cli import build_parser, main


def test_cli_parser_accepts_search_options() -> None:
    parser = build_parser()
    args = parser.parse_args([
        "from:openai agents",
        "--mode",
        "latest",
        "--language",
        "en",
        "--since",
        "2026-04-01",
        "--until",
        "2026-04-30",
    ])

    assert args.query == "from:openai agents"
    assert args.mode == "latest"
    assert args.language == "en"
    assert args.since == "2026-04-01"
    assert args.until == "2026-04-30"


def test_cli_main_prints_json(monkeypatch, capsys) -> None:
    monkeypatch.setattr(
        "twittercrawler.cli.run_search",
        lambda query: [{"id": "1", "query": query.query}],
    )

    exit_code = main(["AI agents"])

    assert exit_code == 0
    assert '"id": "1"' in capsys.readouterr().out
