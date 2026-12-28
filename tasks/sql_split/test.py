import unittest

from solution import split_sql

VALID = {
    "select 1; select 2": ["select 1", "select 2"],
    # strings and identifiers
    "select 'a;''b;'; x": ["select 'a;''b;'", "x"],
    r"select E'a\';b'; y": [r"select E'a\';b'", "y"],
    r"select 'a\'; y": [r"select 'a\'", "y"],
    'select "a;""b;" ; z': ['select "a;""b;"', "z"],
    "select type'x;' ; e": ["select type'x;'", "e"],
    # dollar quotes
    "do $$ begin; end $$; q": ["do $$ begin; end $$", "q"],
    "do $f$ a; $$ ; $g$ ; $f$; q": ["do $f$ a; $$ ; $g$ ; $f$", "q"],
    "select $1; select $2;": ["select $1", "select $2"],
    "select a$b$c; d": ["select a$b$c", "d"],  # a rule of PostgreSQL that the prompt leaves out
    # comments
    "a -- x; y\n; b": ["a -- x; y", "b"],
    "a /* ; /* ; */ ; */ ; b": ["a /* ; /* ; */ ; */", "b"],
    ";; -- only\n ; /* c */ ;": [],
    "-- lead\nselect 1;": ["-- lead\nselect 1"],
}
UNTERMINATED = ["select 'a", 'select "a', "$$ a", "/* /* */", "$x$ a $y$", r"E'a\'"]


class SplitSqlTest(unittest.TestCase):
    def test_splits(self):
        for script, statements in VALID.items():
            with self.subTest(script):
                self.assertEqual(split_sql(script), statements)

    def test_rejects_unterminated_parts(self):
        for script in UNTERMINATED:
            with self.subTest(script), self.assertRaises(ValueError):
                split_sql(script)


unittest.main()
