import difflib
import unittest

from solution import apply_patch

BEFORE = "".join(f"line{number}\n" for number in range(40))
AFTER = (
    BEFORE.replace("line3\n", "three\nthree-b\n").replace("line20\n", "").replace("line35\n", "X\n")
)


def diff(before, after):
    lines = difflib.unified_diff(before.splitlines(True), after.splitlines(True), "a", "b")
    marker = "\n\\ No newline at end of file\n"
    return "".join(line if line.endswith("\n") else line + marker for line in lines)


class ApplyPatchTest(unittest.TestCase):
    def test_several_hunks(self):
        self.assertEqual(apply_patch(BEFORE, diff(BEFORE, AFTER)), AFTER)

    def test_shifted_text(self):
        shifted = apply_patch("zero\nzero2\n" + BEFORE, diff(BEFORE, AFTER))
        self.assertEqual(shifted, "zero\nzero2\n" + AFTER)

    def test_missing_final_newline(self):
        for before, after in [("a\nb", "a\nc"), ("a\nb", "a\nb\n"), ("a\nb\n", "a\nb")]:
            with self.subTest(before=before, after=after):
                self.assertEqual(apply_patch(before, diff(before, after)), after)

    def test_omitted_counts_and_section_text(self):
        patch = "@@ -2 +2 @@ def f():\n-b\n+B\n"
        self.assertEqual(apply_patch("a\nb\nc\n", patch), "a\nB\nc\n")

    def test_insert_only(self):
        self.assertEqual(apply_patch("a\nb\n", "@@ -1,0 +2,1 @@\n+x\n"), "a\nx\nb\n")
        self.assertEqual(apply_patch("", "@@ -0,0 +1,2 @@\n+x\n+y\n"), "x\ny\n")

    def test_nearest_match(self):
        patch = "@@ -4 +4 @@\n-b\n+Z\n"
        self.assertEqual(apply_patch("q\nb\nq\nq\nb\n", patch), "q\nb\nq\nq\nZ\n")

    def test_no_match(self):
        with self.assertRaises(ValueError):
            apply_patch("a\n", "@@ -1 +1 @@\n-nope\n+x\n")


unittest.main()
