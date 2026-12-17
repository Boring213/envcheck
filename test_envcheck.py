import tempfile
import unittest
from pathlib import Path

from envcheck import check_env, main, parse_env_file


class TestEnvCheck(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmpdir.name)

    def tearDown(self):
        self.tmpdir.cleanup()

    def write(self, name: str, content: str) -> Path:
        p = self.dir / name
        p.write_text(content, encoding="utf-8")
        return p

    def test_parse_ignores_comments_and_blank_lines(self):
        env_file = self.write(
            ".env",
            """
            # Database config
            DB_HOST=localhost
            DB_PORT=5432 # default postgres port

            API_KEY="secret"
            """,
        )
        parsed = parse_env_file(env_file)
        self.assertEqual(
            parsed,
            {"DB_HOST": "localhost", "DB_PORT": "5432", "API_KEY": '"secret"'},
        )

    def test_check_detects_missing_empty_and_extra(self):
        example = self.write(".env.example", "A=1\nB=2\nC=3\n")
        actual = self.write(".env", "A=ok\nB=\nD=extra\n")

        result = check_env(actual, example)
        self.assertEqual(result["missing"], ["C"])
        self.assertEqual(result["empty"], ["B"])
        self.assertEqual(result["extra"], ["D"])

    def test_cli_exit_codes(self):
        example = self.write(".env.example", "A=1\nB=2\n")
        good = self.write(".env.good", "A=1\nB=2\n")
        missing = self.write(".env.missing", "A=1\n")

        self.assertEqual(main(["--env", str(good), "--example", str(example)]), 0)
        self.assertEqual(main(["--env", str(missing), "--example", str(example)]), 1)


if __name__ == "__main__":
    unittest.main()
